from flask import Flask

from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    from . import db
    db.init_app(app)

    # Los blueprints se registran aquí según se vayan implementando:
    # from . import empresas, contactos, oportunidades, interacciones
    from . import auth, contactos, empresas
    app.register_blueprint(auth.bp)
    app.register_blueprint(empresas.bp)
    app.register_blueprint(contactos.bp)

    @app.route("/")
    @auth.login_required
    def index():
        return "CRM en construcción"

    return app
