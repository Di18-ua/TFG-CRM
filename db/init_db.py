"""Crea la base de datos y las tablas ejecutando db/schema.sql.

Uso (desde la carpeta del proyecto):  python db/init_db.py
Necesita el fichero .env con DB_HOST, DB_USER y DB_PASSWORD.
"""
import os
import sys

import mysql.connector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config  # noqa: E402

ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
with open(ruta, encoding="utf-8") as f:
    sql = f.read()

conexion = mysql.connector.connect(
    host=Config.DB_HOST, user=Config.DB_USER, password=Config.DB_PASSWORD
)
cursor = conexion.cursor()
# Se ejecuta sentencia a sentencia (quitando comentarios de línea completa)
sql = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))
for sentencia in sql.split(";"):
    if sentencia.strip():
        cursor.execute(sentencia)
conexion.commit()
cursor.close()
conexion.close()
print("Base de datos creada correctamente.")
