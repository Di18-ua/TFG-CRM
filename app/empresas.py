# Módulo 2 · Empresas (RSW 2.1 – 2.3 y 2.6)
from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

from .auth import login_required
from .db import execute, query

bp = Blueprint("empresas", __name__, url_prefix="/empresas")

CAMPOS = ("nombre", "sector", "telefono", "email", "notas")


def obtener_empresa(empresa_id):
    """Devuelve la empresa si es del usuario actual; si no, 404 (RN-1)."""
    empresa = query("SELECT * FROM empresa WHERE id = %s AND usuario_id = %s",
                    (empresa_id, g.usuario["id"]), one=True)
    if empresa is None:
        abort(404)
    return empresa


def leer_formulario():
    return {c: request.form.get(c, "").strip() or None for c in CAMPOS}


@bp.route("/")
@login_required
def lista():
    q = request.args.get("q", "").strip()
    if q:
        like = f"%{q}%"
        empresas = query(
            "SELECT * FROM empresa WHERE usuario_id = %s AND "
            "(nombre LIKE %s OR sector LIKE %s) ORDER BY nombre",
            (g.usuario["id"], like, like))
    else:
        empresas = query("SELECT * FROM empresa WHERE usuario_id = %s "
                         "ORDER BY nombre", (g.usuario["id"],))
    return render_template("empresas/lista.html", empresas=empresas, q=q)


@bp.route("/nueva", methods=("GET", "POST"))
@login_required
def nueva():
    if request.method == "POST":
        datos = leer_formulario()
        if not datos["nombre"]:
            return render_template("empresas/nueva.html", v=datos, errores={
                "nombre": "El nombre de la empresa es obligatorio."})
        else:
            empresa_id = execute(
                "INSERT INTO empresa (usuario_id, nombre, sector, telefono, "
                "email, notas) VALUES (%s, %s, %s, %s, %s, %s)",
                (g.usuario["id"], datos["nombre"], datos["sector"],
                 datos["telefono"], datos["email"], datos["notas"]))
            flash("Empresa creada.")
            return redirect(url_for("empresas.detalle", empresa_id=empresa_id))
    return render_template("empresas/nueva.html", v={}, errores={})


@bp.route("/<int:empresa_id>")
@login_required
def detalle(empresa_id):
    empresa = obtener_empresa(empresa_id)
    contactos = query("SELECT * FROM contacto WHERE empresa_id = %s "
                      "ORDER BY nombre", (empresa_id,))
    from .oportunidades import NOMBRES_ETAPA  # import local: evita ciclo
    oportunidades = query("SELECT * FROM oportunidad WHERE empresa_id = %s "
                          "ORDER BY creado_en DESC", (empresa_id,))
    interacciones = query(
        "SELECT i.*, c.nombre AS contacto FROM interaccion i "
        "LEFT JOIN contacto c ON c.id = i.contacto_id "
        "WHERE i.empresa_id = %s ORDER BY i.fecha DESC, i.id DESC", (empresa_id,))
    return render_template("empresas/detalle.html", empresa=empresa,
                           contactos=contactos, interacciones=interacciones,
                           oportunidades=oportunidades, nombres_etapa=NOMBRES_ETAPA)


@bp.route("/<int:empresa_id>/editar", methods=("GET", "POST"))
@login_required
def editar(empresa_id):
    empresa = obtener_empresa(empresa_id)
    if request.method == "POST":
        datos = leer_formulario()
        if not datos["nombre"]:
            return render_template("empresas/editar.html", empresa=empresa, v=datos,
                                   errores={"nombre": "El nombre de la empresa es obligatorio."})
        else:
            execute("UPDATE empresa SET nombre=%s, sector=%s, telefono=%s, "
                    "email=%s, notas=%s WHERE id=%s",
                    (datos["nombre"], datos["sector"], datos["telefono"],
                     datos["email"], datos["notas"], empresa_id))
            flash("Empresa actualizada.")
            return redirect(url_for("empresas.detalle", empresa_id=empresa_id))
    return render_template("empresas/editar.html", empresa=empresa, v=empresa, errores={})


@bp.route("/<int:empresa_id>/eliminar", methods=("POST",))
@login_required
def eliminar(empresa_id):
    obtener_empresa(empresa_id)
    # RN-6: se borra la empresa y, en cascada, sus contactos, oportunidades
    # e interacciones (definido con ON DELETE CASCADE en schema.sql).
    execute("DELETE FROM empresa WHERE id = %s", (empresa_id,))
    flash("Empresa eliminada junto con sus datos.")
    return redirect(url_for("empresas.lista"))
