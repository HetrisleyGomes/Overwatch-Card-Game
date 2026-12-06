from flask import session
import json

from sql.controller.progress_controller import ProgressController
from sql.repositories.progress_repository import ProgressRepository

def save_deck_progress(conn, deck_json):
    deck_ids = json.loads(deck_json)

    repo = ProgressRepository(conn)
    ctll = ProgressController(repo)

    user_id = session["user_id"]

    ctll.set_deck(user_id, deck_ids)

def get_deck(conn):
    repo = ProgressRepository(conn)
    ctll = ProgressController(repo)

    user_id = session["user_id"]
    deck_atual = ctll.get_deck(user_id)
    return deck_atual
    