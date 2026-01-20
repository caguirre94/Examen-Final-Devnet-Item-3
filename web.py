
#!/usr/bin/env python3
# web.py
from flask import Flask, request, redirect, url_for, session
# Si NO usas step1_core.py y tu núcleo está en app.py,
# cambia la siguiente línea por: from app import SECRET_KEY, init_db, get_user, create_user, verify_password, list_users
from step1_core import SECRET_KEY, init_db, get_user, create_user, verify_password, list_users

app = Flask(__name__)
app.secret_key = SECRET_KEY

# --------- Helpers básicos de HTML (sin Jinja) ---------
def page(title: str, body: str) -> str:
    return (
        "<!doctype html>"
        "<html lang='es'><head><meta charset='utf-8'>"
        f"<title>{title}</title></head><body>"
        f"<h2>{title}</h2>"
        f"{body}"
        "<hr>"
        "<p>"
        "/Inicio</a> | "
        "/registerRegistrar</a> | "
        "/loginIngresar</a> | "
        "/usersUsuarios</a> | "
        "/logoutSalir</a>"
        "</p>"
        "</body></html>"
    )

def msg_box(text: str) -> str:
    return f"<div>• {text}</div>"

# --------- Rutas ---------
@app.route("/health")
def health():
    return "OK", 200

@app.route("/")
def index():
    init_db()
    body = "<p>Demo Flask + SQLite — BD: <code>data/app.db</code></p>"
    return page("Inicio", body)

@app.route("/register", methods=["GET", "POST"])
def register():
    init_db()
    info = ""
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        if not username or not password:
            info = msg_box("Usuario y contraseña son obligatorios.")
        elif get_user(username):
            info = msg_box("El usuario ya existe.")
        else:
            create_user(username, password)
            return redirect(url_for("login"))
    form = (
        "<form method='post'>"
        "<label>Usuario</label><br>"
        "<input name='username' required><br>"
        "<label>Contraseña</label><br>"
        "<input name='password' type='password' required><br><br>"
        "<button type='submit'>Registrar</button>"
        "</form>"
    )
    return page("Registrar usuario", info + form)

@app.route("/login", methods=["GET", "POST"])
def login():
    init_db()
    info = ""
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        row = get_user(username)
        if row and verify_password(password, row["salt"], row["password_hash"]):
            session["user"] = username
            return redirect(url_for("users_view"))
        else:
            info = msg_box("Credenciales inválidas.")
    form = (
        "<form method='post'>"
        "<label>Usuario</label><br>"
        "<input name='username' required><br>"
        "<label>Contraseña</label><br>"
        "<input name='password' type='password' required><br><br>"
        "<button type='submit'>Ingresar</button>"
        "</form>"
    )
    return page("Ingresar", info + form)

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("index"))

@app.route("/users")
def users_view():
    init_db()
    if "user" not in session:
        return redirect(url_for("login"))
    rows = list_users()
    if not rows:
        body = "<p>(sin usuarios)</p>"
    else:
        items = "".join(
            f"<li>#{r['id']} — <b>{r['username']}</b> — creado: {r['created_at']}</li>"
            for r in rows
        )
        body = f"<p>Usuarios registrados:</p><ul>{items}</ul>"
    return page("Usuarios", body)

def runserver(host="0.0.0.0", port=5800):
    init_db()
    print(f"[INFO] Ejecutando Flask en http://{host}:{port}")
    app.run(host=host, port=port, debug=False)

if __name__ == "__main__":
    runserver()
