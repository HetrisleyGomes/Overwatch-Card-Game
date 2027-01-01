from datetime import datetime, timedelta
from flask import session
from services.connection_service import get_user_controller, get_data_controller

# Atualizar data ===========================================
def verify_date(user, evento = False):
    """Atualiza os pacotes diários verificando a última data de entrada
    
    Keyword arguments:
    - user: Usuário.
    - event: Caso haja um evento ativo.
    Return: Retorna o próprio usuário, e um aviso de mudança.
    """
    ultimo_login_str = user["ultimo_login"]
    hoje = datetime.now().date()
    ultimo_login = datetime.strptime(ultimo_login_str, "%Y-%m-%d").date()
    has_change = False

    if ultimo_login != hoje:
        user["ultimo_login"] = hoje.strftime("%Y-%m-%d")
        user["packs_diarios_abertos"] = 2
        user["has_already_get_daily_bonus"] = False

        ontem = hoje - timedelta(days=1)
        if ultimo_login == ontem or user["bloqueio_ofensiva"] > 0:
            user["streak"] += 1
            user["pontos"] += int(user["streak"])
            if (user["streak"] % 7) == 0:
                get_streak_bonus(user)
            if ultimo_login != ontem:
                user["bloqueio_ofensiva"] -= 1
        else:
            user["streak"] = 1

        # Evento
        if evento:
            user["packs_evento"] += 1
        else:
            if user["packs_evento"] >= 1:
                packs = user["packs_evento"]
                user["packs_evento"] = 0
                user["pontos"] = packs * 100
        has_change = True
    return user, has_change

def get_streak_bonus(user):
    """Recebe um bônus de login semanal
    Keyword arguments:
    - user: Usuário.
    Return: None, mas altera o usuário adicionando novos pacotes.
    """
    streak = user["streak"]
    semanas = streak / 7
    match semanas:
        case 1:
            user["packs_comprados_comum"] += 4
            user["pontos"] += 300
        case 2:
            user["packs_comprados_raro"] += 2
            user["pontos"] += 500
        case 3:
            user["packs_comprados_comum"] += 2
            user["packs_comprados_raro"] += 3
            user["pontos"] += 900
        case 4:
            user["packs_comprados_comum"] += 4
            user["packs_comprados_raro"] += 3
            user["impetos"] += 1
        case 5:
            user["packs_comprados_raro"] += 4
            user["pontos"] += 1000
            user["impetos"] += 1
        case 6:
            user["packs_comprados_radiante"] += 1
            user["pontos"] += 1000
            user["impetos"] += 2
        case 7:
            user["packs_comprados_radiante"] += 2
            user["pontos"] += 1500
            user["impetos"] += 2
        case 8:
            user["packs_comprados_radiante"] += 3
            user["pontos"] += 2000
            user["impetos"] += 3
        case _:
            user["packs_comprados_radiante"] += 4
            user["pontos"] += 2500
            user["impetos"] += 5

# XP e Nivel ===========================
def sum_xp(user_data, xp):
    """Calcula experiência e nivelamento
    Keyword arguments:
    - user: Usuário.
    - xp: Experiência ganha.
    Return: Usuário e um aviso de subida de nível
    """
    has_level_uped = False
    user_data["xp"] += xp
    
    while True:
        nivel_cap = 100 + (user_data["nivel"] * 50)

        if user_data["xp"] >= nivel_cap:
            user_data["xp"] -= nivel_cap
            user_data["nivel"] += 1
            user_data["pontos"] += nivel_cap
            user_data["impetos"] += 1
            level_up_pack(user_data, user_data["nivel"])
            has_level_uped = True
        else:
            break

    get_data_controller().edit_user_data(user_data)

    return (user_data, has_level_uped)

def level_up_pack(user_data, nivel):
    """Recebe um bônus de login semanal
    Keyword arguments:
    - user: Usuário.
    Return: None, mas altera o usuário adicionando novos pacotes.
    """
    if nivel % 2 == 0:
        user_data["packs_comprados_comum"] += 3
    else:
        user_data["packs_comprados_comum"] += 1
        user_data["packs_comprados_raro"] += 1

def obter_item_mail(user_id, item_id, item_value):
    user_data = get_data_controller().get_user_data(user_id)
    user_data['user_id'] = user_id
    match item_id:
        case 1:
            user_data['pontos'] += item_value
        case 2:
            user_data['impetos'] += item_value
        case 3:
            user_data['bloqueio_ofensiva'] += item_value
        case 4:
            user_data['packs_comprados_comum'] += item_value
        case 5:
            user_data['packs_comprados_raro'] += item_value
        case 6:
            user_data['packs_comprados_radiante'] += item_value
        case 7:
            user_data['packs_evento'] += item_value
    
    get_data_controller().edit_user_data(user_data)

def atualizar_nome(user_id, new_name):
    ctll = get_user_controller()
    ctll.set_nome(user_id, new_name)

def atualizar_lang(user_id, new_lang):
    ctll = get_user_controller()
    ctll.set_lang(user_id, new_lang)

def atualizar_foto(user_id, new_img):
    ctll = get_user_controller()
    ctll.set_foto(user_id, new_img)

def atualizar_tema(user_id, new_tema):
    ctll = get_user_controller()
    ctll.set_tema(user_id, new_tema)

def user_merge_data(user):
    user_data = get_data_controller().get_user_data(int(user["id"]))
    return { **user, **user_data }
