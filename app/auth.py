# Módulo 1 · Acceso: registro, login, logout (RSW 1.1 – 1.3)
import functools

from flask import (Blueprint, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from .db import execute, query

bp = Blueprint("auth", __name__)


def login_required(vista):
    """RN-1: las pantallas privadas exigen sesión iniciada."""
    @functools.wraps(vista)
    def envoltura(*args, **kwargs):
        if g.usuario is None:
            return redirect(url_for("auth.login"))
        return vista(*args, **kwargs)
    return envoltura


@bp.before_app_request
def cargar_usuario():
    uid = session.get("usuario_id")
    g.usuario = None
    if uid is not None:
        g.usuario = query("SELECT id, nombre, email FROM usuario WHERE id = %s",
                          (uid,), one=True)


@bp.route("/registro", methods=("GET", "POST"))
def registro():
    if request.method == "POST":
        nombre = request.form["nombre"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        error = None
        if not nombre or not email or not password:
            error = "Rellena todos los campos."
        elif len(password) < 6:
            error = "La contraseña debe tener al menos 6 caracteres."
        elif query("SELECT id FROM usuario WHERE email = %s", (email,), one=True):
            error = "Ya existe una cuenta con ese correo."
        if error is None:
            execute("INSERT INTO usuario (nombre, email, password_hash) "
                    "VALUES (%s, %s, %s)",
                    (nombre, email, generate_password_hash(password)))
            flash("Cuenta creada. Ya puedes iniciar sesión.")
            return redirect(url_for("auth.login"))
        flash(error)
    return render_template("auth/registro.html")


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        usuario = query("SELECT * FROM usuario WHERE email = %s", (email,), one=True)
        if usuario is None or not check_password_hash(usuario["password_hash"], password):
            flash("Correo o contraseña incorrectos.")
        else:
            session.clear()
            session["usuario_id"] = usuario["id"]
            return redirect(url_for("index"))
    return render_template("auth/login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
