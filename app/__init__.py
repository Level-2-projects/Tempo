import os

from urllib.parse import urlparse

from flask import Flask, redirect, request, session, url_for

from . import auth, db, views
from .i18n import translate_html


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLOWGUARD_SECRET", "dev-change-me"),
        DATABASE=os.path.join(app.instance_path, "flowguard.sqlite"),
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(views.bp)

    @app.route("/")
    def index():
        return redirect(url_for("views.projects"))

    @app.context_processor
    def inject_lang():
        return {"lang": session.get("lang", "en")}

    @app.route("/lang/<code>")
    def set_lang(code):
        if code in ("en", "ar"):
            session["lang"] = code
        ref = request.referrer
        back = ref if ref and urlparse(ref).netloc == request.host else url_for("views.projects")
        return redirect(back)

    @app.after_request
    def localize(resp):
        if session.get("lang") == "ar" and resp.mimetype == "text/html" and not resp.direct_passthrough:
            resp.set_data(translate_html(resp.get_data(as_text=True)))
        return resp

    return app
