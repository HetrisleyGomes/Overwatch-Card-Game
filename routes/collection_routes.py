from flask import Blueprint, render_template, request, session, redirect, url_for, g
from services.collection_service import format_inventory, get_user_sets
from services.deck_services import save_deck_progress, get_deck
from services.user_service import user_merge_data
from utils.json_utils import get_classes_lang, get_combat_tips, get_global_tips

collection = Blueprint('collection', __name__, static_folder='static', template_folder='templates')


# Inventario =================================
@collection.route("/inventory")
def inventory():
    user = g.user
    lang = session.get("lang", "br")
    cards = format_inventory(user['id'], lang)

    show_all = request.args.get("all", "0") == "1"
    global_tips = get_global_tips(lang, "inventory")
    classes_tips = get_classes_lang(lang)
    combate_tips = get_combat_tips(lang)
    
    return render_template('inventario.html', user = user_merge_data(user), mostrar_todas = show_all, cartas=cards, global_tips=global_tips, classes_tips= classes_tips, combate_tips= combate_tips, lang=lang)

# Coleções =========================================
@collection.route("/collection")
def collection_page():
    user = g.user
    lang = session.get("lang", "br")

    sets_usuario  = get_user_sets(user['id'], lang)
    global_tips = get_global_tips(lang, "collections")

    return render_template('collection.html', user = user_merge_data(user), sets =sets_usuario, global_tips=global_tips, lang=lang)

@collection.route("/deck-builder")
def deck_builder():
    user = g.user
    lang = session.get("lang", "br")
    cards = format_inventory(user["id"],lang)
    deck = get_deck(user["id"])

    return render_template('deck_builder.html', cartas=cards, deck=deck)

@collection.route("/save-deck", methods=["POST"])
def save_deck():
    deck_json = request.form.get("deck_data")
    save_deck_progress(deck_json)

    return redirect(url_for("collection.inventory"))