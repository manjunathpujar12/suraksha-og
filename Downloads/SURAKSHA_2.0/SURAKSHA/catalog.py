import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from strings import LANGS

ROOT = Path(__file__).resolve().parent


def check(ok, message):
    if not ok:
        raise ValueError(message)


def localized(value):
    check(
        isinstance(value, dict)
        and all(isinstance(value.get(k), str) and value[k].strip() for k in LANGS),
        "Missing translation",
    )


def official(url):
    parsed = urlsplit(url or "")
    host = parsed.hostname or ""
    approved = {
        s.strip().lower()
        for s in os.getenv("OFFICIAL_HOSTS", "").split(",")
        if s.strip()
    }
    return (
        parsed.scheme == "https"
        and not parsed.username
        and not parsed.password
        and (host.endswith((".gov.in", ".nic.in")) or host in approved)
    )


def validate(catalog, status):
    check(status in ("demo", "published"), "Invalid channel")
    questions = catalog["questions"]
    check(
        set(questions["type"]["options"]) >= {"life", "health", "accident", "unknown"},
        "Invalid protection choices",
    )
    for k, q in questions.items():
        check(
            re.fullmatch("[a-z][a-z0-9_]*", k) and k not in ("age", "budget", "name"),
            "Invalid question key",
        )
        localized(q["label"])
        check("unknown" in q["options"] and len(q["options"]) > 1, "Missing choices")
        for lab in q["options"].values():
            localized(lab)
    ids = set()
    for s in catalog["schemes"]:
        check(
            re.fullmatch("[a-z0-9-]+", s["id"]) and s["id"] not in ids,
            "Invalid or duplicate scheme",
        )
        ids.add(s["id"])
        check(
            s["status"] == status
            and s["kind"] in ("life", "accident", "health", "crop")
            and s["version"] >= 1,
            "Invalid version",
        )
        localized(s["name"])
        check(date.fromisoformat(s["reviewed"]) <= date.today(), "Future review date")
        sources = {src["id"]: src for src in s["sources"]}
        check(
            sources and len(sources) == len(s["sources"]),
            "Missing or repeated evidence",
        )
        for src in sources.values():
            localized(src["title"])
            check(src["passage"].strip(), "Missing evidence passage")
            if status == "published":
                check(official(src["url"]), "Official source required")

        def evidence(x):
            check(x["evidence"] in sources, "Missing evidence reference")

        def fact(x):
            localized(x["text"])
            evidence(x)

        def rule(x):
            evidence(x)
            if "group" in x:
                check(x["group"] in ("all", "any") and x["items"], "Invalid group")
                for child in x["items"]:
                    rule(child)
            else:
                fact(x)
                if x["field"] == "age":
                    check(
                        x["op"] == "range"
                        and len(x["value"]) == 2
                        and all(type(v) is int for v in x["value"])
                        and 0 <= x["value"][0] <= x["value"][1],
                        "Invalid age rule",
                    )
                else:
                    check(
                        x["field"] != "type"
                        and x["op"] == "eq"
                        and x["value"] != "unknown"
                        and x["value"] in questions[x["field"]]["options"],
                        "Invalid option rule",
                    )

        if "scheme_status" in s:
            check(s["scheme_status"] in ("active","unverified","suspended","discontinued"),"Unknown scheme status")
            localized(s["department"])
        if "cost_note" in s: fact(s["cost_note"])
        rule(s["rule"])
        fact(s["overview"])
        check(s["steps"], "Missing steps")
        for d in s["documents"]:
            check(
                d["kind"] in ("mandatory", "conditional"),
                "Document classification required",
            )
            fact(d)
        for note in s.get("notes", []):
            fact(note)
        for step in s["steps"]:
            fact(step)
        if s["premium"] is not None:
            p = s["premium"]
            check(
                status == "published"
                and p["frequency"] in ("monthly", "annual")
                and type(p["paise"]) is int
                and p["paise"] >= 0,
                "Invalid premium",
            )
            evidence(p)
        if status == "published" and s.get("scheme_status","active") == "active":
            check(
                official(s["application"])
                and any(src["url"] == s["application"] for src in sources.values()),
                "Reviewed application source required",
            )
        elif status=="demo":
            check(
                s["application"] is None
                and all(src["url"] is None for src in sources.values()),
                "Demo must be isolated",
            )
    return catalog


def connect():
    import psycopg

    return psycopg.connect(
        os.environ["DATABASE_URL"],
        connect_timeout=5,
        sslmode=os.getenv("DB_SSLMODE", "require"),
    )


def load_catalog(settings):
    mode = settings["CATALOG_MODE"]
    if mode in ("local", "demo"):
        return validate(
            json.loads((ROOT / "data/reviewed.json").read_text(encoding="utf8")), "published"
        )
    check(mode == "supabase", "Invalid catalogue mode")
    status = "published"
    with connect() as db:
        questions = dict(
            db.execute(
                "select key, definition from suraksha.questions where channel=%s order by position",
                (status,),
            ).fetchall()
        )
        if "protection_v2" in questions:
            current_type = questions.pop("protection_v2")
            questions = {"type": current_type, **{k:v for k,v in questions.items() if k!="type"}}
        rows = db.execute(
            "select distinct on (scheme_id) record from suraksha.versions where channel=%s order by scheme_id,version desc",
            (status,),
        ).fetchall()
    return validate({"questions": questions, "schemes": [r[0] for r in rows]}, status)
