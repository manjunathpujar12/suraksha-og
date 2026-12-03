
"""Anonymous, idle-expiring sessions. Serialize each request to prevent lost writes."""

import hashlib
import json
import os
import secrets
import sqlite3
import time
from contextlib import closing
from flask import g, request, abort


def install(app, path):

    # Vercel serverless filesystem is read-only except /tmp.
    if os.environ.get("VERCEL"):
        path = "/tmp/suraksha_sessions.db"

    # Create the database directory if it does not exist.
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    # Initialize the SQLite database.
    with closing(sqlite3.connect(path)) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS sessions "
            "(id TEXT PRIMARY KEY, expires INTEGER, data TEXT)"
        )
        db.execute(
            "CREATE INDEX IF NOT EXISTS expiry ON sessions(expires)"
        )
        db.commit()

    @app.cli.command("purge-sessions")
    def purge_sessions():
        """Remove expired sessions."""
        with closing(sqlite3.connect(path)) as db:
            db.execute(
                "DELETE FROM sessions WHERE expires <= ?",
                (int(time.time()),)
            )
            db.commit()

    @app.before_request
    def load():
        if request.endpoint == "static":
            return

        db = g.db = sqlite3.connect(path, timeout=12)
        db.execute("BEGIN IMMEDIATE")

        now = int(time.time())
        db.execute(
            "DELETE FROM sessions WHERE expires <= ?",
            (now,)
        )

        token = request.cookies.get("suraksha", "")
        digest = hashlib.sha256(token.encode()).hexdigest()

        found = db.execute(
            "SELECT data FROM sessions WHERE id = ?",
            (digest,)
        ).fetchone()

        g.token = token if found else secrets.token_urlsafe(32)
        g.sid = hashlib.sha256(g.token.encode()).hexdigest()

        g.state = (
            json.loads(found[0])
            if found
            else {"csrf": secrets.token_urlsafe(24)}
        )

        if request.method == "POST" and not secrets.compare_digest(
            request.form.get("csrf", "").encode(),
            g.state["csrf"].encode()
        ):
            abort(400)

    @app.after_request
    def persist(response):
        if not hasattr(g, "state"):
            return response

        if getattr(g, "clear", False):
            g.db.execute(
                "DELETE FROM sessions WHERE id = ?",
                (g.sid,)
            )
            response.delete_cookie("suraksha")

        elif response.status_code < 500:
            g.db.execute(
                "INSERT OR REPLACE INTO sessions VALUES (?, ?, ?)",
                (
                    g.sid,
                    int(time.time()) + 10 * 365 * 24 * 60 * 60,
                    json.dumps(g.state)
                )
            )

            response.set_cookie(
                "suraksha",
                g.token,
                max_age=10 * 365 * 24 * 60 * 60,
                httponly=True,
                samesite="Lax",
                secure=app.config["SECURE_COOKIE"]
            )

        g.db.commit()

        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"

        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; "
            "base-uri 'none'; frame-ancestors 'none'; "
            "form-action 'self'"
        )

        return response

    @app.teardown_request
    def close(_):
        if hasattr(g, "db"):
            g.db.close()
