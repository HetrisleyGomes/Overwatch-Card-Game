from services.connection_service import get_mail_controller
from flask import jsonify, session
from services.user_service import obter_item_mail

TITLES_EXEMPLES = {
    "br": {
        "friend_request": "Solicitação de amizade",
        "pvp_invite": "Convite para partida",
        "reward": "Recompensa recebida",
        "event": "Notificação de evento",
        "gift": "Presente recebido",
        "other": "Notificação"
    },
    "en": {
        "friend_request": "Friend request",
        "pvp_invite": "Match invitation",
        "reward": "Reward received",
        "event": "Event notification",
        "gift": "Gift received",
        "other": "Notification"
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
    "en": {
        "friend_request": "Player [sender_name] has sent you a friend request.",
        "pvp_invite": "Player [sender_name] is challenging you to a duel.",
        "reward": "You have received [recompensa][extra].",
        "event": "Enjoy the ongoing [evento_nome] event! [evento_description].",
        "gift": "You have received [recompensa]."
    }
}

def mail_to(user_id, mail_type, lang, data_infos, message = None):
    data = {
        "request_id": user_id,
        "sender_id": data_infos["sender_id"],
        "sender_name": data_infos["sender_name"]
    }
    if message is None:
        message = MESSAGE_EXEMPLES[lang][mail_type]

        match mail_type:
            case "friend_request" | "pvp_invite":
                message = message.replace(
                    "[sender_name]", data_infos["sender_name"]
                )
            case "reward":
                message = message.replace(
                    "[recompensa]", formater_recompensa(data_infos["recompensa"])
                )
                message = message.replace(
                    "[extra]", data_infos.get("extra") or ""
                )
            case "event":
                message = message.replace(
                    "[evento_nome]", data_infos["evento_nome"]
                )
                message = message.replace(
                    "[evento_description]", data_infos["evento_description"]
                )
            case "gift":
                message = message.replace(
                    "[recompensa]", formater_recompensa(data_infos["recompensa"], lang)
                )
    else:
        message = message[lang]
    
    if mail_type in ['reward', 'gift']:
        data["recompensa"] = data_infos["recompensa"]
    if "extra" in data_infos:
        data['extra'] = data_infos['extra']

    content = {
        "user_id": user_id,
        "type": mail_type,
        "title": TITLES_EXEMPLES[lang][mail_type],
        "message": message,
        "data": data
    }
    get_mail_controller().send_mail(content)

def get_user_notifications(user_id):
    return get_mail_controller().get_mail_box(user_id)

def verify_award(mail_id):
    try:
        mail = get_mail_controller().get_mail(mail_id)
        if mail is None:
            return jsonify({
                "success": False,
                "message": "Mensagem não encontrada."
            }), 404
        if mail['is_read']:
            return jsonify({
                "success": False,
                "message": "Esta mensagem já foi lida."
            }), 400
        
        mark_as_read(mail_id)
        if mail['type'] in ["reward", "gift"]:
            data = mail['data']
            obter_item_mail(session['user_id'], int(data['recompensa'][0]), int(data['recompensa'][1:]))
            return jsonify({
                "success": True,
                "message": "Mensagem marcada como lida.",
                "unread_count": get_unread_count(session['user_id']),
                "item_id": int(data['recompensa'][0]),
                "item_value": int(data['recompensa'][1:])
            })

        return jsonify({
            "success": True,
            "message": "Mensagem marcada como lida.",
            "unread_count": get_unread_count(session['user_id']),
        })

    except Exception as e:
        print(f"Erro ao processar mensagem: {e}")

        return jsonify({
            "success": False,
            "message": "Não foi possível processar a mensagem."
        }), 500

def verify_all_awards():
    try:
        mails = get_user_notifications(session['user_id'])
        mails = [mail for mail in mails if not mail['is_read']]
        rewards = []
        for mail in mails:
            if mail['type'] in ["reward", "gift"]:
                data = mail['data']
                obter_item_mail(session['user_id'], int(data['recompensa'][0]), int(data['recompensa'][1:]))
                rewards.append(formater_recompensa(data["recompensa"], session['lang']))
        print(rewards)
        mark_all_as_read(session['user_id'])
        return jsonify({
            "success": True,
            "message": "Mensagem marcada como lida.",
            "rewards": rewards
        })
    except Exception as e:
        print(f"Erro ao processar mensagem: {e}")

        return jsonify({
            "success": False,
            "message": "Não foi possível processar a mensagem."
        }), 500

def formater_recompensa(data, lang):
    tipo = int(data[0])
    recompensa = ''
    match tipo:
        case 1:
            recompensa = 'Pontos' if lang == 'br' else 'Points'
        case 2:
            recompensa = 'Impetos' if lang == 'br' else 'Prisms'
        case 3:
            recompensa = 'Escudo' if lang == 'br' else 'Shield'
        case 4:
            recompensa = 'Pacote comum' if lang == 'br' else 'Commom Pack'
        case 5:
            recompensa = 'Pacote Raro' if lang == 'br' else 'Rare Pack'
        case 6:
            recompensa = 'Pacote Radiante' if lang == 'br' else 'Radiant Pack'
        case 7:
            recompensa = 'Pacote de evento' if lang == 'br' else 'Event Pack'
    return f'{recompensa} x{data[1:]}'

def mark_as_read(mail_id):
    get_mail_controller().mark_as_read(mail_id)

def mark_all_as_read(user_id):
    get_mail_controller().mark_all_as_read(user_id)

def delete_notification(mail_id):
    try:
        get_mail_controller().delete_mail(mail_id)
        return jsonify({
            "success": True,
            "message": "Mensagem marcada como lida.",
            "unread_count": get_unread_count(session['user_id'])
        })

    except Exception as e:
        print(f"Erro ao processar mensagem: {e}")

        return jsonify({
            "success": False,
            "message": "Não foi possível processar a mensagem."
        }), 500

def delete_all_notification():
    try:
        get_mail_controller().delete_mailbox(session['user_id'])
        return jsonify({
            "success": True,
        })

    except Exception as e:
        print(f"Erro ao processar mensagem: {e}")

        return jsonify({
            "success": False,
        }), 500

def get_unread_count(user_id):
    return get_mail_controller().get_unread_count(user_id)