from flask import blueprints, render_template, request, session, redirect, url_for, g
from services.user_service import sum_xp
from services.progress_service import registry_cards
from services.pack_sevice import open_pack, open_event_pack
from services.collection_service import check_sets, format_inventory, get_all_cards_formated, list_user_sets, card_format, get_all_sets_formated
from services.events_service import get_active_events, is_theres_active_events
from services.store_services import get_promotion, buy_pack_promotion, get_user_infos, get_max_vault_infos, get_vault, generate_vault, buy_vault_item, get_vault_data_format, buy_theme
from services.inventory_service import get_img_logos, user_get_inventory, icon_view, get_new_img, themes_view
from services.translates import get_lang
from services.home_services import load_home_data

from utils.json_utils import get_classes_lang, get_combat_tips, get_global_tips, get_full_global_tips

from sql.controller.user_controller import UserController
from sql.repositories.user_repository import UserRepository
from sql.connection import get_db_connection

from server import app

from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash
from math import floor

main = blueprints.Blueprint('main', __name__, static_folder='static', template_folder='templates')

# Função de tradução -===============================
@app.context_processor
def inject_translations():
    lang = session.get("lang", "br")
    return {
        "_": lambda key: get_lang(lang).get(key, key)
    }

# Função de inserção de dados ===================
@main.before_request
def load_data():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
        return

    if "user_data" in session:
        g.user = session['user_data']
        return
    
    connection = get_db_connection()
    repo = UserRepository(connection)
    controller = UserController(repo)

    g.user = controller.get_user(user_id)
    if "user_data" not in session:
        session['user_data'] = g.user


# Rota principal ========================================
@main.route('/')
def home():
    lang = session["lang"]
    user = g.user
    data = load_home_data(user, lang)

    return render_template('home.html', **data)

# Abrir pacote ========================================
@main.route("/abrir-pack", methods=["POST"])
def open_pack_route():
    if request.method != "POST":
        return redirect(url_for("main.home"))
    
    # backend
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    lang = session['lang']
    user = g.user

    # obtem informações do form
    type = request.form.get("tipo")
    event_id = request.form.get("evento_id")

    # Lógica das cartas
    if type == "evento":
        cartas = open_event_pack(event_id, lang)
    else:
        cartas = open_pack(type, lang)

    user = registry_cards(connection, cartas, type, user)
    sets, points = check_sets(connection, user['id'], lang)
    user['pontos'] += points
    update_user(connection, user)

    session["ultimo_pack"] = cartas
    session["sets"] = [sets, points]
    if type == "evento":
        session["ultimo_pack_rarity"] = event_id
    else:
        session["ultimo_pack_rarity"] = type

    return redirect(url_for("main.result_pack"))

# Mostrar pacotes =================================
@main.route("/resultado-pack")
def result_pack():
    if "ultimo_pack" not in session:
        return redirect(url_for("main.home"))
    
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    user = session['user_data']

    cards = session.pop("ultimo_pack")
    rarity = session.pop("ultimo_pack_rarity")
    points = session.pop("pontos_obtidos")
    xp_gained = session.pop("xp_obtido")
    sets, sets_points = session.pop("sets")

    user, level_uped = sum_xp(user, xp_gained)
    update_user(connection, user)

    lang = session['lang']
    classes_tips = get_classes_lang(lang)
    
    return render_template("resultado.html", cartas = cards, user = user, tipo_pack=rarity, pontos=points, sets=sets, pontos_sets=sets_points, xp_obtido=xp_gained, xp_final=user['xp'], nivel=user['nivel'], level_uped=level_uped, classes_tips=classes_tips)


# Configurações =========================================
@main.route("/settings")
def settings():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    user = session["user_data"]
    lang = session["lang"]

    inventory = user_get_inventory(connection, user["id"])
    global_tips = get_global_tips(lang, "settings")

    return render_template('settings.html', user = user, inv=inventory, lang=lang, global_tips=global_tips)

@main.route("/atualizar-nome", methods=["POST"])
def update_name():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    repo = UserRepository(connection)
    ctll = UserController(repo)

    new_name = request.form.get("novo_nome")
    ctll.set_nome(session["user_id"], new_name)
    update_session_user(ctll)

    return redirect(url_for("main.settings"))

@main.route("/atualizar-lang", methods=["POST"])
def update_lang():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    repo = UserRepository(connection)
    ctll = UserController(repo)

    new_lang = request.form.get("lang")
    session["lang"] = new_lang
    ctll.set_lang(session["user_id"], new_lang)
    update_session_user(ctll)

    return redirect(url_for("main.settings"))

