"""Prueba automática del flujo completo de la aplicación.

Ejecuta la app Flask con el cliente de pruebas y una base de datos SQLite en
memoria (creada a partir de db/schema.sql) en lugar de MySQL, de modo que no
toca los datos reales.

Uso (desde la carpeta del proyecto):  python tests/test_flujo.py
"""
import os
import re
import sqlite3
import sys
import datetime
from decimal import Decimal

PROY = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROY)

sqlite3.register_converter("DATE", lambda b: datetime.date.fromisoformat(b.decode()))
sqlite3.register_converter("DATETIME", lambda b: datetime.datetime.fromisoformat(b.decode()))
sqlite3.register_adapter(Decimal, str)
sqlite3.register_converter("DECIMAL", lambda b: Decimal(b.decode()))

con = sqlite3.connect(":memory:", detect_types=sqlite3.PARSE_DECLTYPES, check_same_thread=False)
con.row_factory = lambda cur, row: {d[0]: row[i] for i, d in enumerate(cur.description)}
con.execute("PRAGMA foreign_keys = ON")

ddl = open(f"{PROY}/db/schema.sql", encoding="utf-8").read()
ddl = "\n".join(l for l in ddl.splitlines() if not l.strip().startswith("--"))
ddl = re.sub(r"CREATE DATABASE[^;]*;|USE crm;", "", ddl)
ddl = re.sub(r"ENUM\([^)]*\)", "TEXT", ddl)
ddl = ddl.replace("INT AUTO_INCREMENT PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
ddl = re.sub(r"\) ENGINE=InnoDB", ")", ddl)
con.executescript(ddl)

import app.db as dbmod
def query(sql, params=(), one=False):
    cur = con.execute(sql.replace("%s", "?"), tuple(params))
    filas = cur.fetchall()
    return (filas[0] if filas else None) if one else filas
def execute(sql, params=()):
    cur = con.execute(sql.replace("%s", "?"), tuple(params))
    con.commit()
    return cur.lastrowid
dbmod.query, dbmod.execute = query, execute

from app import create_app
app = create_app(); app.config["TESTING"] = True
fallos = []
def ok(cond, msg):
    print(("OK    " if cond else "FALLA ") + msg)
    if not cond: fallos.append(msg)

def cliente(): return app.test_client()
a = cliente()
def txt(r): return r.get_data(as_text=True)

r = a.get("/"); ok(r.status_code == 302 and "/login" in r.headers["Location"], "sin sesión redirige a /login")
r = a.post("/registro", data={"nombre": "Ana", "email": "ana@x.es", "password": "123"})
ok("al menos 6" in txt(r) and 'value="ana@x.es"' in txt(r), "registro: error junto al campo y conserva nombre/correo")
r = a.post("/registro", data={"nombre": "Ana", "email": "ana@x.es", "password": "secreto1"}); ok(r.status_code == 302, "registro correcto")
r = a.post("/registro", data={"nombre": "Ana", "email": "ana@x.es", "password": "secreto1"}); ok("Ya existe" in txt(r), "correo repetido avisa")
r = a.post("/login", data={"email": "ana@x.es", "password": "mal"}); ok("incorrectos" in txt(r) and 'value="ana@x.es"' in txt(r), "login erróneo conserva correo")
r = a.post("/login", data={"email": "ana@x.es", "password": "secreto1"}); ok(r.status_code == 302, "login correcto")
r = a.get("/"); ok(r.status_code == 200 and ", Ana" in txt(r), "inicio carga")

r = a.post("/empresas/nueva", data={"nombre": "  ", "sector": "Hostelería", "telefono": "600"})
ok("obligatorio" in txt(r) and "Hostelería" in txt(r) and 'value="600"' in txt(r), "empresa: error junto al campo y conserva lo tecleado")
r = a.post("/empresas/nueva", data={"nombre": "Acme", "sector": "Marketing"}); ok(r.status_code == 302, "empresa creada")
eid = int(r.headers["Location"].rstrip("/").split("/")[-1])
ok("Acme" in txt(a.get("/empresas/")), "listado muestra la empresa")
ok("Acme" in txt(a.get("/empresas/?q=mark")) and "Acme" not in txt(a.get("/empresas/?q=zzz")), "buscador funciona")
r = a.post(f"/empresas/{eid}/editar", data={"nombre": "", "sector": "Otro"}); ok("obligatorio" in txt(r) and "Otro" in txt(r), "editar empresa: error y conserva")
r = a.post(f"/empresas/{eid}/editar", data={"nombre": "Acme SL", "sector": "Marketing"}); ok(r.status_code == 302, "editar empresa")

r = a.post(f"/empresas/{eid}/contactos/nuevo", data={"nombre": "", "cargo": "CEO"}); ok("obligatorio" in txt(r) and "CEO" in txt(r), "contacto: error y conserva")
r = a.post(f"/empresas/{eid}/contactos/nuevo", data={"nombre": "Luis", "cargo": "CEO"}); ok(r.status_code == 302, "contacto creado")
cid = query("SELECT id FROM contacto", one=True)["id"]

r = a.post("/oportunidades/nueva", data={"titulo": "Web", "empresa_id": eid, "importe": "-5"})
ok("negativo" in txt(r) and 'value="Web"' in txt(r), "oportunidad: importe negativo -> error y conserva título")
r = a.post("/oportunidades/nueva", data={"titulo": "", "empresa_id": eid, "importe": "10"}); ok("obligatorio" in txt(r), "oportunidad: título vacío")
r = a.post("/oportunidades/nueva", data={"titulo": "Web corporativa", "empresa_id": eid, "importe": "3000"}); ok(r.status_code == 302, "oportunidad creada")
oid = query("SELECT id FROM oportunidad", one=True)["id"]
p = txt(a.get("/oportunidades/")); ok("3.000,00 €" in p, "pipeline muestra 3.000,00 €"); ok("Pendiente de contactar" in p, "pipeline con etapas nuevas")
r = a.post(f"/oportunidades/{oid}/etapa", data={"etapa": "propuesta"}, headers={"X-Requested-With": "fetch"}); ok(r.status_code == 204, "cambiar etapa por arrastre (204)")
r = a.post(f"/oportunidades/{oid}/etapa", data={"etapa": "negociacion"}); ok(r.status_code == 400, "etapa antigua rechazada")
r = a.post(f"/oportunidades/{oid}/notas", data={"texto": "Llamar el jueves"}); ok(r.status_code == 200 and r.get_json()["texto"] == "Llamar el jueves", "añadir nota (JSON con fecha)")
nid = r.get_json()["id"]; ok("Llamar el jueves" in txt(a.get("/oportunidades/")), "nota visible en el pipeline")
ayer = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
r = a.post(f"/oportunidades/{oid}/editar", data={"titulo": "Web corporativa", "importe": "4500", "etapa": "propuesta", "proxima_texto": "Enviar presupuesto", "proxima_fecha": ayer})
ok(r.status_code == 302, "editar oportunidad con próxima acción")
ok("vencida" in txt(a.get("/oportunidades/")) and "vencida" in txt(a.get("/")), "acción vencida marcada en pipeline e inicio")
r = a.post(f"/oportunidades/{oid}/editar", data={"titulo": "Web", "importe": "x", "etapa": "propuesta"}); ok("número" in txt(r), "importe no numérico -> error")
d = txt(a.get(f"/empresas/{eid}")); ok("Web corporativa" in d and "Propuesta enviada" in d and "4.500,00 €" in d, "ficha de empresa muestra oportunidades con etapa e importe")

r = a.post(f"/empresas/{eid}/interacciones/nueva", data={"tipo": "llamada", "fecha": "2026-11-30", "descripcion": "", "contacto_id": cid})
ok("obligatoria" in txt(r) and "2026-11-30" in txt(r), "interacción: error y conserva fecha")
r = a.post(f"/empresas/{eid}/interacciones/nueva", data={"tipo": "llamada", "fecha": "2026-11-30", "descripcion": "Primera llamada", "contacto_id": cid}); ok(r.status_code == 302, "interacción creada")
ok("Primera llamada" in txt(a.get(f"/empresas/{eid}")), "historial en la ficha")
ok("Últimas interacciones" not in txt(a.get("/")), "inicio ya no muestra 'Últimas interacciones'")

b = cliente(); b.post("/registro", data={"nombre": "Beto", "email": "b@x.es", "password": "secreto1"}); b.post("/login", data={"email": "b@x.es", "password": "secreto1"})
ok(query("SELECT COUNT(*) AS n FROM pipeline WHERE usuario_id = 2", one=True)["n"] == 1, "registro crea un pipeline inicial")

# --- varios pipelines
p1 = query("SELECT id FROM pipeline WHERE usuario_id = 1", one=True)["id"]
ok(query("SELECT pipeline_id FROM oportunidad", one=True)["pipeline_id"] == p1, "oportunidad creada en el pipeline inicial por defecto")
r = a.post("/oportunidades/pipelines/nuevo", data={"nombre": "  "}); ok(r.status_code == 302 and query("SELECT COUNT(*) AS n FROM pipeline WHERE usuario_id=1", one=True)["n"] == 1, "pipeline sin nombre rechazado")
r = a.post("/oportunidades/pipelines/nuevo", data={"nombre": "Agencias de bodas"}); ok(r.status_code == 302, "crear pipeline")
p2 = int(r.headers["Location"].split("pipeline=")[1])
r = a.post("/oportunidades/nueva", data={"titulo": "Redes bodas", "empresa_id": eid, "importe": "800", "pipeline_id": p2}); ok(r.status_code == 302, "oportunidad en el segundo pipeline")
pg = txt(a.get(f"/oportunidades/?pipeline={p2}")); ok("Redes bodas" in pg and "Web corporativa" not in pg, "cada pipeline muestra solo sus oportunidades")
pg = txt(a.get(f"/oportunidades/?pipeline={p1}")); ok("Web corporativa" in pg and "Redes bodas" not in pg and "Agencias de bodas" in pg, "pestañas de pipelines y filtrado")
r = a.post(f"/oportunidades/pipelines/{p2}/renombrar", data={"nombre": "Bodas"}); ok("Bodas" in txt(a.get(f"/oportunidades/?pipeline={p2}")), "renombrar pipeline")
inicio = txt(a.get("/")); ok("Tus pipelines" in inicio and "Bodas" in inicio and "800,00 €" in inicio and "Embudo de ventas" in inicio and ("Buenos" in inicio or "Buenas" in inicio), "inicio rediseñado: saludo, embudo y tarjetas por pipeline")
ok(b.get(f"/oportunidades/?pipeline={p1}").status_code == 404, "pipeline ajeno = 404")
ok(b.post(f"/oportunidades/pipelines/{p1}/eliminar").status_code == 404, "borrar pipeline ajeno = 404")
r = a.post(f"/oportunidades/pipelines/{p2}/eliminar"); ok(r.status_code == 302, "eliminar pipeline")
ok(not query("SELECT 1 FROM oportunidad WHERE titulo = 'Redes bodas'"), "eliminar pipeline borra sus oportunidades")
r = a.post(f"/oportunidades/pipelines/{p1}/eliminar"); ok(query("SELECT COUNT(*) AS n FROM pipeline WHERE usuario_id=1", one=True)["n"] == 1, "no se puede borrar el último pipeline")

ok(b.get(f"/empresas/{eid}").status_code == 404, "otro usuario: empresa ajena = 404")
ok(b.post(f"/oportunidades/{oid}/notas", data={"texto": "x"}).status_code == 404, "otro usuario: nota en oportunidad ajena = 404")
ok(b.post(f"/oportunidades/notas/{nid}/eliminar").status_code == 404, "otro usuario: borrar nota ajena = 404")
ok(a.post(f"/oportunidades/notas/{nid}/eliminar").status_code == 204, "borrar nota propia")
a.post(f"/contactos/{cid}/eliminar")
ok(query("SELECT contacto_id FROM interaccion", one=True)["contacto_id"] is None, "borrar contacto conserva la interacción sin contacto")
a.post(f"/empresas/{eid}/eliminar")
ok(not query("SELECT 1 FROM oportunidad") and not query("SELECT 1 FROM interaccion"), "borrar empresa borra en cascada")
a.get("/logout"); ok(a.get("/empresas/").status_code == 302, "logout y ruta protegida")
print("\nRESULTADO:", "TODO OK" if not fallos else f"{len(fallos)} FALLOS: {fallos}")
