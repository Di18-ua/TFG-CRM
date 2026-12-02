"""Migración 001: etapas nuevas del pipeline + notas múltiples por oportunidad.

Uso (una sola vez, con la BD ya creada):  python db/migrar_001.py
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


def una(sql, params=()):
    cur.execute(sql, params)
    return cur.fetchone()


# 1) Tabla de notas
cur.execute("""CREATE TABLE IF NOT EXISTS nota_oportunidad (
  id INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT NOT NULL,
  oportunidad_id INT NOT NULL,
  texto TEXT NOT NULL,
  creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id) REFERENCES usuario(id) ON DELETE CASCADE,
  FOREIGN KEY (oportunidad_id) REFERENCES oportunidad(id) ON DELETE CASCADE
) ENGINE=InnoDB""")

# 2) Pasar la antigua columna 'notas' a la tabla nueva y borrarla
if una("""SELECT COUNT(*) FROM information_schema.columns
          WHERE table_schema=%s AND table_name='oportunidad' AND column_name='notas'""",
       (Config.DB_NAME,))[0]:
    cur.execute("""INSERT INTO nota_oportunidad (usuario_id, oportunidad_id, texto, creado_en)
                   SELECT usuario_id, id, notas, creado_en FROM oportunidad
                   WHERE notas IS NOT NULL AND TRIM(notas) <> ''""")
    cur.execute("ALTER TABLE oportunidad DROP COLUMN notas")
    print("Notas antiguas migradas.")

# 3) Etapas nuevas
tipo = una("""SELECT column_type FROM information_schema.columns
              WHERE table_schema=%s AND table_name='oportunidad' AND column_name='etapa'""",
           (Config.DB_NAME,))[0]
if "negociacion" in tipo:
    cur.execute("""ALTER TABLE oportunidad MODIFY etapa ENUM('nueva','contactada','propuesta',
        'negociacion','ganada','perdida','pendiente','contactado','interesado','ganado','perdido')
        NOT NULL DEFAULT 'pendiente'""")
    for viejo, nuevo in (("nueva", "pendiente"), ("contactada", "contactado"),
                         ("negociacion", "propuesta"), ("ganada", "ganado"),
                         ("perdida", "perdido")):
        cur.execute("UPDATE oportunidad SET etapa=%s WHERE etapa=%s", (nuevo, viejo))
    cur.execute("""ALTER TABLE oportunidad MODIFY etapa ENUM('pendiente','contactado',
        'interesado','propuesta','ganado','perdido') NOT NULL DEFAULT 'pendiente'""")
    print("Etapas actualizadas.")

con.commit()
cur.close()
con.close()
print("Migración 001 completada.")
