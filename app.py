from flask import Flask, render_template, request, redirect, url_for, session, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = "clinica_marcela_secret_2026"

# ── CONEXIÓN MONGODB ──────────────────────────────────────────────────────────
# Reemplaza con tu URI de MongoDB Atlas
import os
MONGO_URI = os.environ.get("MONGODB_URI", "mongodb+srv://marcoandreolctp:1234@clinicamarcelaobando.qsezwrt.mongodb.net/")
client = MongoClient(MONGO_URI)
db = client["clinica_marcela"]

usuarios_col = db["usuarios"]
servicios_col = db["servicios"]
mensajes_col  = db["mensajes"]

# ── DECORADORES ───────────────────────────────────────────────────────────────
def login_requerido(f):
    @wraps(f)
    def decorador(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Debes iniciar sesión para acceder.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorador

def admin_requerido(f):
    @wraps(f)
    def decorador(*args, **kwargs):
        if session.get("rol") != "admin":
            flash("No tienes permisos para acceder.", "danger")
            return redirect(url_for("inicio"))
        return f(*args, **kwargs)
    return decorador

# ── RUTAS PÚBLICAS ────────────────────────────────────────────────────────────
@app.route("/")
def inicio():
    servicios = list(servicios_col.find())
    return render_template("index.html", servicios=servicios)

@app.route("/login", methods=["GET", "POST"])
def login():
    if "usuario_id" in session:
        return redirect(url_for("inicio"))
    if request.method == "POST":
        correo   = request.form.get("correo", "").strip().lower()
        password = request.form.get("password", "")
        usuario  = usuarios_col.find_one({"correo": correo})
        if usuario and check_password_hash(usuario["password"], password):
            session["usuario_id"] = str(usuario["_id"])
            session["nombre"]     = usuario["nombre"]
            session["rol"]        = usuario["rol"]
            flash(f"¡Bienvenido/a, {usuario['nombre']}!", "success")
            return redirect(url_for("admin_dashboard") if usuario["rol"] == "admin" else url_for("inicio"))
        flash("Correo o contraseña incorrectos.", "danger")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if "usuario_id" in session:
        return redirect(url_for("inicio"))
    if request.method == "POST":
        nombre    = request.form.get("nombre", "").strip()
        correo    = request.form.get("correo", "").strip().lower()
        password  = request.form.get("password", "")
        confirmar = request.form.get("confirmar", "")
        telefono  = request.form.get("telefono", "").strip()
        if not nombre or not correo or not password:
            flash("Todos los campos obligatorios deben completarse.", "danger")
            return render_template("register.html")
        if password != confirmar:
            flash("Las contraseñas no coinciden.", "danger")
            return render_template("register.html")
        if len(password) < 6:
            flash("La contraseña debe tener al menos 6 caracteres.", "danger")
            return render_template("register.html")
        if usuarios_col.find_one({"correo": correo}):
            flash("Ya existe una cuenta con ese correo.", "danger")
            return render_template("register.html")
        usuarios_col.insert_one({
            "nombre":    nombre,
            "correo":    correo,
            "password":  generate_password_hash(password),
            "telefono":  telefono,
            "rol":       "paciente",
            "creado_en": datetime.utcnow()
        })
        flash("¡Cuenta creada exitosamente! Ya puedes iniciar sesión.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Has cerrado sesión correctamente.", "info")
    return redirect(url_for("inicio"))

@app.route("/contacto", methods=["POST"])
def contacto():
    nombre   = request.form.get("nombre", "").strip()
    correo   = request.form.get("correo", "").strip()
    telefono = request.form.get("telefono", "").strip()
    servicio = request.form.get("servicio", "")
    mensaje  = request.form.get("mensaje", "").strip()
    if nombre and correo and mensaje:
        mensajes_col.insert_one({
            "nombre":   nombre, "correo": correo,
            "telefono": telefono, "servicio": servicio,
            "mensaje":  mensaje, "leido": False,
            "fecha":    datetime.utcnow()
        })
        flash("¡Mensaje enviado! Nos pondremos en contacto pronto.", "success")
    else:
        flash("Por favor completa todos los campos obligatorios.", "danger")
    return redirect(url_for("inicio") + "#contacto")

# ── PACIENTE ──────────────────────────────────────────────────────────────────
@app.route("/mi-cuenta")
@login_requerido
def mi_cuenta():
    usuario = usuarios_col.find_one({"_id": ObjectId(session["usuario_id"])})
    return render_template("mi_cuenta.html", usuario=usuario)

# ── ADMIN ─────────────────────────────────────────────────────────────────────
@app.route("/admin")
@login_requerido
@admin_requerido
def admin_dashboard():
    return render_template("admin/dashboard.html",
        total_usuarios  = usuarios_col.count_documents({"rol": "paciente"}),
        total_mensajes  = mensajes_col.count_documents({}),
        mensajes_nuevos = mensajes_col.count_documents({"leido": False}),
        total_servicios = servicios_col.count_documents({}),
        mensajes_recientes = list(mensajes_col.find().sort("fecha", -1).limit(5))
    )

@app.route("/admin/servicios")
@login_requerido
@admin_requerido
def admin_servicios():
    return render_template("admin/servicios.html", servicios=list(servicios_col.find()))

@app.route("/admin/servicios/nuevo", methods=["GET", "POST"])
@login_requerido
@admin_requerido
def admin_nuevo_servicio():
    if request.method == "POST":
        servicios_col.insert_one({
            "nombre":      request.form.get("nombre"),
            "descripcion": request.form.get("descripcion"),
            "icono":       request.form.get("icono", "🦷"),
            "categoria":   request.form.get("categoria"),
            "creado_en":   datetime.utcnow()
        })
        flash("Servicio creado correctamente.", "success")
        return redirect(url_for("admin_servicios"))
    return render_template("admin/form_servicio.html", servicio=None)

@app.route("/admin/servicios/editar/<id>", methods=["GET", "POST"])
@login_requerido
@admin_requerido
def admin_editar_servicio(id):
    servicio = servicios_col.find_one({"_id": ObjectId(id)})
    if request.method == "POST":
        servicios_col.update_one({"_id": ObjectId(id)}, {"$set": {
            "nombre":      request.form.get("nombre"),
            "descripcion": request.form.get("descripcion"),
            "icono":       request.form.get("icono"),
            "categoria":   request.form.get("categoria"),
        }})
        flash("Servicio actualizado.", "success")
        return redirect(url_for("admin_servicios"))
    return render_template("admin/form_servicio.html", servicio=servicio)

@app.route("/admin/servicios/eliminar/<id>")
@login_requerido
@admin_requerido
def admin_eliminar_servicio(id):
    servicios_col.delete_one({"_id": ObjectId(id)})
    flash("Servicio eliminado.", "info")
    return redirect(url_for("admin_servicios"))

@app.route("/admin/mensajes")
@login_requerido
@admin_requerido
def admin_mensajes():
    mensajes = list(mensajes_col.find().sort("fecha", -1))
    mensajes_col.update_many({"leido": False}, {"$set": {"leido": True}})
    return render_template("admin/mensajes.html", mensajes=mensajes)

@app.route("/admin/usuarios")
@login_requerido
@admin_requerido
def admin_usuarios():
    usuarios = list(usuarios_col.find({"rol": "paciente"}).sort("creado_en", -1))
    return render_template("admin/usuarios.html", usuarios=usuarios)

# ── INICIO ────────────────────────────────────────────────────────────────────
def crear_admin_inicial():
    if not usuarios_col.find_one({"rol": "admin"}):
        usuarios_col.insert_one({
            "nombre":    "Administrador",
            "correo":    "admin@clinica.com",
            "password":  generate_password_hash("admin123"),
            "rol":       "admin",
            "creado_en": datetime.utcnow()
        })
        print("✅ Admin creado → admin@clinica.com / admin123")

if __name__ == "__main__":
    crear_admin_inicial()
    app.run(debug=True)
