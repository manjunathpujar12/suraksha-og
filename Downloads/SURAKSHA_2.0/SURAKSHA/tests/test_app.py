import copy
import os
import re
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from app import create_app
from catalog import load_catalog, validate
from engine import evaluate, matches, next_question, normalize
from strings import COPY

import json
from pathlib import Path
DEMO = json.loads((Path(__file__).parent/"fixtures/synthetic.json").read_text(encoding="utf8"))
LIVE = load_catalog({"CATALOG_MODE":"local"})


class Rules(unittest.TestCase):
    def test_alternative_and_explanations(self):
        rule = DEMO["schemes"][1]["rule"]
        for resident, worker, state in [
            ("no", "yes", "yes"),
            ("yes", "unknown", "yes"),
            ("no", "unknown", "unknown"),
            ("unknown", "no", "unknown"),
            ("no", "no", "no"),
        ]:
            with self.subTest(resident=resident, worker=worker):
                r = evaluate(rule, dict(age=30, resident=resident, worker=worker))
                self.assertEqual(r.state, state)
                if state == "yes":
                    self.assertFalse(r.pending)

    def test_unknown_and_boundaries(self):
        for age, count in [
            (0, 1),
            (18, 3),
            (60, 3),
            (61, 2),
            (70, 2),
            (71, 1),
            (81, 0),
        ]:
            self.assertEqual(
                len(list(matches(DEMO, {"age": age, "type": "unknown"}))), count
            )
        self.assertIsNone(next_question(DEMO, dict(age=35, type="life")))
        self.assertIsNone(
            next_question(DEMO, dict(age=35, type="accident", resident="yes"))
        )
        self.assertEqual(
            next_question(DEMO, dict(age=35, type="accident", resident="unknown")),
            "worker",
        )

    def test_normalized_in_each_language(self):
        q = DEMO["questions"]["type"]
        for lang in ("kn", "hi", "en"):
            for key, label in q["options"].items():
                self.assertEqual(
                    normalize(" " + label[lang] + " ", q["options"], lang), key
                )

    def test_evidence_gates(self):
        for mutation in ("source", "translation", "group", "channel"):
            cat = copy.deepcopy(DEMO)
            s = cat["schemes"][0]
            if mutation == "source":
                s["rule"]["evidence"] = "missing"
            if mutation == "translation":
                s["overview"]["text"]["kn"] = ""
            if mutation == "group":
                s["rule"] = {"group": "any", "items": [], "evidence": "fixture"}
            if mutation == "channel":
                s["status"] = "published"
            with self.assertRaises(ValueError):
                validate(cat, "demo")


