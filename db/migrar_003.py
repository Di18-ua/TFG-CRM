"""Migración 003: varios pipelines por usuario.

Crea la tabla pipeline, da a cada usuario un pipeline inicial y asigna a él sus
oportunidades actuales.

Uso (una sola vez, con la BD ya creada):  python db/migrar_003.py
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

cur.execute("""CREATE TABLE IF NOT EXISTS pipeline (
  id INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT NOT NULL,
  nombre VARCHAR(80) NOT NULL,
  creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id) REFERENCES usuario(id) ON DELETE CASCADE
) ENGINE=InnoDB""")

# Un pipeline inicial para cada usuario que no tenga ninguno
cur.execute("""INSERT INTO pipeline (usuario_id, nombre)
               SELECT u.id, 'Mi pipeline' FROM usuario u
               WHERE NOT EXISTS (SELECT 1 FROM pipeline p WHERE p.usuario_id = u.id)""")

cur.execute("""SELECT COUNT(*) FROM information_schema.columns
               WHERE table_schema=%s AND table_name='oportunidad' AND column_name='pipeline_id'""",
            (Config.DB_NAME,))
if cur.fetchone()[0] == 0:
    cur.execute("ALTER TABLE oportunidad ADD COLUMN pipeline_id INT NULL")
    cur.execute("""UPDATE oportunidad o
                   JOIN (SELECT usuario_id, MIN(id) AS id FROM pipeline GROUP BY usuario_id) p
                     ON p.usuario_id = o.usuario_id
                   SET o.pipeline_id = p.id""")
    cur.execute("ALTER TABLE oportunidad MODIFY pipeline_id INT NOT NULL")
    cur.execute("""ALTER TABLE oportunidad ADD CONSTRAINT fk_oportunidad_pipeline
                   FOREIGN KEY (pipeline_id) REFERENCES pipeline(id) ON DELETE CASCADE""")
    print("Oportunidades asignadas a su pipeline.")

con.commit()
cur.close()
con.close()
print("Migración 003 completada.")
