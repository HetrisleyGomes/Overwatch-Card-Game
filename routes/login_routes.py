from flask import Blueprint, render_template, request, session, redirect, url_for, g
from services.connection_service import get_user_controller, get_data_controller
from services.events_service import is_theres_active_events
from services.inventory_service import get_new_img
from services.store_services import buy_theme

from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash
from server import app


auth = Blueprint('auth', __name__, static_folder='static', template_folder='templates')

PUBLIC_ENDPOINTS = {
    "auth.login",
    "auth.sign_in",
    "auth.register",
    "main.ping",
    "documents.gallery",
    "documents.manual",
    "documents.sets_gallery",
    "documents.robots",
    "documents.llms",
    "documents.sitemap",
}

# LOGOFF =========================================
@auth.route("/sair")
def logoff():
    session.clear()
    return redirect(url_for('auth.login'))

# LOGIN ==============================================
@app.before_request
def authenticate_user():
    endpoint = request.endpoint
    if endpoint is None:
        return

    if endpoint == "static" or endpoint in PUBLIC_ENDPOINTS:
        return

    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
        return redirect(url_for("auth.login"))
    
    ctll = get_user_controller()
    user = ctll.get_user(user_id)

    if not isinstance(user, dict):
        session.clear()
        return redirect(url_for("auth.login"))

    g.user = user
        
@auth.route("/login", methods=["GET", "POST"])
def login():
    convert_to_new_data_format()

    if request.method == "POST":
        email = request.form.get("email")
        password = str(request.form.get("senha"))

        ctll = get_user_controller()
        user = ctll.find_user(email)

        if user is None or user == "'NoneType' object is not iterable":
            return render_template("login.html", erro="Usuário não encontrado")
        
        if not check_password_hash(user["senha"], password):
            return render_template("login.html", erro="Senha incorreta")

        if user:
            session.clear()
            session["user_id"] = user["id"]
            session["user"] = ctll.get_user(user["id"])
            session["lang"] = user["language"]
            return redirect(url_for("main.home"))
        
    return render_template("login.html")

@auth.route("/registrar", methods=["GET"])
def sign_in():
    return render_template("registro.html")

@auth.route("/registrar", methods=["POST"])
def register():
    if request.method == "POST":
        name = request.form.get("nome")
        email = request.form.get("email")
        password = request.form.get("senha")
        lang = request.form.get("lang")
        password_confirm = request.form.get("confirmar_senha")

        # validar senha
        if password != password_confirm:
            return render_template("registro.html", erro="As senhas não coincidem")

        if len(password) < 4:
            return render_template("registro.html", erro="Senha muito curta")

        # email já existe
        if get_data_controller().check_email(email):
            return render_template("registro.html", erro="Email já cadastrado")
        # hash da senha
        password_hash = generate_password_hash(password)

        has_event = 0 
        if is_theres_active_events(): 
            has_event = 1
        
        user = {
            "nome": name,
            "email": email,
            "senha": password_hash,
            "lang": lang,
        }
        
        user_id = get_user_controller().create_user(user)
        data_content = {
            "user_id": user_id,
            "ultimo_login": datetime.now().strftime("%Y-%m-%d"),
            "packs_evento": has_event
        
        }
        get_data_controller().create_user(data_content)
        get_new_img(user_id, "f1")
        get_new_img(user_id, "f2")
        buy_theme(user_id, 'default')

        # login automático
        session["user_id"] = user_id
        user["id"] = user_id
        session["user"] = user
        session["lang"] = lang

        return redirect(url_for("main.home"))

    return render_template("registro.html")

# EXCLUIR CONTA =======================================
@auth.route("/excluir-perfil", methods=["POST"])
def delete_account():
    user = g.user

    ctll = get_user_controller()
    ctll.delete_user(user['id'])

    session.clear()
    return redirect(url_for('auth.login'))

def convert_to_new_data_format():
    ctll = get_data_controller()

    from sql.connection import get_db_connection
    from sql.controller.user_controller_copy import UserController
    from sql.repositories.user_repository_copy import UserRepository

    for i in range(2, 13):

        conn = get_db_connection()

        if conn is None:
            raise ConnectionError("Erro de conexão.")

        try:
            old_data = UserController(
                UserRepository(conn)
            ).get_user(i)
            print("old data")
            print(old_data)
            if old_data is None:
                print(f"Usuário {i} não encontrado.")
                continue

            info = {
                "user_id": i,
                "ultimo_login": datetime.now().strftime("%Y-%m-%d"),
                "packs_evento": 0
            }
            print("Antes do create:", ctll._UserDataController__conn.closed)
            result = ctll.create_user(info)
            print("Depois do create:", ctll._UserDataController__conn.closed)
            print("Resultado create:", result)
            if isinstance(result, str):
                raise Exception(result)

            result = ctll.edit_user_data(old_data)
            print("Depois do edit:", ctll._UserDataController__conn.closed)
            print("Resultado edit:", result)
            if isinstance(result, str):
                raise Exception(result)

            conn.commit()

            print(f"Usuário {i} convertido com sucesso!")

        except Exception as e:
            conn.rollback()
            print(f"Erro ao converter usuário {i}: {e}")

        finally:
            conn.close()