@main.route("/atualizar-foto", methods=["POST"])
def update_profile_icon():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    repo = UserRepository(connection)
    ctll = UserController(repo)

    data = request.get_json()
    new_img = data.get("imagem")

    ctll.set_foto(session["user_id"], new_img)
    update_session_user(ctll)

    return {"status": "ok"}

@main.route("/atualizar-tema", methods=["POST"])
def update_theme():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    repo = UserRepository(connection)
    ctll = UserController(repo)

    data = request.get_json()
    new_theme = data.get("tema")

    ctll.set_tema(session["user_id"], new_theme)
    update_session_user(ctll)

    return {"status": "ok"}

# EXCLUIR CONTA =======================================
@main.route("/excluir-perfil", methods=["POST"])
def delete_account():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    repo = UserRepository(connection)
    ctll = UserController(repo)

    user = session["user_data"]
    ctll.delete_user(user['id'])

    session.pop("user_id")
    session.pop('user_data')
    return redirect(url_for('main.login'))

# LOGOFF =========================================
@main.route("/sair")
def logoff():
    session.pop("user_id")
    session.pop('user_data')
    return redirect(url_for('main.login'))


# LOGIN ==============================================
@main.before_request
def verify_user():
    open_routes = ["main.login", "main.sign_in", "static", "main.register", "main.ping", "documents.robots", "documents.llms", "documents.sitemap", "main.gallery", "main.manual", "main.sets_gallery"]

    if 'user_id' not in session:
        if request.endpoint not in open_routes:
            return redirect(url_for('main.login'))
        
@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = str(request.form.get("senha"))

        connection = get_db_connection()
        if connection is None:
            return "Erro ao conectar ao banco de dados.", 500

        repo = UserRepository(connection)
        ctll = UserController(repo)

        user = ctll.find_user(email)
        if user is None or user == "'NoneType' object is not iterable":
            return render_template("login.html", erro="Usuário não encontrado")
        
        if not check_password_hash(user["senha"], password):
            return render_template("login.html", erro="Senha incorreta")
        
        if user:
            session["user_id"] = user["id"]
            session["lang"] = user["language"]
            return redirect(url_for("main.home"))
        
    return render_template("login.html")

@main.route("/registrar", methods=["GET"])
def sign_in():
    return render_template("registro.html")

@main.route("/registrar", methods=["POST"])
def register():
    if request.method == "POST":
        name = request.form.get("nome")
        email = request.form.get("email")
        password = request.form.get("senha")
        lang = request.form.get("lang")
        password_confirm = request.form.get("confirmar_senha")

        connection = get_db_connection()
        if connection is None:
            return "Erro ao conectar ao banco de dados.", 500

        repo = UserRepository(connection)
        ctll = UserController(repo)

        # validar senha
        if password != password_confirm:
            return render_template("registro.html", erro="As senhas não coincidem")

        if len(password) < 4:
            return render_template("registro.html", erro="Senha muito curta")

        # email já existe
        if ctll.check_email(email):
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
            "ultimo_login": datetime.now().strftime("%Y-%m-%d"),
            "packs_evento": has_event
        }
        
        user_id = ctll.create_user(user)
        get_new_img(connection, user_id, "f1")
        get_new_img(connection, user_id, "f2")
        buy_theme(user_id, 'default', connection)
        # login automático
        session["user_id"] = user_id
        session["lang"] = lang

        return redirect(url_for("main.home"))

    return render_template("registro.html")

@main.route("/ping")
def ping():
    return "ok", 200

def update_session_user(ctll):
    user = ctll.get_user(session["user_id"])
    session['user_data'] = user

def update_user(conn, user):
    repo = UserRepository(conn)
    ctll = UserController(repo)
    ctll.edit_user(user['id'], user)
    update_session_user(ctll)

@main.route("/api/theme-music")
def theme_music():
    user_id = session.get("user_id")
    if not user_id: return {"url": None}

    user = session['user_data']
    theme = user["theme"]

    if theme == "anubis_temple-theme":
        return {
            "url": url_for("static", filename="sounds/legendary_themes/background_anubis.mp3")
        }
    elif theme == "hanamura-theme":
        return {
            "url": url_for("static", filename="sounds/legendary_themes/background_hanamura.mp3")
        }
    else:
        return {
            "url": url_for("static", filename="sounds/background.mp3")
        }