class Screens(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "sessions")
        self.app = create_app(
            dict(TESTING=True, SESSION_PATH=self.path, CATALOG_MODE="local")
        )
        self.c = self.app.test_client()
        self.get("/")

    def get(self, path):
        self.r = self.c.get(path, follow_redirects=True)
        return self.r

    def post(self, path, **values):
        token = re.search(r'name="csrf" value="([^"]+)', self.r.text).group(1)
        self.r = self.c.post(
            path, data={"csrf": token, **values}, follow_redirects=True
        )
        return self.r

    def onboard(self, lang="en", age="35"):
        self.post("/", lang=lang)
        for step,answer in (("name","Demo"),("age",age),("budget","")):
            self.confirm_step(step,answer,**({"unsure":"on"} if step=="budget" else {}))
        self.assertEqual(self.r.request.path,"/home")

    def confirm_step(self,step,answer,**extra):
        self.post("/onboarding",action="continue",step=step,answer=answer,**extra)
        self.assertEqual(self.r.status_code,200)
        return self.r

    def test_each_language(self):
        for lang in ("kn","hi","en"):
            self.onboard(lang)
            self.get("/finder")
            self.post("/finder?q=type",answer=COPY["health"][lang])
            self.post("/finder?q=listed",answer=COPY["unknown"][lang])
            while self.r.request.path=="/finder":
                key=re.search(r'action="/finder\?q=([a-z_]+)',self.r.text)[1]
                self.post("/finder?q="+key,answer="unknown")
            self.assertIn(COPY["more"][lang],self.r.text)
            self.get("/assistant?topic=faq2")
            self.assertIn(COPY["faq2a"][lang],self.r.text)
            self.post("/reset")

    def test_change_and_switch(self):
        self.onboard()
        self.post("/finder?q=type",answer="life")
        self.post("/finder?q=account",answer="yes")
        self.assertIn("Potentially relevant",self.r.text)
        self.get("/")
        self.post("/",lang="kn")
        self.assertIn(COPY["potential"]["kn"],self.r.text)
        self.post("/finder?q=account",answer="no")
        self.assertIn(COPY["empty"]["kn"],self.r.text)
        self.post("/finder?q=type",answer="health")
        self.assertIn(LIVE["questions"]["listed"]["label"]["kn"],self.r.text)
        self.assertNotIn("?q=account",self.get("/answers").text)

    def test_save_compare_reset(self):
        self.onboard()
        self.post("/scheme/pmjjby/save",action="save")
        self.assertIn("PMJJBY",self.get("/saved").text)
        self.assertIn("PMSBY",self.get("/compare?id=pmsby&id=pmjjby").text)
        self.assertEqual(self.get("/compare?id=missing").status_code,422)
        self.post("/scheme/pmjjby/save",action="remove")
        self.assertNotIn("PMJJBY",self.get("/saved").text)
        self.post("/reset")
        self.assertEqual(self.get("/home").request.path,"/")

    def test_validation_and_no_match(self):
        self.post("/",lang="en")
        self.assertEqual(self.post("/onboarding",step="name",action="continue",answer=" ").status_code,422)
        self.confirm_step("name","Demo")
        self.assertEqual(self.post("/onboarding",step="age",action="continue",answer="140").status_code,422)
        self.confirm_step("age","85")
        for bad in ("NaN","-4",""):
            self.assertEqual(self.post("/onboarding",step="budget",action="continue",answer=bad).status_code,422)
        self.confirm_step("budget","0")
        self.assertEqual(self.post("/finder?q=type",answer="not an option").status_code,422)
        self.post("/finder?q=type",answer="life")
        self.assertIn("www.myscheme.gov.in",self.r.text)

    def test_step_integrity_and_language_switch(self):
        self.post("/",lang="en")
        self.post("/onboarding",step="budget",action="confirm")
        self.assertIn(COPY["ask_name"]["en"],self.r.text)
        self.confirm_step("name","Demo")
        self.post("/onboarding",step="age",action="continue",answer="೩೫")
        self.post("/onboarding",step="age",action="confirm",token="old")
        self.assertIn(COPY["ask_budget"]["en"],self.r.text)
        self.get("/")
        self.post("/",lang="kn")
        self.assertIn(COPY["ask_budget"]["kn"],self.r.text)
        self.post("/onboarding",step="budget",action="back")
        self.confirm_step("age","36")
        self.assertIn(COPY["ask_budget"]["kn"],self.r.text)
        self.assertEqual(self.get("/results").request.path,"/onboarding")

    def test_verified_rule_boundaries(self):
        life,accident,health=LIVE["schemes"][:3]
        for age,renew,state in [(50,"no","yes"),(51,"unknown","unknown"),(54,"yes","yes"),(55,"yes","no")]:
            self.assertEqual(evaluate(life["rule"],dict(age=age,renew=renew,account="yes")).state,state)
        self.assertEqual(evaluate(accident["rule"],dict(age=70,account="yes")).state,"no")
        self.assertEqual(evaluate(health["rule"],dict(age=70,citizen="yes",listed="no")).state,"yes")
        self.assertEqual(evaluate(health["rule"],dict(age=35,listed="unknown")).state,"unknown")

    def test_session_expiry_and_protection(self):
        self.onboard()
        self.assertEqual(self.c.post("/reset").status_code, 400)
        with sqlite3.connect(self.path) as db:
            db.execute("update sessions set expires=0")
        self.assertEqual(self.get("/saved").request.path, "/")

    def test_guided_assistant_typed_input(self):
        for lang in ("kn", "hi", "en"):
            self.onboard(lang)
            self.post("/assistant", answer=COPY["faq3"][lang])
            self.assertIn(COPY["faq3a"][lang], self.r.text)
            self.assertEqual(
                self.post("/assistant", answer="unrelated").status_code, 200
            )
            self.post("/reset")

    def test_verified_cost_display_and_budget(self):
        self.onboard()
        self.get("/onboarding")
        for k,v in [("name","Demo"),("age","29"),("budget","100")]: self.confirm_step(k,v)
        synthetic = copy.deepcopy(DEMO)
        item = synthetic["schemes"][0]
        with patch("app.load_catalog", return_value=synthetic):
            for amount, label in [(120000, "within"), (120001, "over")]:
                item["premium"] = {"paise": amount, "frequency": "annual"}
                self.assertIn(COPY[label]["en"], self.get("/scheme/life").text)

    def test_database_error_does_not_show_fixtures(self):
        self.onboard()
        with patch("app.load_catalog", side_effect=ConnectionError):
            self.assertEqual(self.get("/compare").status_code, 503)
            self.assertNotIn("Canopy Life", self.r.text)

    def test_directory_filters_and_status(self):
        self.onboard()
        for query, expected in [('government=Karnataka&status=active','abark'),('category=farmer','pmfby'),('search=rsby&status=discontinued','rsby')]:
            page=self.get('/schemes?'+query).text
            self.assertIn('href="/scheme/'+expected+'"',page)
        self.assertNotIn('href="/scheme/pmjjby"',self.get('/schemes?age=80').text)
        self.assertNotIn('href="/scheme/arogya-bhagya-police"',self.get('/schemes?status=active').text)
        for s in LIVE['schemes']:
            self.assertIn(s['reviewed'],self.get('/scheme/'+s['id']).text)
        ids={s['id'] for s,_ in matches(LIVE,{'age':35,'type':'unknown'})}
        self.assertTrue(ids.isdisjoint({'rsby','arogya-bhagya-police'}))

    def test_conversation_and_tracking(self):
        self.onboard()
        self.post('/assistant',answer='Is there a scheme for farmers?')
        self.assertIn('PMFBY',self.r.text)
        self.post('/assistant',answer='What documents?')
        self.assertIn('PMFBY',self.r.text)
        self.post('/assistant',answer='PMFBY application status')
        self.assertIn('https://pmfby.gov.in/status',self.r.text)
        self.post('/help',feedback='yes')
        self.assertIn(COPY['thanks']['en'],self.r.text)

    def test_grounding_gateway(self):
        from guide import model_select
        from io import BytesIO
        import json
        default=[{'id':'pmsby','section':'cost'}]
        with patch.dict(os.environ,OPENAI_API_KEY="test"):
            data={'choices':[{'message':{'content':json.dumps({'rows':[{'id':'pmsby','section':'steps'},{'id':'invented','section':'rules'}]})}}]}
            with patch('guide.urlopen',return_value=BytesIO(json.dumps(data).encode())):
                self.assertEqual(model_select('PMSBY',LIVE['schemes'],default),[{'id':'pmsby','section':'steps'}])
            with patch('guide.urlopen',side_effect=TimeoutError):
                self.assertEqual(model_select('PMSBY',LIVE['schemes'],default),default)
