
"""Anonymous sessions stored in Supabase PostgreSQL."""

import hashlib
import json
import os
import secrets
from datetime import datetime, timedelta, timezone

from flask import g, request, abort, make_response
from supabase import create_client


SESSION_DAYS = 400


def utc_now():
    return datetime.now(timezone.utc)


def install(app, path=None):
    # Connect to the Suraksha Supabase project.
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

    if not supabase_url or not supabase_key:
        raise RuntimeError(
            "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY environment variable."
        )

    supabase = create_client(supabase_url, supabase_key)

    @app.cli.command("purge-sessions")
    def purge_sessions():
        """Remove expired anonymous sessions."""
        now = utc_now().isoformat()

        result = (
            supabase.table("anonymous_sessions")
            .delete()
            .lt("expires_at", now)
            .execute()
        )

        print("Expired sessions cleanup completed.")

    @app.before_request
    def load():
        if request.endpoint == "static":
            return

        token = request.cookies.get("suraksha", "")
        digest = hashlib.sha256(token.encode()).hexdigest()
        now = utc_now().isoformat()

        try:
            result = (
                supabase.table("anonymous_sessions")
                .select("data")
                .eq("id", digest)
                .gt("expires_at", now)
                .limit(1)
                .execute()
            )
        except Exception:
            app.logger.exception("Could not load anonymous session from Supabase.")
            abort(503, description="Session storage is temporarily unavailable.")

        found = result.data[0] if result.data else None

        g.token = token if found else secrets.token_urlsafe(32)
        g.sid = hashlib.sha256(g.token.encode()).hexdigest()

        if found and isinstance(found.get("data"), dict):
            g.state = found["data"]
        else:
            g.state = {}

        # Ensure every session has a CSRF token.
        if not g.state.get("csrf"):
            g.state["csrf"] = secrets.token_urlsafe(24)

        if request.method == "POST" and not secrets.compare_digest(
            request.form.get("csrf", "").encode(),
            g.state["csrf"].encode()
        ):
            abort(400)

    @app.after_request
    def persist(response):
        if not hasattr(g, "state"):
            return response

        try:
            if getattr(g, "clear", False):
                (
                    supabase.table("anonymous_sessions")
                    .delete()
                    .eq("id", g.sid)
                    .execute()
                )
                response.delete_cookie("suraksha")

            elif response.status_code < 500:
                now = utc_now()
                expires = now + timedelta(days=SESSION_DAYS)

                (
                    supabase.table("anonymous_sessions")
                    .upsert(
                        {
                            "id": g.sid,
                            "data": g.state,
                            "updated_at": now.isoformat(),
                            "expires_at": expires.isoformat(),
                        },
                        on_conflict="id",
                    )
                    .execute()
                )

                response.set_cookie(
                    "suraksha",
                    g.token,
                    max_age=SESSION_DAYS * 24 * 60 * 60,
                    httponly=True,
                    samesite="Lax",
                    secure=app.config["SECURE_COOKIE"],
                )

        except Exception:
            app.logger.exception("Could not save anonymous session to Supabase.")
            response = make_response(
                "Session storage is temporarily unavailable. Please try again.",
                503,
            )

        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"

        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; "
            "base-uri 'none'; frame-ancestors 'none'; "
            "form-action 'self'"
        )

        return response
