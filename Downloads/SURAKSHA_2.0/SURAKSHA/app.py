import os
from decimal import Decimal, InvalidOperation
from guide import retrieve, eligible_at_age
import re
from pathlib import Path
from flask import Flask, abort, g, redirect, render_template, request, url_for
from dotenv import load_dotenv
from catalog import load_catalog
from engine import matches, next_question, normalize
from sessions import install
from strings import COPY, LANGS


def create_app(config=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.update(
        CATALOG_MODE=os.getenv("CATALOG_MODE", "local"),
        CATALOG_CHANNEL="published",
        SECURE_COOKIE=os.getenv("SECURE_COOKIE") == "1",
        MAX_CONTENT_LENGTH=16000,
        SESSION_PATH=os.getenv("SESSION_PATH")
        or str(Path(app.instance_path) / "sessions.sqlite"),
    )
    app.config.update(config or {})
    install(app, app.config["SESSION_PATH"])

    def go(endpoint, **params):
        return redirect(url_for(endpoint, **params), 303)

    def catalog():
        if not hasattr(g, "catalog"):
            try:
                g.catalog = load_catalog(app.config)
            except Exception as exc:
                app.logger.error("Catalogue unavailable (%s)", type(exc).__name__)
                abort(503)
        return g.catalog

    def view(page, **ctx):
        return render_template("screen.html", page=page, **ctx)

    @app.context_processor
    def context():
        state = getattr(g, "state", {})
        lang = state.get("lang", "en")
        return dict(
            s=state,
            lang=lang,
            t=lambda k: COPY[k][lang],
            L=lambda val: val[lang],
            demo=False,
        )

    @app.before_request
    def guard():
        if request.endpoint in (None, "static", "language", "reset"):
            return
        if "lang" not in g.state:
            return go("language")
        if request.endpoint != "onboard" and "budget" not in g.state:
            return go("onboard")

    @app.route("/", methods=["GET", "POST"])
    def language():
        if request.method == "POST":
            lang = request.form.get("lang")
            if lang not in LANGS:
                abort(400)
            g.state["lang"] = lang
            last = g.state.get("return_to", "home")
            return (
                redirect(last, 303)
                if last.startswith("/") and not last.startswith("//")
                else go("home")
            )
        return view("language")

    @app.after_request
    def remember(resp):
        if (
            request.method == "GET"
            and resp.status_code == 200
            and request.endpoint not in ("static", "language", None)
            and hasattr(g, "state")
        ):
            g.state["return_to"] = request.full_path.rstrip("?")
        return resp

    @app.route("/onboarding", methods=["GET", "POST"])
    def onboard():
        steps = ("name", "age", "budget")
        draft = g.state.setdefault("onboarding", {"index": 0, "values": {}})
        index = draft["index"]
        field = steps[index]
        values = draft["values"]
        pending = draft.pop("pending", None)
        if pending: values[field] = pending["value"]

        def screen(error=None, raw=None):
            value = values.get(field, g.state.get(field, ""))
            return view("onboard", field=field, index=index,
                        value=value if raw is None else raw, error=error)

        if request.method == "GET":
            return screen()
        form = request.form
        if form.get("step") != field:
            return go("onboard")
        action = form.get("action")
        if action == "back":
            draft["index"] = max(0,index-1)
            return go("onboard")
        if action != "continue":
            return go("onboard")
        raw = form.get("answer", "").strip()
        try:
            if field == "name":
                if not raw or len(raw) > 60:
                    raise ValueError
                value = raw
            elif field == "age":
                if not re.fullmatch(r"\d{1,3}", raw) or not 0 <= int(raw) <= 125:
                    raise ValueError
                value = int(raw)
            elif "unsure" in form:
                value = None
            else:
                if not re.fullmatch(r"\d{1,9}(?:\.\d{1,2})?", raw):
                    raise ValueError
                amount = Decimal(raw)
                if amount > 100000000:
                    raise ValueError
                value = float(amount)
        except (ValueError, InvalidOperation):
            return screen("invalid", raw), 422
        values[field] = value
        if index == 2:
            g.state.update(values)
            del g.state["onboarding"]
            return go("home")
        draft["index"] += 1
        return go("onboard")

    @app.get("/home")
    def home():
        return view("home", records=[v for v in catalog()["schemes"] if v.get("scheme_status","active")=="active"][:3])

    @app.get("/schemes")
    def directory():
        records = catalog()["schemes"]
        governments = sorted({v.get("jurisdiction","Central") for v in records})
        f = request.args
        term = f.get("search","").strip().casefold()
        bands={"0–17":range(18),"18–59":range(18,60),"60–69":range(60,70),"70+":range(70,126)}
        def visible(v):
            tags = [v["kind"],*v.get("tags",[])]
            return (any(term in name.casefold() for name in [v["id"],*v["name"].values()])
                    and (not f.get("category") or f["category"] in tags)
                    and (not f.get("government") or v.get("jurisdiction","Central")==f["government"])
                    and (not f.get("status") or v.get("scheme_status","active")==f["status"])
                    and (not f.get("band") or any(eligible_at_age(v,a) for a in bands.get(f["band"],())))
                    and (not f.get("age") or (f["age"].isascii() and f["age"].isdigit() and len(f["age"])<=3 and eligible_at_age(v,int(f["age"])))))
        return view("directory", records=[v for v in records if visible(v)], governments=governments)

    @app.route("/help",methods=["GET","POST"])
    def helpdesk():
        if request.method=="POST":
            choice=request.form.get("feedback")
            if choice not in ("yes","no"): abort(400)
            prev=g.state.get("feedback")
            if prev!=choice:
                g.db.execute("CREATE TABLE IF NOT EXISTS feedback_counts(choice TEXT PRIMARY KEY,n INTEGER NOT NULL)")
                if prev:g.db.execute("UPDATE feedback_counts SET n=n-1 WHERE choice=?",(prev,))
                g.db.execute("INSERT INTO feedback_counts VALUES(?,1) ON CONFLICT(choice) DO UPDATE SET n=n+1",(choice,))
                g.state["feedback"]=choice
            return go("helpdesk")
        return view("helpdesk", records=catalog()["schemes"])

    @app.post("/reset")
    def reset():
        g.clear = True
        return go("language")

    def journey():
        c = catalog()
        answers = {"age": g.state["age"]}
        path = []
        while (k := next_question(c, answers)) is not None:
            path.append(k)
            if k not in g.state.get("answers", {}):
                break
            answers[k] = g.state["answers"][k]
        return answers, path

    @app.route("/finder", methods=["GET", "POST"])
    def finder():
        a, path = journey()
        q = request.args.get("q") or next_question(catalog(), a)
        if q is None:
            return go("results")
        if q not in path:
            return go("finder")
        spec = catalog()["questions"][q]
        idx = path.index(q)
        if request.method == "POST":
            v = normalize(
                request.form.get("answer", ""), spec["options"], g.state["lang"]
            )
            if v is not None:
                old = g.state.setdefault("answers", {})
                old[q] = v
                _, new_path = journey()
                g.state["answers"] = {k: old[k] for k in new_path if k in old}
                return go("finder")
            error = "invalid"
        else:
            error = None
        return view(
            "question",
            q=q,
            spec=spec,
            previous=path[idx - 1] if idx else None,
            current=a.get(q),
            error=error,
        ), 422 if error else 200

    @app.get("/answers")
    def answers():
        a, path = journey()
        return view(
            "answers",
            items=[(k, catalog()["questions"][k], a[k]) for k in path if k in a],
        )

    def completed():
        a, _ = journey()
        return next_question(catalog(), a) is None

    @app.get("/results")
    def results():
        if not completed():
            return go("finder")
        return view("results", items=list(matches(catalog(), journey()[0])))

    def scheme(key):
        record = next((s for s in catalog()["schemes"] if s["id"] == key), None)
        if not record:
            abort(404)
        return record

    @app.get("/scheme/<key>")
    def detail(key):
        return view("detail", item=scheme(key))

    @app.post("/scheme/<key>/save")
    def save(key):
        scheme(key)
        ids = g.state.setdefault("saved", [])
        if request.form.get("action") == "remove":
            if key in ids:
                ids.remove(key)
        elif key not in ids:
            ids.append(key)
        return go("detail", key=key)

    @app.get("/saved")
    def saved():
        return view(
            "saved",
            items=[
                s for s in catalog()["schemes"] if s["id"] in g.state.get("saved", [])
            ],
        )

    @app.get("/compare")
    def compare():
        records = catalog()["schemes"]
        keys = list(dict.fromkeys(request.args.getlist("id")))
        if len(keys) > 3 or any(k not in {s["id"] for s in records} for k in keys):
            return view(
                "compare", records=records, items=[], keys=[], error="pick"
            ), 422
        return view(
            "compare", records=records, keys=keys, items=[scheme(k) for k in keys]
        )

    @app.route("/assistant", methods=["GET", "POST"])
    def assistant():
        topics = {key: COPY[key] for key in ("faq1", "faq2", "faq3")}
        if request.method == "POST":
            selected = normalize(
                request.form.get("answer", ""), topics, g.state["lang"]
            )
            if selected:
                return go("assistant", topic=selected)
            question = request.form.get("answer","").strip()
            if not 1 <= len(question) <= 400:
                return view("assistant",topic="",error="invalid"),422
            response = retrieve(question,catalog()["schemes"],g.state)
            g.state["joint_query"] = bool(re.search(r"both|together|एक साथ|दोनों|ಒಟ್ಟಿಗೆ|ಎರಡೂ",question,re.I))
            g.state["response"] = response
            return go("assistant")
        topic = request.args.get("topic", "")
        if topic and topic not in ("faq1", "faq2", "faq3"):
            abort(404)
        return view("assistant", topic=topic, response=g.state.get("response"), lookup={v["id"]:v for v in catalog()["schemes"]})

    for code in (400, 404, 405, 413, 500, 503):
        app.register_error_handler(
            code,
            lambda e: (
                view("error", error="expired" if e.code == 400 else "error"),
                e.code,
            ),
        )
    return app


app = create_app()
