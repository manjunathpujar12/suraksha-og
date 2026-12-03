"""Real, socket-free PostgreSQL schema smoke test using an isolated cluster."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from catalog import ROOT, load_catalog


@unittest.skipUnless(
    os.getenv("TEST_SCHEMA") == "1", "Set TEST_SCHEMA=1 and install pgserver"
)
class StandaloneSchema(unittest.TestCase):
    def test_create_insert_and_read(self):
        import pgserver

        bin_dir = Path(pgserver.__file__).parent / "pginstall/bin"

        def quote(s):
            return "'" + s.replace("'", "''") + "'"

        statements = [(ROOT / "sql/schema.sql").read_text()]
        demo = load_catalog({"CATALOG_MODE": "local"})
        for i, (k, q) in enumerate(demo["questions"].items()):
            statements.append(
                f"INSERT INTO suraksha.questions VALUES ('published',{quote(k)},{i},{quote(json.dumps(q))});"
            )
        for s in demo["schemes"]:
            key = quote(s["id"])
            statements.extend(
                [
                    f"INSERT INTO suraksha.schemes VALUES({key},{quote(s['kind'])});",
                    f"INSERT INTO suraksha.versions VALUES({key},{s['version']},'published',{quote(json.dumps(s))});",
                    f"INSERT INTO suraksha.reviews(scheme_id,channel,version,reviewer,reviewed) VALUES({key},'published',{s['version']},'test','2026-12-01');",
                ]
            )
        statements.append(
            f"SELECT 'PASS_SCHEMA' AS result WHERE (SELECT count(*) FROM suraksha.reviews)={len(demo['schemes'])} AND (SELECT count(*) FROM suraksha.questions)={len(demo['questions'])} AND (SELECT record->'name'->>'en' FROM suraksha.versions WHERE scheme_id='pmjjby') LIKE '%PMJJBY%';"
        )
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [bin_dir / "initdb", "-D", tmp, "--no-locale", "-E", "UTF8"],
                capture_output=True,
                check=True,
            )
            proc = subprocess.run(
                [bin_dir / "postgres", "--single", "-D", tmp, "-j", "postgres"],
                input="\n".join(statements) + "\n",
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertNotIn("ERROR:", proc.stderr)
            self.assertIn("PASS_SCHEMA", proc.stdout)
