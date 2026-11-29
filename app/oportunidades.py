# Módulo 3 · Oportunidades y pipeline (RSW 3.1 – 3.5)
from decimal import Decimal, InvalidOperation

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

from .auth import login_required
from .db import execute, query
from .empresas import obtener_empresa

bp = Blueprint("oportunidades", __name__, url_prefix="/oportunidades")

ETAPAS = ("nueva", "contactada", "propuesta", "negociacion", "ganada", "perdida")
NOMBRES_ETAPA = {"nueva": "Nueva", "contactada": "Contactada",
                 "propuesta": "Propuesta", "negociacion": "Negociación",
                 "ganada": "Ganada", "perdida": "Perdida"}


def obtener_oportunidad(oportunidad_id):
    """Devuelve la oportunidad si es del usuario actual; si no, 404 (RN-1)."""
    op = query("SELECT * FROM oportunidad WHERE id = %s AND usuario_id = %s",
               (oportunidad_id, g.usuario["id"]), one=True)
    if op is None:
        abort(404)
    return op


def leer_formulario():
    """Devuelve (datos, error)."""
    titulo = request.form.get("titulo", "").strip()
    notas = request.form.get("notas", "").strip() or None
    try:
        importe = Decimal(request.form.get("importe", "0").replace(",", ".") or "0")
    except InvalidOperation:
        return None, "El importe debe ser un número."
    if not titulo:
        return None, "El título es obligatorio."
    if importe < 0:
        return None, "El importe no puede ser negativo."
    return {"titulo": titulo, "importe": importe, "notas": notas}, None


def empresas_del_usuario():
    return query("SELECT id, nombre FROM empresa WHERE usuario_id = %s "
                 "ORDER BY nombre", (g.usuario["id"],))


@bp.route("/")
@login_required
def pipeline():
    filas = query(
        "SELECT o.*, e.nombre AS empresa FROM oportunidad o "
        "JOIN empresa e ON e.id = o.empresa_id WHERE o.usuario_id = %s "
        "ORDER BY o.creado_en DESC", (g.usuario["id"],))
    columnas = {e: {"oportunidades": [], "total": Decimal(0)} for e in ETAPAS}
    for f in filas:
        columnas[f["etapa"]]["oportunidades"].append(f)
        columnas[f["etapa"]]["total"] += f["importe"]
    return render_template("oportunidades/pipeline.html", columnas=columnas,
                           nombres=NOMBRES_ETAPA, etapas=ETAPAS)


@bp.route("/nueva", methods=("GET", "POST"))
@login_required
def nueva():
    empresas = empresas_del_usuario()
    if request.method == "POST":
        datos, error = leer_formulario()
        empresa_id = request.form.get("empresa_id", type=int)
        if error is None and not empresa_id:
            error = "Elige una empresa."
        if error is None:
            obtener_empresa(empresa_id)  # comprueba que es del usuario
            execute("INSERT INTO oportunidad (usuario_id, empresa_id, titulo, "
                    "importe, notas) VALUES (%s, %s, %s, %s, %s)",
                    (g.usuario["id"], empresa_id, datos["titulo"],
                     datos["importe"], datos["notas"]))
            flash("Oportunidad creada.")
            return redirect(url_for("oportunidades.pipeline"))
        flash(error)
    return render_template("oportunidades/form.html", op=None, empresas=empresas,
                           empresa_sel=request.args.get("empresa_id", type=int),
                           etapas=ETAPAS, nombres=NOMBRES_ETAPA)


@bp.route("/<int:oportunidad_id>/editar", methods=("GET", "POST"))
@login_required
def editar(oportunidad_id):
    op = obtener_oportunidad(oportunidad_id)
    if request.method == "POST":
        datos, error = leer_formulario()
        etapa = request.form.get("etapa")
        if error is None and etapa not in ETAPAS:
            error = "Etapa no válida."
        if error is None:
            execute("UPDATE oportunidad SET titulo=%s, importe=%s, notas=%s, "
                    "etapa=%s WHERE id=%s",
                    (datos["titulo"], datos["importe"], datos["notas"], etapa,
                     oportunidad_id))
            flash("Oportunidad actualizada.")
            return redirect(url_for("oportunidades.pipeline"))
        flash(error)
    return render_template("oportunidades/form.html", op=op,
                           empresas=empresas_del_usuario(), empresa_sel=op["empresa_id"],
                           etapas=ETAPAS, nombres=NOMBRES_ETAPA)


@bp.route("/<int:oportunidad_id>/etapa", methods=("POST",))
@login_required
def cambiar_etapa(oportunidad_id):
    obtener_oportunidad(oportunidad_id)
    etapa = request.form.get("etapa")
    if etapa not in ETAPAS:
        abort(400)
    execute("UPDATE oportunidad SET etapa = %s WHERE id = %s",
            (etapa, oportunidad_id))
    return redirect(url_for("oportunidades.pipeline"))


@bp.route("/<int:oportunidad_id>/eliminar", methods=("POST",))
@login_required
def eliminar(oportunidad_id):
    obtener_oportunidad(oportunidad_id)
    execute("DELETE FROM oportunidad WHERE id = %s", (oportunidad_id,))
    flash("Oportunidad eliminada.")
    return redirect(url_for("oportunidades.pipeline"))
