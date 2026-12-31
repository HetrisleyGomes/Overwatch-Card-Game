from utils.json_utils import get_characters, get_sets
from services.connection_service import get_progress_controller, get_data_controller

import random


def check_sets(user_id, lang):
    """Verifica se um conjunto de cartas foi completado.
    
    Keyword arguments:
    - conn: Conexão com o banco de dados.
    - user_id: Identificação do usuário.
    Return: Retorna o nome dos sets completados, e a quantidade de pontos obtidas
    """

    ctll = get_progress_controller()
    sets = get_sets()

    personagens_usuario = ctll.get_all_cards_id(user_id)
    sets_completos = ctll.get_all_sets(user_id)
    
    sets_nomes = []
    pontos_sets = 0

    for s in sets:
        set_id = s["id"]

        if set_id in sets_completos:
            continue

        # verificar se tem todos personagens
        completo = all(
            personagem in personagens_usuario
            for personagem in s["personagens"]
        )

        if completo:
            sets_nomes.append(s['lang'][lang]["nome"])
            sets_completos.append(set_id)
            ctll.set_set(user_id, set_id)
            recompensa = s.get("recompensa", {})
            pontos_sets += recompensa.get("pontos", 0)

        pontos_atuais = get_data_controller().get_points(user_id)
        pontos_soma = pontos_atuais + pontos_sets
        get_data_controller().change_points(user_id, pontos_soma)
    return sets_nomes, pontos_sets

def get_user_sets(user_id, lang):
    """Formata os sets e as cartas do usuário em um dicionário.
    
    Keyword arguments:
    - conn: Conexão com o banco de dados.
    - user_id: Identificação do usuário.
    Return: Retorna um dicionário com os sets, cada set tem um dicionário de cartas.
    """
    ctll = get_progress_controller()
    sets = get_sets()
    characters = get_characters()

    personagens_usuario = ctll.get_all_cards_id(user_id)
    mapa_characters = {c["id"]: c for c in characters}

    resultado = []

    for s in sets:
        personagens_set = s["personagens"]
        personagens_extra = s.get("other_personagens", [])

        progresso = sum(
            1 for p in personagens_set if p in personagens_usuario
        )
        completo = progresso == len(personagens_set)

        cartas = format_set_cards(
            personagens_set, mapa_characters, lang, personagens_usuario
        )
        cartas_extras = format_set_cards(
            personagens_extra, mapa_characters, lang, personagens_usuario
        )
        set_info = {
            "nome": s["lang"][lang]["nome"],
            "completo": completo,
            "cartas": cartas,
            "cartas_extra": cartas_extras,
            "progresso": f"{progresso}/{len(personagens_set)}",
            "progresso_percent": int((progresso / len(personagens_set)) * 100)
        }

        if completo:
            set_info["recompensa"] = s.get("recompensa", {})

        resultado.append(set_info)

    return resultado

def get_all_sets_formated(lang):
    sets = get_sets()
    characters = get_characters()

    mapa_characters = {c["id"]: c for c in characters}
    resultado = []

    for s in sets:
        cartas = format_set_cards(
            s["personagens"], mapa_characters, lang
        )
        cartas_extras = format_set_cards(
            s.get("other_personagens", []), mapa_characters, lang
        )
        set_info = {
            "nome": s["lang"][lang]["nome"],
            "cartas": cartas,
            "cartas_extra": cartas_extras,
            "link": s.get("link", False)
        }
        resultado.append(set_info)

    return resultado

def format_set_cards(personagens, mapa_characters, lang, personagens_usuario=None):
    cartas = []

    for cid in personagens:
        c = mapa_characters.get(cid)
        if not c:
            continue

        is_event = c.get("evento", False)
        if is_event == "extra":
            is_event = False

        carta = {
            "id": cid,
            "nome": c["lang"][lang]["nome"],
            "raridade": c["raridade"],
            "img": c["img"],
            "possui": cid in personagens_usuario if personagens_usuario is not None else None
        }

        if "icon_ref" in c:
            carta["icon_ref"] = c["icon_ref"]
        if is_event:
            carta["evento"] = is_event

        cartas.append(carta)
    return cartas

def format_inventory(user_id, lang):
    """Formata as cartas do usuário em um dicionário.
    
    Keyword arguments:
    - conn: Conexão com o banco de dados.
    - user_id: Identificação do usuário.
    Return: Retorna um dicionário com as cartas.
    """
    ctll = get_progress_controller()
    characters = get_characters()
    
    personagens_usuario = ctll.get_all_cards_id(user_id)

    cartas_view = []

    for c in characters:
        possui = c["id"] in personagens_usuario
        cartas_view.append({**format_full_card(c["id"], lang), "possui": possui})

    return cartas_view

def get_all_cards(user_id):
    return get_progress_controller().get_all_cards_id(user_id)

def get_all_cards_formated(lang):
    characters = get_characters()
    cartas_view = []
    
    for c in characters:
        cartas_view.append({**format_full_card(c["id"], lang)})

    return cartas_view

def card_format(card_id, lang, cartas_user = []):
    carta = get_all_cards_by_id(card_id)
    icon_ref = carta.get("icon_ref", False)
    foil = carta.get("foil", False)
    itens = {
        'carta_id': carta['id'],
        'carta_nome': carta["lang"][lang]['nome'],
        'carta_img': carta['img'],
        'raridade': carta['raridade'],
        'classe': carta['classe'],
        'subclasse': carta['subclasse'],
        'icon_ref': icon_ref,
        'foil': foil
    }
    if cartas_user:
        itens['possui'] = carta['id'] in cartas_user
    return itens

def get_all_cards_by_id(card_id):
    characters = get_characters()
    mapa_characters = {c["id"]: c for c in characters}
    carta = mapa_characters[card_id]
    return carta

def format_full_card(card_id, lang):
    carta = card_id
    if type(card_id) != dict:
        carta = get_all_cards_by_id(card_id)

    icon_ref = carta.get("icon_ref", False)
    foil = carta.get("foil", False)
    is_event = carta.get("evento", False)
    if is_event and is_event == "extra":
        is_event = False
    card_lang = carta["lang"][lang]

    card = {
        'id': carta['id'],
        'base': carta['base'],
        'nome': card_lang['nome'],
        'entrada': card_lang['entrada'],
        'ult_nome': card_lang['ult_nome'],
        'ult': card_lang['ult'],
        'img': carta['img'],
        'raridade': carta['raridade'],
        'classe': carta['classe'],
        'subclasse': carta['subclasse'],
        'icon_ref': icon_ref,
        'is_event': is_event,
        'foil': foil
    }
    return card

def get_pve_cards():
    characters = get_characters()
    cartas = []
    tank_counters = 0
    for i in range(12):
        possiveis = [p for p in characters if p.get("evento") is None and p not in cartas and (p["classe"] != "Tanque" or tank_counters < 3)]
        carta = random.choice(possiveis)
        tank_counters += 1 if carta['classe'] == 'Tanque' else 0
        cartas.append(carta['id'])
    return cartas

def bot_select_card(deck):
    return random.choice(deck)