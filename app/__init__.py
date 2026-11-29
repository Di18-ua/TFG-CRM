from flask import Flask, redirect, url_for

from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    from . import db
    db.init_app(app)

    # Los blueprints se registran aquí según se vayan implementando:
    # from . import empresas, contactos, oportunidades, interacciones
    from . import auth, contactos, empresas, interacciones, oportunidades
    app.register_blueprint(auth.bp)
    app.register_blueprint(empresas.bp)
    app.register_blueprint(contactos.bp)
    app.register_blueprint(oportunidades.bp)
    app.register_blueprint(interacciones.bp)

    @app.route("/")
    @auth.login_required
    def index():
        return redirect(url_for("oportunidades.pipeline"))

    return app
