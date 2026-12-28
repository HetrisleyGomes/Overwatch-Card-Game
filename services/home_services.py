from flask import session
from math import floor

from services.user_service import verify_date, sum_xp
from services.events_service import get_active_events, get_last_log
from services.store_services import get_promotion, get_max_vault_infos, get_vault_data_format
from services.connection_service import get_data_controller
from services.mail_services import get_unread_count, get_user_notifications, mail_to
from utils.json_utils import get_global_tips, get_classes_lang

def load_home_data(user, lang):
    # Eventos -------------------
    event = get_active_events(lang)
    has_event = bool(event)

    # Validação diária -------------------
    ctll = get_data_controller()
    user_data = ctll.get_user_data(user["id"])
    user_data, was_change = verify_date(user_data, has_event)
    if was_change:
        ctll.edit_user_data(user_data)
        pass

    #mail_to(user['id'], "other", lang, {'sender_id': 0, 'sender_name': 'System'}, {"br": "teste", "en": "test"} )
    # Informações de página
    vault = get_max_vault_infos()
    user = { **user, **user_data }
    return {
        "user": user,
        "semana": floor(user_data["streak"] / 7),
        "ev": event,
        "log": get_last_log(),
        "proms": get_promotion(lang),
        "vault": vault,
        "vault_data": (
            get_vault_data_format(vault) if vault else None
        ),
        "mails": get_user_notifications(user['id']),
        "mail_count": get_unread_count(user['id']),
        "lang": lang,
        "global_tips": get_global_tips(lang)
    }

def load_pack_data(user, lang):
    user_data = get_data_controller().get_user_data(int(user["id"]))
    cards = session.pop("ultimo_pack")
    rarity = session.pop("ultimo_pack_rarity")
    points = session.pop("pontos_obtidos")
    xp_gained = session.pop("xp_obtido")
    sets, sets_points = session.pop("sets")

    user_data, level_uped = sum_xp(user_data, xp_gained)
    classes_tips = get_classes_lang(lang)

    return {
        "user": { **user, **user_data }, 
        "cartas": cards, 
        "tipo_pack": rarity, 
        "pontos": points,
        "sets": sets, 
        "pontos_sets": sets_points, 
        "xp_obtido": xp_gained, 
        "xp_final": user_data['xp'], 
        "level_uped": level_uped, 
        "classes_tips":classes_tips
    }

