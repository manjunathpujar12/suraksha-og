"""Validate a whole batch before atomically adding reviewed versions."""

import argparse
import json
from pathlib import Path
from dotenv import load_dotenv
from psycopg.types.json import Jsonb
from catalog import validate, connect, check


def ingest(cat, channel, reviewer):
    validate(cat, channel)
    check(reviewer.strip(), "Reviewer required")
    with connect() as db:
        db.execute("SELECT pg_advisory_xact_lock(9134678)")
        for i, (k, q) in enumerate(cat["questions"].items()):
            # Keep the original question version available to historical reviews.
            # Negative position is reserved for the newer protection question.
            if k == "type" and "crop" in q["options"]:
                k, i = "protection_v2", -1
            row = db.execute(
                "SELECT definition,position FROM suraksha.questions WHERE channel=%s AND key=%s",
                (channel, k),
            ).fetchone()
            if row:
                check(
                    row == (q, i),
                    "Existing question changed. Use a new key and append it.",
                )
            else:
                db.execute(
                    "INSERT INTO suraksha.questions VALUES(%s,%s,%s,%s)",
                    (channel, k, i, Jsonb(q)),
                )
        for s in cat["schemes"]:
            db.execute(
                "INSERT INTO suraksha.schemes VALUES(%s,%s) ON CONFLICT DO NOTHING",
                (s["id"], s["kind"]),
            )
            check(
                db.execute(
                    "SELECT kind FROM suraksha.schemes WHERE id=%s", (s["id"],)
                ).fetchone()[0]
                == s["kind"],
                "Type changed",
            )
            key = (s["id"], channel, s["version"])
            old = db.execute(
                "SELECT record FROM suraksha.versions WHERE scheme_id=%s AND channel=%s AND version=%s",
                key,
            ).fetchone()
            if old:
                check(old[0] == s, "Existing version is immutable")
                continue
            db.execute(
                "INSERT INTO suraksha.versions(scheme_id,channel,version,record) VALUES(%s,%s,%s,%s)",
                (*key, Jsonb(s)),
            )
            db.execute(
                "INSERT INTO suraksha.reviews(scheme_id,channel,version,reviewer,reviewed) VALUES(%s,%s,%s,%s,%s)",
                (*key, reviewer, s["reviewed"]),
            )


if __name__ == "__main__":
    load_dotenv()
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("--channel", required=True, choices=["demo", "published"])
    p.add_argument("--reviewer", required=True)
    a = p.parse_args()
    ingest(json.loads(a.file.read_text(encoding="utf8")), a.channel, a.reviewer)
