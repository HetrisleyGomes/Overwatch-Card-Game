from flask import Blueprint, render_template, request, session, redirect, url_for, g
from services.user_service import atualizar_nome, atualizar_lang, atualizar_foto, atualizar_tema, user_merge_data
from services.progress_service import registry_cards
from services.pack_sevice import open_pack, open_event_pack
from services.collection_service import check_sets
from services.inventory_service import user_get_inventory
from services.translates import get_lang
from services.home_services import load_home_data, load_pack_data
from services.mail_services import verify_award, delete_notification, verify_all_awards, delete_all_notification

from utils.json_utils import get_global_tips
from server import app


main = Blueprint('main', __name__, static_folder='static', template_folder='templates')

# Função de tradução -===============================
@app.context_processor
def inject_translations():
    lang = session.get("lang", "br")
    return {
        "_": lambda key: get_lang(lang).get(key, key)
    }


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
    lang = session['lang']
    user = g.user

    # obtem informações do form
    pack_type = request.form.get("tipo")
    event_id = request.form.get("evento_id")

    # Lógica das cartas
    if pack_type == "evento":
        cartas = open_event_pack(event_id, lang)
    else:
        cartas = open_pack(pack_type, lang)

    registry_cards(cartas, pack_type, user["id"])
    sets, points = check_sets(user['id'], lang)
    #update_user(connection, user)

    session["ultimo_pack"] = cartas
    session["sets"] = [sets, points]
    if pack_type == "evento":
        session["ultimo_pack_rarity"] = event_id
    else:
        session["ultimo_pack_rarity"] = pack_type

    return redirect(url_for("main.result_pack"))

# Mostrar pacotes =================================
@main.route("/resultado-pack")
def result_pack():
    if "ultimo_pack" not in session:
        return redirect(url_for("main.home"))
    user = g.user
    lang = session['lang']

    data = load_pack_data(user, lang)
    
    return render_template("resultado.html", **data)


# Configurações =========================================
@main.route("/settings")
def settings():
    user = g.user
    lang = session["lang"]

    inventory = user_get_inventory(user["id"])
    global_tips = get_global_tips(lang, "settings")

    return render_template('settings.html', user = user_merge_data(user), inv=inventory, lang=lang, global_tips=global_tips)

@main.route("/atualizar-nome", methods=["POST"])
def update_name():
    new_name = request.form.get("novo_nome")
    atualizar_nome(session["user_id"], new_name)
    return redirect(url_for("main.settings"))

@main.route("/atualizar-lang", methods=["POST"])
def update_lang():
    new_lang = request.form.get("lang")
    session["lang"] = new_lang
    atualizar_lang(session["user_id"], new_lang)
    return redirect(url_for("main.settings"))

@main.route("/atualizar-foto", methods=["POST"])
def update_profile_icon():
    data = request.get_json()
    new_img = data.get("imagem")
    atualizar_foto(session["user_id"], new_img)
    return {"status": "ok"}

@main.route("/atualizar-tema", methods=["POST"])
def update_theme():
    data = request.get_json()
    new_theme = data.get("tema")
    atualizar_tema(session["user_id"], new_theme)
    return {"status": "ok"}

@main.route("/check_mail/<int:mail_id>", methods=["POST"])
def check_mail(mail_id):
    return verify_award(mail_id)

@main.route("/delete_mail/<int:mail_id>", methods=["POST"])
def delete_mail(mail_id):
    return delete_notification(mail_id)

@main.route("/check_all_mails", methods=["POST"])
def check_all_mails():
    return verify_all_awards()

@main.route("/delete_all_mails", methods=["POST"])
def delete_all_mails():
    return delete_all_notification()

@main.route("/ping")
def ping():
    return "ok", 200

@main.route("/api/theme-music")
def theme_music():
    user_id = session.get("user_id")
    if not user_id: return {"url": None}

    user = g.user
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