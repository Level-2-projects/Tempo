import hmac
import os
import re
import secrets
from urllib.parse import urlparse

from flask import Flask, redirect, render_template, request, session, url_for

from . import auth, db, planner, reviews, views
from .i18n import RAW_CLOSE, RAW_OPEN, t, translate_html


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    production = os.environ.get("TEMPO_ENV", "development").lower() == "production"
    secret = os.environ.get("TEMPO_SECRET") or os.environ.get("FLOWGUARD_SECRET")
    if production and not secret:
        raise RuntimeError("Set the TEMPO_SECRET environment variable before running in production.")
    db_path = os.path.join(app.instance_path, "tempo.sqlite")
    old_db = os.path.join(
        app.instance_path, "flowguard.sqlite"
    )  # databases made before the rename still open
    if not os.path.exists(db_path) and os.path.exists(old_db):
        db_path = old_db
    app.config.from_mapping(
        SECRET_KEY=secret or "dev-change-me",
        DATABASE=db_path,
        CSRF_ENABLED=True,
        MAX_CONTENT_LENGTH=10 * 1024 * 1024,
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    app.jinja_env.globals["tf"] = t  # templates can build a sentence around their own data
    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(views.bp)
    app.register_blueprint(reviews.bp)
    app.register_blueprint(planner.bp)

    @app.route("/")
    def index():
        return redirect(url_for("views.projects"))

    def csrf_token():
        if "_csrf" not in session:
            session["_csrf"] = secrets.token_hex(16)
        return session["_csrf"]

    @app.before_request
    def check_csrf():
        if not app.config["CSRF_ENABLED"] or request.method in ("GET", "HEAD", "OPTIONS"):
            return
        sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token") or ""
        if not hmac.compare_digest(sent, session.get("_csrf", "")):
            return render_template(
                "error.html",
                code=400,
                message=t(
                    "Your session expired or the form is not valid. Go back, reload the page and try again."
                ),
            ), 400

    @app.errorhandler(403)
    @app.errorhandler(404)
    def http_error(err):
        """A page of our own instead of the browser's English error page."""
        message = (
            t("This page does not exist.") if err.code == 404 else t("You do not have access to this page.")
        )
        return render_template("error.html", code=err.code, message=message), err.code

    @app.context_processor
    def inject_globals():
        return {"lang": session.get("lang", "en"), "csrf_token": csrf_token}

    @app.template_filter("raw")
    def raw_text(value):
        """Mark a value as user data so the Arabic pass leaves it alone."""
        text = "" if value is None else str(value)
        return RAW_OPEN + text + RAW_CLOSE if session.get("lang") == "ar" else text

    @app.route("/lang/<code>")
    def set_lang(code):
        if code in ("en", "ar"):
            session["lang"] = code
        ref = request.referrer
        back = ref if ref and urlparse(ref).netloc == request.host else url_for("views.projects")
        return redirect(back)

    @app.after_request
    def add_csrf_inputs(resp):
        """Put the hidden token into every POST form so templates stay clean."""
        if resp.mimetype == "text/html" and not resp.direct_passthrough:
            field = f'<input type="hidden" name="csrf_token" value="{csrf_token()}">'
            page = re.sub(
                r'(<form\b[^>]*\bmethod="post"[^>]*>)',
                lambda m: m.group(1) + field,
                resp.get_data(as_text=True),
                flags=re.I,
            )
            resp.set_data(page)
        return resp

    @app.after_request
    def localize(resp):
        if session.get("lang") == "ar" and resp.mimetype == "text/html" and not resp.direct_passthrough:
            resp.set_data(translate_html(resp.get_data(as_text=True)))
        return resp

    return app
