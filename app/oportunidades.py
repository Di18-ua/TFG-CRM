# Módulo 3 · Oportunidades y pipeline (RSW 3.1 – 3.5)
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import (Blueprint, abort, flash, g, jsonify, redirect,
                   render_template, request, url_for)

from .auth import login_required
from .db import execute, query
from .empresas import obtener_empresa

bp = Blueprint("oportunidades", __name__, url_prefix="/oportunidades")

ETAPAS = ("pendiente", "contactado", "interesado", "propuesta", "ganado", "perdido")
ETAPAS_ABIERTAS = ETAPAS[:4]
NOMBRES_ETAPA = {"pendiente": "Pendiente de contactar", "contactado": "Contactado",
                 "interesado": "Interesado", "propuesta": "Propuesta enviada",
                 "ganado": "Ganado", "perdido": "Perdido"}
AYUDA_ETAPA = {
    "pendiente": "Aún no se ha podido contactar: hay que llamar o escribir.",
    "contactado": "Primer contacto hecho, sin decisión (\"mándame un correo\", \"llámame en unas semanas\").",
    "interesado": "Hay interés claro: reunión, demo o llamada de seguimiento acordada.",
    "propuesta": "Se ha enviado presupuesto o propuesta y se espera respuesta.",
    "ganado": "El cliente compra o firma.",
    "perdido": "Rechazo claro.",
}


def obtener_oportunidad(oportunidad_id):
    """Devuelve la oportunidad si es del usuario actual; si no, 404 (RN-1)."""
    op = query("SELECT * FROM oportunidad WHERE id = %s AND usuario_id = %s",
               (oportunidad_id, g.usuario["id"]), one=True)
    if op is None:
        abort(404)
    return op


def leer_formulario():
    """Devuelve (datos, errores); errores es un diccionario campo -> mensaje."""
    errores = {}
    titulo = request.form.get("titulo", "").strip()
    if not titulo:
        errores["titulo"] = "El título es obligatorio."
    importe = Decimal(0)
    try:
        importe = Decimal(request.form.get("importe", "0").replace(",", ".") or "0")
        if importe < 0:
            errores["importe"] = "El importe no puede ser negativo."
    except InvalidOperation:
        errores["importe"] = "El importe debe ser un número."
    proxima_texto = request.form.get("proxima_texto", "").strip() or None
    proxima_fecha = request.form.get("proxima_fecha", "").strip() or None
    if proxima_fecha:
        try:
            date.fromisoformat(proxima_fecha)
        except ValueError:
            errores["proxima_fecha"] = "La fecha no es válida."
    return {"titulo": titulo, "importe": importe, "proxima_fecha": proxima_fecha,
            "proxima_texto": proxima_texto}, errores


def pipelines_del_usuario():
    """Pipelines del usuario; si no tiene ninguno, se crea el inicial."""
    uid = g.usuario["id"]
    lista = query("SELECT * FROM pipeline WHERE usuario_id = %s ORDER BY id", (uid,))
    if not lista:
        execute("INSERT INTO pipeline (usuario_id, nombre) VALUES (%s, %s)",
                (uid, "Mi pipeline"))
        lista = query("SELECT * FROM pipeline WHERE usuario_id = %s ORDER BY id", (uid,))
    return lista


def obtener_pipeline(pipeline_id):
    """Devuelve el pipeline si es del usuario actual; si no, 404 (RN-1)."""
    p = query("SELECT * FROM pipeline WHERE id = %s AND usuario_id = %s",
              (pipeline_id, g.usuario["id"]), one=True)
    if p is None:
        abort(404)
    return p


def ir_al_pipeline(pipeline_id):
    return redirect(url_for("oportunidades.pipeline", pipeline=pipeline_id))


def empresas_del_usuario():
    return query("SELECT id, nombre FROM empresa WHERE usuario_id = %s "
                 "ORDER BY nombre", (g.usuario["id"],))


