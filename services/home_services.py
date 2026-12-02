from flask import session
from math import floor

from services.user_service import verify_date
from services.events_service import get_active_events, get_last_log
from services.store_services import get_promotion, get_max_vault_infos, get_vault_data_format

from utils.json_utils import get_global_tips

def load_home_data(user, lang, user_controller):
    # Eventos -------------------
    event = get_active_events(lang)
    has_event = bool(event)
    if has_event:
        session['event'] = event.id

    # Validação diária -------------------
    user, was_change = verify_date(user, has_event)
    if was_change:
        user_controller.daily_update(user)

    # Informações de página
    vault = get_max_vault_infos()

    return {
        "user": user,
        "semana": floor(user["streak"] / 7),
        "ev": event,
        "log": get_last_log(),
        "proms": get_promotion(lang),
        "vault": vault,
        "vault_data": (
            get_vault_data_format(vault) if vault else None
        ),
        "lang": lang,
        "global_tips": get_global_tips(lang)
    }