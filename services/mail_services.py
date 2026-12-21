from services.connection_service import get_mail_controller

NOTIFICATION_TYPES = {
    "br": {
        "friend_request": "Solicitação de amizade",
        "pvp_invite": "Convite para partida",
        "reward": "Recompensa recebida",
        "event": "Notificação de evento",
        "gift": "Presente recebido"
    },
    "en": {
        "friend_request": "Friend request",
        "pvp_invite": "Match invitation",
        "reward": "Reward received",
        "event": "Event notification",
        "gift": "Gift received"
    }
}
TITLES_EXEMPLES = {
    "br": {
        "friend_request": "Solicitação de amizade!",
        "pvp_invite": "Duelo!",
        "reward": "Recompensa recebida!",
        "event": "Evento em andamento!",
        "gift": "Presente recebido!"
    },
    "en": {
        "friend_request": "Friend request!",
        "pvp_invite": "Duel!",
        "reward": "Reward received!",
        "event": "Event in progress!",
        "gift": "Gift received!"
    }
}
MESSAGE_EXEMPLES = {
    "br": {
        "friend_request": "O Jogador [sender_name] enviou uma solicitação de amizade para você.",
        "pvp_invite": "O Jogador [sender_name] está te desafiando para um duelo.",
        "reward": "Você recebeu [recompensa][extra].",
        "event": "Aproveite o evento [evento_nome] em andamento! [evento_description].",
        "gift": "Você recebeu [recompensa]."
    },
    "en": {}
}

def mail_to(user_id, mail_type, lang, data_infos, message = None):
    data = {
        "request_id": data_infos["request_id"],
        "sender_id": data_infos["sender_id"],
        "sender_name": data_infos["sender_name"]
    }
    if message == None:
        message = MESSAGE_EXEMPLES[lang][mail_type],
        match mail_type:
            case "friend_request":
                message.replace("[sender_name]", data_infos["sender_name"])
            case "pvp_invite":
                message.replace("[sender_name]", data_infos["sender_name"])
            case "reward":
                message.replace("[recompensas]", data_infos["recompensas"])
                if data_infos["extra"]:
                    message.replace("[extra]", data_infos["extra"])
                else:
                    message.replace("[extra]", "")
            case "event":
                message.replace("[evento_nome]", data_infos["evento_nome"])
                message.replace("[evento_description]", data_infos["evento_description"])
            case "gift":
                message.replace("[recompensas]", data_infos["recompensas"])
    content = {
        "user_id": user_id,
        "type": NOTIFICATION_TYPES[lang][mail_type],
        "title": TITLES_EXEMPLES[lang][mail_type],
        "message": message,
        "data": data
    }
    get_mail_controller().send_mail(content)

def get_user_notifications(user_id):
    return get_mail_controller().get_mail_box(user_id)

def mark_as_read(mail_id):
    get_mail_controller().mark_as_read(mail_id)

def mark_all_as_read(user_id):
    get_mail_controller().mark_all_as_read(user_id)

def delete_notification(mail_id):
    get_mail_controller().delete_mail(mail_id)

def delete_all_notification(user_id):
    get_mail_controller().delete_mailbox(user_id)

def get_unread_count(user_id):
    return get_mail_controller().get_unread_count(user_id)