@bp.route("/")
@login_required
def pipeline():
    uid = g.usuario["id"]
    pipelines = pipelines_del_usuario()
    pid = request.args.get("pipeline", type=int) or pipelines[0]["id"]
    actual = obtener_pipeline(pid)
    filas = query(
        "SELECT o.*, e.nombre AS empresa FROM oportunidad o "
        "JOIN empresa e ON e.id = o.empresa_id "
        "WHERE o.usuario_id = %s AND o.pipeline_id = %s "
        "ORDER BY o.creado_en DESC", (uid, pid))
    notas = {}
    for n in query("SELECT * FROM nota_oportunidad WHERE usuario_id = %s "
                   "ORDER BY creado_en DESC, id DESC", (uid,)):
        notas.setdefault(n["oportunidad_id"], []).append(n)
    columnas = {e: {"oportunidades": [], "total": Decimal(0)} for e in ETAPAS}
    for f in filas:
        f["notas"] = notas.get(f["id"], [])
        columnas[f["etapa"]]["oportunidades"].append(f)
        columnas[f["etapa"]]["total"] += f["importe"]
    return render_template("oportunidades/pipeline.html", columnas=columnas,
                           nombres=NOMBRES_ETAPA, ayuda=AYUDA_ETAPA, etapas=ETAPAS,
                           hoy=date.today(), pipelines=pipelines, actual=actual)


@bp.route("/pipelines/nuevo", methods=("POST",))
@login_required
def nuevo_pipeline():
    nombre = request.form.get("nombre", "").strip()[:80]
    if not nombre:
        flash("El nombre del pipeline es obligatorio.")
        return redirect(url_for("oportunidades.pipeline"))
    pid = execute("INSERT INTO pipeline (usuario_id, nombre) VALUES (%s, %s)",
                  (g.usuario["id"], nombre))
    flash("Pipeline creado.")
    return ir_al_pipeline(pid)


@bp.route("/pipelines/<int:pipeline_id>/renombrar", methods=("POST",))
@login_required
def renombrar_pipeline(pipeline_id):
    obtener_pipeline(pipeline_id)
    nombre = request.form.get("nombre", "").strip()[:80]
    if not nombre:
        flash("El nombre del pipeline es obligatorio.")
    else:
        execute("UPDATE pipeline SET nombre = %s WHERE id = %s", (nombre, pipeline_id))
        flash("Pipeline renombrado.")
    return ir_al_pipeline(pipeline_id)


@bp.route("/pipelines/<int:pipeline_id>/eliminar", methods=("POST",))
@login_required
def eliminar_pipeline(pipeline_id):
    obtener_pipeline(pipeline_id)
    if len(pipelines_del_usuario()) <= 1:
        flash("Debes conservar al menos un pipeline.")
        return ir_al_pipeline(pipeline_id)
    # Sus oportunidades (y sus notas) se eliminan en cascada (ON DELETE CASCADE).
    execute("DELETE FROM pipeline WHERE id = %s", (pipeline_id,))
    flash("Pipeline eliminado junto con sus oportunidades.")
    return redirect(url_for("oportunidades.pipeline"))


@bp.route("/nueva", methods=("GET", "POST"))
@login_required
def nueva():
    empresas = empresas_del_usuario()
    pipelines = pipelines_del_usuario()
    errores = {}
    v = {}
    if request.method == "POST":
        datos, errores = leer_formulario()
        empresa_id = request.form.get("empresa_id", type=int)
        pipeline_id = request.form.get("pipeline_id", type=int) or pipelines[0]["id"]
        if not empresa_id:
            errores["empresa_id"] = "Elige una empresa."
        if not errores:
            obtener_empresa(empresa_id)      # comprueban que son del usuario
            obtener_pipeline(pipeline_id)
            execute("INSERT INTO oportunidad (usuario_id, empresa_id, pipeline_id, "
                    "titulo, importe, proxima_fecha, proxima_texto) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (g.usuario["id"], empresa_id, pipeline_id, datos["titulo"],
                     datos["importe"], datos["proxima_fecha"], datos["proxima_texto"]))
            flash("Oportunidad creada.")
            return ir_al_pipeline(pipeline_id)
        v = request.form.to_dict()
    empresa_sel = int(v["empresa_id"]) if v.get("empresa_id", "").isdigit() \
        else request.args.get("empresa_id", type=int)
    pipeline_sel = int(v["pipeline_id"]) if v.get("pipeline_id", "").isdigit() \
        else request.args.get("pipeline", type=int) or pipelines[0]["id"]
    return render_template("oportunidades/form.html", op=None, v=v, errores=errores,
                           empresas=empresas, empresa_sel=empresa_sel,
                           pipelines=pipelines, pipeline_sel=pipeline_sel,
                           etapas=ETAPAS, nombres=NOMBRES_ETAPA)


