"""Optional integration suite. Uses a brand-new disposable PostgreSQL cluster."""

import copy
import os
import socket
import secrets
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from catalog import ROOT, connect, load_catalog
from import_catalog import ingest
from app import create_app


@unittest.skipUnless(
    os.getenv("TEST_POSTGRES") == "1", "Set TEST_POSTGRES=1 and install pgserver"
)
class PostgreSQL(unittest.TestCase):
    def test_import_review_adapter_and_screens(self):
        import pgserver

        with tempfile.TemporaryDirectory() as tmp:
            bins = Path(pgserver.__file__).parent / "pginstall" / "bin"
            data = Path(tmp) / "pgdata"
            password = secrets.token_urlsafe(24)
            pwfile = Path(tmp) / "pw"
            pwfile.write_text(password)
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", 0))
                port = listener.getsockname()[1]
            subprocess.run([bins/"initdb","-D",data,"-U","tester","--auth=scram-sha-256",
                            "--pwfile",pwfile,"--no-locale","-E","UTF8"],check=True,capture_output=True)
            options = f"-h 127.0.0.1 -p {port} -c unix_socket_directories=''"
            subprocess.run([bins/"pg_ctl","-D",data,"-l",Path(tmp)/"server.log","-o",options,"-w","start"],
                           check=True,capture_output=True)
            uri = f"postgresql://tester:{password}@127.0.0.1:{port}/postgres"
            try:
                with patch.dict(
                    os.environ, DATABASE_URL=uri, DB_SSLMODE="disable"
                ):
                    with connect() as db:
                        db.execute((ROOT / "sql/schema.sql").read_text())
                    demo = load_catalog({"CATALOG_MODE": "local"})
                    legacy=copy.deepcopy(demo)
                    legacy["schemes"]=legacy["schemes"][:3]
                    for v in legacy["schemes"]: v["version"]=1
                    legacy["questions"]={k:v for k,v in legacy["questions"].items() if k in ("type","account","renew","citizen","listed")}
                    legacy["questions"]["type"]["options"].pop("crop")
                    ingest(legacy,"published","legacy test")
                    ingest(demo, "published", "integration test")
                    ingest(demo, "published", "integration test")
                    config = dict(
                        CATALOG_MODE="supabase",
                        CATALOG_CHANNEL="published",
                        SESSION_PATH=tmp + "/sessions",
                    )
                    self.assertEqual(
                        load_catalog(config)["questions"], demo["questions"]
                    )
                    self.assertEqual(len(load_catalog(config)["schemes"]), len(demo["schemes"]))
                    with connect() as db:
                        self.assertEqual(
                            db.execute(
                                "select count(*) from suraksha.reviews"
                            ).fetchone()[0],
                            len(demo["schemes"])+3,
                        )
                    changed = copy.deepcopy(demo)
                    changed["schemes"][0]["name"]["en"] = "Changed"
                    with self.assertRaises(ValueError):
                        ingest(changed, "published", "integration test")
                    changed["schemes"][0]["version"] += 1
                    ingest(changed, "published", "integration test")
                    client = create_app(config).test_client()
                    import re

                    r = client.get("/")
                    csrf = re.search(r'name="csrf" value="([^"]+)', r.text)[1]
                    client.post("/", data=dict(csrf=csrf, lang="en"))
                    for step,answer in [("name","Demo"),("age","30"),("budget","30")]:
                        review=client.post("/onboarding",data=dict(csrf=csrf,step=step,action="continue",answer=answer),follow_redirects=True)
                    self.assertIn("Changed", client.get("/scheme/pmjjby").text)
            finally:
                subprocess.run([bins/"pg_ctl","-D",data,"-w","stop"],check=True,capture_output=True)
