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
    errores = {}
    v = {}
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not nombre:
            errores["nombre"] = "El nombre es obligatorio."
        if not email:
            errores["email"] = "El correo es obligatorio."
        elif query("SELECT id FROM usuario WHERE email = %s", (email,), one=True):
            errores["email"] = "Ya existe una cuenta con ese correo."
        if len(password) < 6:
            errores["password"] = "La contraseña debe tener al menos 6 caracteres."
        if not errores:
            uid = execute("INSERT INTO usuario (nombre, email, password_hash) "
                          "VALUES (%s, %s, %s)",
                          (nombre, email, generate_password_hash(password)))
            execute("INSERT INTO pipeline (usuario_id, nombre) VALUES (%s, %s)",
                    (uid, "Mi pipeline"))
            flash("Cuenta creada. Ya puedes iniciar sesión.")
            return redirect(url_for("auth.login"))
        v = {"nombre": nombre, "email": email}  # la contraseña no se devuelve
    return render_template("auth/registro.html", v=v, errores=errores)


@bp.route("/login", methods=("GET", "POST"))
def login():
    errores = {}
    v = {}
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        usuario = query("SELECT * FROM usuario WHERE email = %s", (email,), one=True)
        if usuario is None or not check_password_hash(usuario["password_hash"], password):
            errores["password"] = "Correo o contraseña incorrectos."
            v = {"email": email}
        else:
            session.clear()
            session["usuario_id"] = usuario["id"]
            return redirect(url_for("inicio.index"))
    return render_template("auth/login.html", v=v, errores=errores)


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
