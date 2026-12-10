from flask import Blueprint, render_template, request, session, g
from services.collection_service import card_format
from services.progress_service import registry_cards
from services.events_service import get_active_events
from services.store_services import get_promotion, buy_pack_promotion, get_user_infos, get_max_vault_infos, get_vault, generate_vault, buy_vault_item, get_vault_data_format, buy_theme
from services.inventory_service import get_img_logos, icon_view, get_new_img, themes_view

from sql.connection import get_db_connection

from utils.json_utils import get_global_tips

store = Blueprint('store', __name__, static_folder='static', template_folder='templates')

# LOJINHAAAAAA =======================================
@store.route("/store")
def store_page():
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    user = g.user
    lang = session.get("lang", "br")

    event = get_active_events(lang)
    imgs = icon_view(connection, user["id"], user["nivel"], event["id"] if event else None, lang)

    themes_log = get_user_infos(connection, user["id"], 'theme')
    themes = themes_view(lang, themes_log)

    prom = get_promotion(lang)
    prom_log = get_user_infos(connection, user["id"], 'promotion')

    max_is_here = True if get_max_vault_infos() else False
    global_tips = get_global_tips(lang, "store")

    return render_template('loja.html', user = user, ev=event, proms=prom, prom_log=prom_log, imgs=imgs, themes=themes, themes_log=themes_log, max_is_here= max_is_here, global_tips=global_tips)

@store.route("/comprar-pack", methods=["POST"])
def buy_store_item():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {
            "success": False,
            "erro": "Dados da compra inválidos."
        }, 400

    item_type = data.get("tipo")
    id_item = data.get("id")
    amount = int(data.get("amount"))
    buy_with_impetos = data.get("buy_with_impetos")

    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    user = g.user
    lang = session.get("lang", "br")

    if not user:
        return {"success": False, "erro": "Usuário não encontrado"}

    price = 0
    msg = "Compra realizada!"
    # 💰 regra de compra
    if item_type == "pack":
        if id_item == "comum":
            price = 100
            user["packs_comprados_comum"] += 1
        elif id_item == "raro":
            price = 500
            user["packs_comprados_raro"] +=1
        elif id_item == "radiante":
            price = 1000
            user["packs_comprados_radiante"] +=1
        elif id_item == "especial":
                price = 300
                user["packs_evento"] += 1

    elif item_type == "extra":
        if id_item == "daily_bonus":
            user["pontos"] += 60
            user["has_already_get_daily_bonus"] = True
            msg = "Bônus resgatado!"
        elif id_item == "escudo":
            user["bloqueio_ofensiva"] += amount
            price = 100 * amount
    
    elif item_type == 'pontos':
        if id_item == '1':
            price = 1
            user["pontos"] += 300
        elif id_item == '3':
            price = 3
            user["pontos"] += 1000
    
    elif item_type == 'icone':
        imgs = get_img_logos()
        img = next(i for i in imgs if i["id"] == id_item)

        price = img["price"]
        get_new_img(connection, user["id"], id_item)
        msg = "Icone " + img["lang"][lang]["nome"] + ' adquirido!'

    elif item_type == 'promotion_pack':
        price, pontos, cartas, icons = buy_pack_promotion(user['id'], id_item, connection)
        user = registry_cards(connection, cartas, "none", user)
        if icons:
            for icon_id in icons:
                get_new_img(connection, user["id"], icon_id)
        if pontos > 0:
            user["pontos"] += pontos
        msg = "Pack promocional adquirido!"
    
    elif item_type == 'theme':
        price = buy_theme(user['id'], id_item, connection)

    if buy_with_impetos:
        user["impetos"] -= price
    else:
        user["pontos"] -= price

    #update_user(connection, user)

    return {
        "success": True,
        "pontos": user["pontos"],
        "msg": msg
    }

@store.route("/maximilien-vault")
def maximilien():
    connection = get_db_connection()
    if connection is None:
       return "Erro ao conectar ao banco de dados.", 500

    user = g.user
    lang = session['lang']

    cards = []
    current_vault = get_max_vault_infos()
    if not current_vault:
        return "Nenhum cofre ativo", 404
    cards_raw = get_vault(connection, user['id'], current_vault)

    if cards_raw is None:
        return "Erro ao carregar o cofre do Maximilien.", 500

    if len(cards_raw) == 0:
        cards_raw = generate_vault(connection, user['id'], current_vault)

    for card in cards_raw:
        data = card_format(card[0], lang)
        data['has_purshased'] = card[1]
        cards.append(data)

    vault_data = get_vault_data_format(current_vault)
    global_tips = get_global_tips(lang, 'vault')
    return render_template('vault.html', user = user, cartas=cards, vault_data=vault_data, lang=lang, global_tips=global_tips)


@store.route("/comprar-carta-vault", methods=["POST"])
def buy_vault_card():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {
            "success": False,
            "erro": "Dados da compra inválidos."
        }, 400
    card_id = data.get("id")
    connection = get_db_connection()
    if connection is None:
        return "Erro ao conectar ao banco de dados.", 500

    user = g.user
    lang = session['lang']

    if not user:
        return {"success": False, "erro": "Usuário não encontrado"}

    price = 1000
    msg = "Agradeço a sua compra!"

    user = registry_cards(connection, [card_format(card_id, lang)], "none", user)
    buy_vault_item(connection, user['id'], card_id)
    user["pontos"] -= price
    #update_user(connection, user)

    return {
        "success": True,
        "pontos": user["pontos"],
        "msg": msg
    }