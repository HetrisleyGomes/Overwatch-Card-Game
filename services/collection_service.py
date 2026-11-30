from utils.json_utils import get_characters, get_sets
from sql.controller.progress_controller import ProgressController
from sql.repositories.progress_repository import ProgressRepository

import random


def check_sets(conn, user_id, lang):
    """Verifica se um conjunto de cartas foi completado.
    
    Keyword arguments:
    - conn: Conexão com o banco de dados.
    - user_id: Identificação do usuário.
    Return: Retorna o nome dos sets completados, e a quantidade de pontos obtidas
    """

    repo = ProgressRepository(conn)
    ctll = ProgressController(repo)

    sets = get_sets()
    personagens_usuario = ctll.get_all_cards_id(user_id)
    sets_completos = ctll.get_all_sets(user_id)
    
    sets_nomes = []
    pontos_sets = 0

    for s in sets:
        set_id = s["id"]

        # já completou → ignora
        if set_id in sets_completos:
            continue

        # verifica se tem todos personagens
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
        

    
    return sets_nomes, pontos_sets

def format_inventory(conn, user_id, lang):
    """Formata as cartas do usuário em um dicionário.
    
    Keyword arguments:
    - conn: Conexão com o banco de dados.
    - user_id: Identificação do usuário.
    Return: Retorna um dicionário com as cartas.
    """
    repo = ProgressRepository(conn)
    ctll = ProgressController(repo)

    characters = get_characters()

    personagens_usuario = ctll.get_all_cards_id(user_id)

    cartas_view = []

    for c in characters:
        cid = c["id"]

        c_lang = c["lang"][lang]
        possui = cid in personagens_usuario
        icon_ref = c.get("icon_ref", False)
        golden_weapon = c.get("golden_weapon", False)
        foil = c.get("foil", False)
        is_event = c.get("evento", False)
        if is_event and is_event == "extra":
            is_event = False

        cartas_view.append({
            "id": cid,
            "base": c["base"],
            "nome": c_lang["nome"],
            "classe": c["classe"],
            "subclasse": c["subclasse"],
            "entrada": c_lang["entrada"],
            "ult_nome": c_lang["ult_nome"],
            "ult": c_lang["ult"],
            "raridade": c["raridade"],
            "img": c["img"],
            "icon_ref": icon_ref,
            "is_evento": is_event,
            "golden_weapon": golden_weapon,
            "foil": foil,
            "possui": possui
        })

    return cartas_view

def get_all_cards_formated(lang):
    characters = get_characters()
    cartas_view = []
    
    for c in characters:
        cid = c["id"]

        c_lang = c["lang"][lang]
        icon_ref = c.get("icon_ref", False)
        golden_weapon = c.get("golden_weapon", False)
        foil = c.get("foil", False)
        is_event = c.get("evento", False)
        if is_event and is_event == "extra":
            is_event = False

        cartas_view.append({
            "id": cid,
            "base": c["base"],
            "nome": c_lang["nome"],
            "classe": c["classe"],
            "subclasse": c["subclasse"],
            "entrada": c_lang["entrada"],
            "ult_nome": c_lang["ult_nome"],
            "ult": c_lang["ult"],
            "raridade": c["raridade"],
            "img": c["img"],
            "icon_ref": icon_ref,
            "is_evento": is_event,
            "golden_weapon": golden_weapon,
            "foil": foil,
        })
    return cartas_view

def list_user_sets(conn, user_id, lang):
    """Formata os sets e as cartas do usuário em um dicionário.
    
    Keyword arguments:
    - conn: Conexão com o banco de dados.
    - user_id: Identificação do usuário.
    Return: Retorna um dicionário com os sets, cada set tem um dicionário de cartas.
    """

    repo = ProgressRepository(conn)
    ctll = ProgressController(repo)

    sets = get_sets()
    characters = get_characters()
    personagens_usuario = ctll.get_all_cards_id(user_id)
    resultado = []
    mapa_characters = {c["id"]: c for c in characters}

    for s in sets:
        set_name = s["lang"][lang]["nome"]
        personagens_set = s["personagens"]
        personagens_set_extra = s.get("other_personagens", [])

        completo = all(
            personagem in personagens_usuario
            for personagem in personagens_set
        )
        progresso = sum(
            1 for p in personagens_set if p in personagens_usuario
        )

        cartas_detalhadas = []

        for cid in personagens_set:
            c = mapa_characters.get(cid)
            if not c:
                continue
            
            possui = cid in personagens_usuario
            is_event = c.get("evento", False)
            if is_event and is_event == "extra":
                is_event = False
            icon_ref = c.get("icon_ref", False)

            cartas_detalhadas.append({
            "id": cid,
            "nome": c["lang"][lang]["nome"],
            "raridade": c["raridade"],
            "img": c["img"],
            "icon_ref": icon_ref,
            "evento": is_event,
            "possui": possui,
        })
            
        cartas_extras = []
        if personagens_set_extra is not None:
            for cid in personagens_set_extra:
                c = mapa_characters.get(cid)
                if not c:
                    continue

                possui = cid in personagens_usuario
                cartas_extras.append({
                "id": cid,
                "nome": c["lang"][lang]["nome"],
                "raridade": c["raridade"],
                "img": c["img"],
                "possui": possui,
            })

        set_info = {
            "nome": set_name,
            "completo": completo,
            "cartas": cartas_detalhadas,
            "cartas_extra": cartas_extras,
            "progresso": f"{progresso}/{len(personagens_set)}",
            "progresso_percent": int((progresso/len(personagens_set))*100)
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
        personagens_set = s["personagens"]
        personagens_set_extra = s.get("other_personagens", [])
        cartas_sets = []
        for cid in personagens_set:
            c = mapa_characters[cid]
            if not c:
                continue
            
            is_event = c.get("evento", False)
            if is_event and is_event == "extra":
                is_event = False
            icon_ref = c.get("icon_ref", False)

            cartas_sets.append({
            "id": cid,
            "nome": c["lang"][lang]["nome"],
            "raridade": c["raridade"],
            "img": c["img"],
            "icon_ref": icon_ref,
            "evento": is_event
        })
            
        cartas_extras = []
        if personagens_set_extra is not None:
            for cid in personagens_set_extra:
                c = mapa_characters[cid]
                if not c:
                    continue

                cartas_extras.append({
                "id": cid,
                "nome": c["lang"][lang]["nome"],
                "raridade": c["raridade"],
                "img": c["img"]
            })

        set_info = {
            "nome": s["lang"][lang]["nome"],
            "cartas": cartas_sets,
            "cartas_extra": cartas_extras,
            "link": s.get('link', False)
        }

        resultado.append(set_info)
    return resultado

def card_format(carta_id, lang):
    characters = get_characters()
    mapa_characters = {c["id"]: c for c in characters}
    carta = mapa_characters[carta_id]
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
    return itens

def format_full_card(carta, lang):
    icon_ref = carta.get("icon_ref", False)
    card_lang = carta["lang"][lang]
    card = {
    'id': carta['id'],
    "base": carta['base'],
    'nome': card_lang['nome'],
    'entrada': card_lang['entrada'],
    'ult_nome': card_lang['ult_nome'],
    'ult': card_lang['ult'],
    'img': carta['img'],
    'raridade': carta['raridade'],
    'classe': carta['classe'],
    'subclasse': carta['subclasse'],
    'icon_ref': icon_ref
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