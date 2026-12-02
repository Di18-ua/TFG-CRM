"""Panel de inicio: resumen de la actividad comercial del usuario."""
from datetime import date, datetime

from flask import Blueprint, g, render_template

from .auth import login_required
from .db import query
from .oportunidades import ETAPAS, ETAPAS_ABIERTAS, NOMBRES_ETAPA

bp = Blueprint("inicio", __name__)

DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")


def saludo_y_fecha():
    ahora = datetime.now()
    saludo = ("Buenos días" if ahora.hour < 13
              else "Buenas tardes" if ahora.hour < 21 else "Buenas noches")
    fecha = f"{DIAS[ahora.weekday()]}, {ahora.day} de {MESES[ahora.month - 1]}"
    return saludo, fecha


@bp.route("/")
@login_required
def index():
    uid = g.usuario["id"]
    marcas = ",".join(["%s"] * len(ETAPAS_ABIERTAS))
    abiertas = query(f"SELECT COUNT(*) AS n, COALESCE(SUM(importe), 0) AS total "
                     f"FROM oportunidad WHERE usuario_id = %s AND etapa IN ({marcas})",
                     (uid, *ETAPAS_ABIERTAS), one=True)
    ganadas = query("SELECT COUNT(*) AS n, COALESCE(SUM(importe), 0) AS total "
                    "FROM oportunidad WHERE usuario_id = %s AND etapa = 'ganado'",
                    (uid,), one=True)
    n_empresas = query("SELECT COUNT(*) AS n FROM empresa WHERE usuario_id = %s",
                       (uid,), one=True)["n"]
    n_contactos = query("SELECT COUNT(*) AS n FROM contacto WHERE usuario_id = %s",
                        (uid,), one=True)["n"]
    por_etapa = {e: 0 for e in ETAPAS}
    for f in query("SELECT etapa, COUNT(*) AS n FROM oportunidad "
                   "WHERE usuario_id = %s GROUP BY etapa", (uid,)):
        por_etapa[f["etapa"]] = f["n"]
    pendientes = query(
        "SELECT o.id, o.titulo, o.pipeline_id, e.id AS empresa_id, e.nombre AS empresa "
        "FROM oportunidad o JOIN empresa e ON e.id = o.empresa_id "
        "WHERE o.usuario_id = %s AND o.etapa = 'pendiente' "
        "ORDER BY o.creado_en LIMIT 5", (uid,))
    acciones = query(
        f"SELECT o.id, o.titulo, o.proxima_fecha, o.proxima_texto, e.id AS empresa_id, "
        f"e.nombre AS empresa FROM oportunidad o JOIN empresa e ON e.id = o.empresa_id "
        f"WHERE o.usuario_id = %s AND o.proxima_fecha IS NOT NULL "
        f"AND o.etapa IN ({marcas}) ORDER BY o.proxima_fecha LIMIT 6",
        (uid, *ETAPAS_ABIERTAS))
    abiertas_sql = ",".join(f"'{e}'" for e in ETAPAS_ABIERTAS)  # constantes del código
    resumen = query(
        f"SELECT p.id, p.nombre, "
        f"COALESCE(SUM(CASE WHEN o.etapa IN ({abiertas_sql}) THEN 1 ELSE 0 END), 0) AS abiertas, "
        f"COALESCE(SUM(CASE WHEN o.etapa IN ({abiertas_sql}) THEN o.importe ELSE 0 END), 0) AS en_juego, "
        f"COALESCE(SUM(CASE WHEN o.etapa = 'ganado' THEN 1 ELSE 0 END), 0) AS ganadas, "
        f"COALESCE(SUM(CASE WHEN o.etapa = 'ganado' THEN o.importe ELSE 0 END), 0) AS importe_ganado, "
        f"COALESCE(SUM(CASE WHEN o.etapa = 'perdido' THEN 1 ELSE 0 END), 0) AS perdidas "
        f"FROM pipeline p LEFT JOIN oportunidad o ON o.pipeline_id = p.id "
        f"WHERE p.usuario_id = %s GROUP BY p.id, p.nombre ORDER BY p.id", (uid,))
    saludo, fecha_larga = saludo_y_fecha()
    hoy = date.today()
    todas = query(
        f"SELECT proxima_fecha FROM oportunidad WHERE usuario_id = %s "
        f"AND proxima_fecha IS NOT NULL AND etapa IN ({marcas})", (uid, *ETAPAS_ABIERTAS))
    n_vencidas = sum(1 for f in todas if f["proxima_fecha"] < hoy)
    n_hoy = sum(1 for f in todas if f["proxima_fecha"] == hoy)
    perdidas = por_etapa["perdido"]
    cerradas = ganadas["n"] + perdidas
    tasa_exito = round(ganadas["n"] / cerradas * 100) if cerradas else None
    total_etapas = sum(por_etapa.values())
    return render_template("inicio.html", saludo=saludo, fecha_larga=fecha_larga,
                           n_vencidas=n_vencidas, n_hoy=n_hoy, tasa_exito=tasa_exito,
                           total_etapas=total_etapas, abiertas=abiertas, ganadas=ganadas,
                           n_empresas=n_empresas, n_contactos=n_contactos,
                           por_etapa=por_etapa, etapas=ETAPAS, nombres=NOMBRES_ETAPA,
                           pendientes=pendientes, acciones=acciones, hoy=date.today(),
                           resumen=resumen)
