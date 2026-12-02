"""Migración 002: próxima acción (fecha y texto) en las oportunidades.

Uso (una sola vez, con la BD ya creada):  python db/migrar_002.py
Es seguro ejecutarla más de una vez.
"""
import os
import sys

import mysql.connector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config  # noqa: E402

con = mysql.connector.connect(host=Config.DB_HOST, user=Config.DB_USER,
                              password=Config.DB_PASSWORD, database=Config.DB_NAME)
cur = con.cursor()


def existe(columna):
    cur.execute("""SELECT COUNT(*) FROM information_schema.columns
                   WHERE table_schema=%s AND table_name='oportunidad' AND column_name=%s""",
                (Config.DB_NAME, columna))
    return cur.fetchone()[0] > 0


if not existe("proxima_fecha"):
    cur.execute("ALTER TABLE oportunidad ADD COLUMN proxima_fecha DATE NULL")
if not existe("proxima_texto"):
    cur.execute("ALTER TABLE oportunidad ADD COLUMN proxima_texto VARCHAR(160) NULL")
con.commit()
cur.close()
con.close()
print("Migración 002 completada.")
