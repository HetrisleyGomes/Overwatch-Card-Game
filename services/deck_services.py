from flask import session
import json

from services.connection_service import get_progress_controller
def save_deck_progress(deck_json):
    ctll = get_progress_controller()

    deck_ids = json.loads(deck_json)
    user_id = session["user_id"]

    ctll.set_deck(user_id, deck_ids)

def get_deck(user_id):
    ctll = get_progress_controller()

    deck_atual = ctll.get_user_deck(user_id)
    return deck_atual
    