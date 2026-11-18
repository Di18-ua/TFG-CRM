from flask import Flask

from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Los blueprints se registran aquí según se vayan implementando:
    # from . import auth, empresas, contactos, oportunidades, interacciones

    @app.route("/")
    def index():
        return "CRM en construcción"

    return app
