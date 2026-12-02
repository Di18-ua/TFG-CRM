from flask import Flask

from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    from . import db
    db.init_app(app)

    # Los blueprints se registran aquí según se vayan implementando:
    # from . import empresas, contactos, oportunidades, interacciones
    from . import auth, contactos, empresas, inicio, interacciones, oportunidades
    app.register_blueprint(auth.bp)
    app.register_blueprint(empresas.bp)
    app.register_blueprint(contactos.bp)
    app.register_blueprint(oportunidades.bp)
    app.register_blueprint(interacciones.bp)
    app.register_blueprint(inicio.bp)

    @app.template_filter("euros")
    def euros(valor):
        """3000 -> '3.000,00 €' (formato español, dos decimales)."""
        texto = f"{float(valor or 0):,.2f}"
        return texto.replace(",", "_").replace(".", ",").replace("_", ".") + " €"

    return app
