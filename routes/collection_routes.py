from flask import blueprints, render_template, request, session, redirect, url_for, g
from services.collection_service import format_inventory, list_user_sets
from services.deck_services import save_deck_progress, get_deck

from utils.json_utils import get_classes_lang, get_combat_tips, get_global_tips

from sql.connection import get_db_connection

collection_bp = blueprints.Blueprint('collection_bp', __name__, static_folder='static', template_folder='templates')


# Inventario =================================
@collection_bp.route("/inventory")
def inventory():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    user = g.user
    lang = session['lang']
    cards = format_inventory(connection, user['id'], lang)

    show_all = request.args.get("all", "0") == "1"
    global_tips = get_global_tips(lang, "inventory")
    classes_tips = get_classes_lang(lang)
    combate_tips = get_combat_tips(lang)
    
    return render_template('inventario.html', user = user, mostrar_todas = show_all, cartas=cards, global_tips=global_tips, classes_tips= classes_tips, combate_tips= combate_tips, lang=lang)

# Coleções =========================================
@collection_bp.route("/collection")
def collection():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    user = g.user
    lang = session["lang"]

    sets_usuario  = list_user_sets(connection, user['id'], lang)
    global_tips = get_global_tips(lang, "collections")

    return render_template('collection.html', user = user, sets =sets_usuario, global_tips=global_tips, lang=lang)

@collection_bp.route("/deck-builder")
def deck_builder():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500
    
    lang = session["lang"]
    cards = format_inventory(connection, session["user_id"],lang)
    deck = get_deck(connection)

    return render_template('deck_builder.html', cartas=cards, deck=deck)

@collection_bp.route("/save-deck", methods=["POST"])
def save_deck():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500
    
    deck_json = request.form.get("deck_data")
    save_deck_progress(connection, deck_json)

    return redirect(url_for("collection_bp.inventory"))