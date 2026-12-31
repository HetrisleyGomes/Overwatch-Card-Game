from flask import Blueprint, render_template, request, session, g
from services.collection_service import card_format, get_all_cards
from services.progress_service import registry_cards
from services.store_services import buy_pack_promotion, get_max_vault_infos, get_vault, generate_vault, buy_vault_item, get_vault_data_format, buy_theme, get_store_data
from services.inventory_service import get_img_logos, get_new_img
from services.connection_service import get_data_controller

from utils.json_utils import get_global_tips

store = Blueprint('store', __name__, static_folder='static', template_folder='templates')

# LOJINHAAAAAA =======================================
@store.route("/store")
def store_page():
    user = g.user
    lang = session.get("lang", "br")

    data = get_store_data(user, lang)

    return render_template('loja.html', **data)

@store.route("/comprar-pack", methods=["POST"])
def buy_store_item():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {
            "success": False,
            "erro": "Dados da compra inválidos."
        }, 400

    # Data info =================
    item_type = data.get("tipo")
    id_item = data.get("id")
    amount = int(data.get("amount"))
    buy_with_impetos = data.get("buy_with_impetos")

    # User info ================================
    user = g.user
    ctll = get_data_controller()
    user_data = ctll.get_user_data(user["id"])
    lang = session.get("lang", "br")

    if not user:
        return {"success": False, "erro": "Usuário não encontrado"}

    price = 0
    coins = 0
    msg = "Compra realizada!"
    #  Comprar =======================
    if item_type == "pack":
        if id_item == "comum":
            price = 100
            user_data["packs_comprados_comum"] += 1
        elif id_item == "raro":
            price = 500
            user_data["packs_comprados_raro"] +=1
        elif id_item == "radiante":
            price = 1000
            user_data["packs_comprados_radiante"] +=1
        elif id_item == "especial":
            price = 300
            user_data["packs_evento"] += 1

    elif item_type == "extra":
        if id_item == "daily_bonus":
            coins = 60
            user_data["has_already_get_daily_bonus"] = True
            msg = "Bônus resgatado!"
        elif id_item == "escudo":
            user_data["bloqueio_ofensiva"] += amount
            price = 100 * amount
    
    elif item_type == 'pontos':
        if id_item == '1':
            user_data = 1
            coins += 300
        elif id_item == '3':
            user_data = 3
            coins += 1000
    
    elif item_type == 'icone':
        imgs = get_img_logos()
        img = next(i for i in imgs if i["id"] == id_item)

        price = img["price"]
        get_new_img(user["id"], id_item)
        msg = "Icone " + img["lang"][lang]["nome"] + ' adquirido!'

    elif item_type == 'promotion_pack':
        price, pontos_ganhos_pack, cartas, icons = buy_pack_promotion(user['id'], id_item)
        registry_cards(cartas, "none", user["id"])
        if icons:
            for icon_id in icons:
                get_new_img(user["id"], icon_id)
        if pontos_ganhos_pack > 0:
            coins += pontos_ganhos_pack
        msg = "Pack promocional adquirido!"
    
    elif item_type == 'theme':
        price = buy_theme(user['id'], id_item)

    if buy_with_impetos:
        user_data["impetos"] -= price
    else:
        user_data["pontos"] -= price
    if coins > 0 :
        user_data["pontos"] += coins
    
    ctll.edit_user_data(user_data)

    return {
        "success": True,
        "pontos": user_data["pontos"],
        "msg": msg
    }

@store.route("/maximilien-vault")
def maximilien():
    user = g.user
    lang = session['lang']
    user_data = get_store_data(user, lang)

    cards = []
    current_vault = get_max_vault_infos()
    if not current_vault:
        return "Nenhum cofre ativo", 404
    cards_raw = get_vault(user['id'], current_vault)

    if cards_raw is None:
        return "Erro ao carregar o cofre do Maximilien.", 500

    if len(cards_raw) == 0:
        cards_raw = generate_vault(user['id'], current_vault)
    cartas_atuais = get_all_cards(user['id'])
    for card in cards_raw:
        data = card_format(card[0], lang, cartas_atuais)
        data['has_purshased'] = card[1]
        cards.append(data)

    vault_data = get_vault_data_format(current_vault)
    return render_template('vault.html', cartas=cards, vault_data=vault_data, lang=lang, **user_data)


@store.route("/comprar-carta-vault", methods=["POST"])
def buy_vault_card():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {
            "success": False,
            "erro": "Dados da compra inválidos."
        }, 400
    card_id = data.get("id")

    user = g.user
    lang = session['lang']

    if not user:
        return {"success": False, "erro": "Usuário não encontrado"}

    price = 1000
    msg = "Agradeço a sua compra!"

    registry_cards([card_format(card_id, lang)], "none", user["id"])
    buy_vault_item(user['id'], card_id)
    user_data = get_data_controller().get_user_data(user["id"])
    user_data["pontos"] -= price
    get_data_controller().change_points(user["id"], user_data["pontos"])

    return {
        "success": True,
        "pontos": user_data["pontos"],
        "msg": msg
    }