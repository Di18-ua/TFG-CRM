# Módulo 4 · Interacciones (RSW 4.1 – 4.3)
from datetime import date

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

from .auth import login_required
from .db import execute, query
from .empresas import obtener_empresa

bp = Blueprint("interacciones", __name__)

TIPOS = {"llamada": "Llamada", "correo": "Correo", "reunion": "Reunión", "nota": "Nota"}


@bp.route("/empresas/<int:empresa_id>/interacciones/nueva", methods=("GET", "POST"))
@login_required
def nueva(empresa_id):
    empresa = obtener_empresa(empresa_id)
    contactos = query("SELECT id, nombre FROM contacto WHERE empresa_id = %s "
                      "ORDER BY nombre", (empresa_id,))
    if request.method == "POST":
        tipo = request.form.get("tipo")
        fecha = request.form.get("fecha", "")
        descripcion = request.form.get("descripcion", "").strip()
        contacto_id = request.form.get("contacto_id", type=int)
        error = None
        if tipo not in TIPOS:
            error = "Elige un tipo de interacción."
        elif not descripcion:
            error = "La descripción es obligatoria."
        else:
            try:
                date.fromisoformat(fecha)
            except ValueError:
                error = "La fecha no es válida."
        if error is None and contacto_id and \
                contacto_id not in [c["id"] for c in contactos]:
            error = "El contacto no pertenece a esta empresa."
        if error is None:
            execute("INSERT INTO interaccion (usuario_id, empresa_id, contacto_id, "
                    "tipo, fecha, descripcion) VALUES (%s, %s, %s, %s, %s, %s)",
                    (g.usuario["id"], empresa_id, contacto_id or None, tipo,
                     fecha, descripcion))
            flash("Interacción registrada.")
            return redirect(url_for("empresas.detalle", empresa_id=empresa_id))
        flash(error)
    return render_template("interacciones/form.html", empresa=empresa,
                           contactos=contactos, tipos=TIPOS,
                           hoy=date.today().isoformat())


@bp.route("/interacciones/<int:interaccion_id>/eliminar", methods=("POST",))
@login_required
def eliminar(interaccion_id):
    inter = query("SELECT * FROM interaccion WHERE id = %s AND usuario_id = %s",
                  (interaccion_id, g.usuario["id"]), one=True)
    if inter is None:
        abort(404)
    execute("DELETE FROM interaccion WHERE id = %s", (interaccion_id,))
    flash("Interacción eliminada.")
    return redirect(url_for("empresas.detalle", empresa_id=inter["empresa_id"]))
