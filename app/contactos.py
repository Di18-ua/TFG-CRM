# Módulo 2 · Contactos (RSW 2.4, 2.5 y 2.7)
from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

from .auth import login_required
from .db import execute, query
from .empresas import obtener_empresa

bp = Blueprint("contactos", __name__)

CAMPOS = ("nombre", "cargo", "email", "telefono")


def obtener_contacto(contacto_id):
    """Devuelve el contacto si es del usuario actual; si no, 404 (RN-1)."""
    contacto = query("SELECT * FROM contacto WHERE id = %s AND usuario_id = %s",
                     (contacto_id, g.usuario["id"]), one=True)
    if contacto is None:
        abort(404)
    return contacto


def leer_formulario():
    return {c: request.form.get(c, "").strip() or None for c in CAMPOS}


@bp.route("/empresas/<int:empresa_id>/contactos/nuevo", methods=("GET", "POST"))
@login_required
def nuevo(empresa_id):
    empresa = obtener_empresa(empresa_id)
    if request.method == "POST":
        datos = leer_formulario()
        if not datos["nombre"]:
            return render_template("contactos/form.html", empresa=empresa,
                                   contacto=None, v=datos, errores={
                                       "nombre": "El nombre del contacto es obligatorio."})
        else:
            execute("INSERT INTO contacto (usuario_id, empresa_id, nombre, "
                    "cargo, email, telefono) VALUES (%s, %s, %s, %s, %s, %s)",
                    (g.usuario["id"], empresa_id, datos["nombre"],
                     datos["cargo"], datos["email"], datos["telefono"]))
            flash("Contacto creado.")
            return redirect(url_for("empresas.detalle", empresa_id=empresa_id))
    return render_template("contactos/form.html", empresa=empresa, contacto=None,
                           v={}, errores={})


@bp.route("/contactos/<int:contacto_id>/editar", methods=("GET", "POST"))
@login_required
def editar(contacto_id):
    contacto = obtener_contacto(contacto_id)
    empresa = obtener_empresa(contacto["empresa_id"])
    if request.method == "POST":
        datos = leer_formulario()
        if not datos["nombre"]:
            return render_template("contactos/form.html", empresa=empresa,
                                   contacto=contacto, v=datos, errores={
                                       "nombre": "El nombre del contacto es obligatorio."})
        else:
            execute("UPDATE contacto SET nombre=%s, cargo=%s, email=%s, "
                    "telefono=%s WHERE id=%s",
                    (datos["nombre"], datos["cargo"], datos["email"],
                     datos["telefono"], contacto_id))
            flash("Contacto actualizado.")
            return redirect(url_for("empresas.detalle", empresa_id=empresa["id"]))
    return render_template("contactos/form.html", empresa=empresa, contacto=contacto,
                           v=contacto, errores={})


@bp.route("/contactos/<int:contacto_id>/eliminar", methods=("POST",))
@login_required
def eliminar(contacto_id):
    contacto = obtener_contacto(contacto_id)
    # Sus interacciones se conservan sin contacto (ON DELETE SET NULL).
    execute("DELETE FROM contacto WHERE id = %s", (contacto_id,))
    flash("Contacto eliminado.")
    return redirect(url_for("empresas.detalle", empresa_id=contacto["empresa_id"]))