@bp.route("/<int:oportunidad_id>/editar", methods=("GET", "POST"))
@login_required
def editar(oportunidad_id):
    op = obtener_oportunidad(oportunidad_id)
    pipelines = pipelines_del_usuario()
    errores = {}
    v = {"titulo": op["titulo"], "importe": op["importe"], "etapa": op["etapa"],
         "proxima_texto": op["proxima_texto"] or "",
         "proxima_fecha": op["proxima_fecha"].isoformat() if op["proxima_fecha"] else ""}
    if request.method == "POST":
        datos, errores = leer_formulario()
        etapa = request.form.get("etapa")
        pipeline_id = request.form.get("pipeline_id", type=int) or op["pipeline_id"]
        if etapa not in ETAPAS:
            errores["etapa"] = "Etapa no válida."
        if not errores:
            obtener_pipeline(pipeline_id)
            execute("UPDATE oportunidad SET titulo=%s, importe=%s, etapa=%s, "
                    "proxima_fecha=%s, proxima_texto=%s, pipeline_id=%s WHERE id=%s",
                    (datos["titulo"], datos["importe"], etapa,
                     datos["proxima_fecha"], datos["proxima_texto"], pipeline_id,
                     oportunidad_id))
            flash("Oportunidad actualizada.")
            return ir_al_pipeline(pipeline_id)
        v = request.form.to_dict()
    pipeline_sel = int(v["pipeline_id"]) if str(v.get("pipeline_id", "")).isdigit() \
        else op["pipeline_id"]
    return render_template("oportunidades/form.html", op=op, v=v, errores=errores,
                           empresas=empresas_del_usuario(), empresa_sel=op["empresa_id"],
                           pipelines=pipelines, pipeline_sel=pipeline_sel,
                           etapas=ETAPAS, nombres=NOMBRES_ETAPA)


@bp.route("/<int:oportunidad_id>/etapa", methods=("POST",))
@login_required
def cambiar_etapa(oportunidad_id):
    op = obtener_oportunidad(oportunidad_id)
    etapa = request.form.get("etapa")
    if etapa not in ETAPAS:
        abort(400)
    execute("UPDATE oportunidad SET etapa = %s WHERE id = %s",
            (etapa, oportunidad_id))
    if request.headers.get("X-Requested-With") == "fetch":
        return "", 204  # arrastrar y soltar: no hace falta recargar
    return ir_al_pipeline(op["pipeline_id"])


@bp.route("/<int:oportunidad_id>/notas", methods=("POST",))
@login_required
def nueva_nota(oportunidad_id):
    """Añade una nota a la oportunidad (desde la tarjeta del pipeline)."""
    obtener_oportunidad(oportunidad_id)
    texto = request.form.get("texto", "").strip()
    if not texto:
        abort(400)
    nota_id = execute("INSERT INTO nota_oportunidad (usuario_id, oportunidad_id, "
                      "texto) VALUES (%s, %s, %s)",
                      (g.usuario["id"], oportunidad_id, texto))
    nota = query("SELECT * FROM nota_oportunidad WHERE id = %s", (nota_id,), one=True)
    return jsonify(id=nota["id"], texto=nota["texto"],
                   fecha=nota["creado_en"].strftime("%d/%m/%Y %H:%M"))


@bp.route("/notas/<int:nota_id>/eliminar", methods=("POST",))
@login_required
def eliminar_nota(nota_id):
    nota = query("SELECT id FROM nota_oportunidad WHERE id = %s AND usuario_id = %s",
                 (nota_id, g.usuario["id"]), one=True)
    if nota is None:
        abort(404)
    execute("DELETE FROM nota_oportunidad WHERE id = %s", (nota_id,))
    return "", 204


@bp.route("/<int:oportunidad_id>/eliminar", methods=("POST",))
@login_required
def eliminar(oportunidad_id):
    op = obtener_oportunidad(oportunidad_id)
    execute("DELETE FROM oportunidad WHERE id = %s", (oportunidad_id,))
    flash("Oportunidad eliminada.")
    return ir_al_pipeline(op["pipeline_id"])
