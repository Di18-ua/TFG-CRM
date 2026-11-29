"""Conexión a MySQL y funciones de ayuda para consultar y modificar datos."""
import mysql.connector
from flask import current_app, g


def get_db():
    """Devuelve la conexión de la petición actual (se crea la primera vez)."""
    if "db" not in g:
        g.db = mysql.connector.connect(
            host=current_app.config["DB_HOST"],
            user=current_app.config["DB_USER"],
            password=current_app.config["DB_PASSWORD"],
            database=current_app.config["DB_NAME"],
            charset="utf8mb4",
        )
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=(), one=False):
    """SELECT: devuelve una lista de diccionarios (o uno solo / None si one=True)."""
    cursor = get_db().cursor(dictionary=True)
    cursor.execute(sql, params)
    filas = cursor.fetchall()
    cursor.close()
    if one:
        return filas[0] if filas else None
    return filas


def execute(sql, params=()):
    """INSERT / UPDATE / DELETE: confirma el cambio y devuelve el id insertado."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(sql, params)
    db.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    return nuevo_id


def init_app(app):
    app.teardown_appcontext(close_db)
