class MailController:
    def __init__(self, repository):
        self.__repository = repository

    def send_mail(self, content):
        try:
            self.__repository.send_mail(content)
            return True
        except Exception as e:
            print(f"Erro ao enviar mensagem: {e}")
            return False

    def get_mail_box(self, user_id):
        try:
            value = self.__repository.get_mail_box(user_id)
            return self.dict_convert_list(value)
        except Exception as e:
            return str(e)

    def get_mail(self, mail_id):
        try:
            value, columns = self.__repository.get_mail(mail_id)
            return dict(zip(columns, value))
        except Exception as e:
            return str(e)

    def mark_as_read(self, mail_id):
        try:
            self.__repository.mark_as_read(mail_id)
        except Exception as e:
            return str(e)

    def mark_all_as_read(self, user_id):
        try:
            self.__repository.mark_all_as_read(user_id)
        except Exception as e:
            return str(e)

    def get_unread_count(self, user_id):
        try:
            unread_mensages = self.__repository.get_unread_count(user_id)
            return unread_mensages
        except Exception as e:
            return str(e)

    def delete_mailbox(self, user_id):
        try:
            self.__repository.delete_mailbox(user_id)
        except Exception as e:
            return str(e)

    def delete_mail(self, mail_id):
        try:
            self.__repository.delete_mail(mail_id)
        except Exception as e:
            return str(e)

    def dict_convert_list(self, value):
        formated = []
        for i in value:
            user = {
                "id": i[7],
                "user_id": i[0],
                "type": i[1],
                "title": i[2],
                "message": i[3],
                "data": i[4],
                "is_read": i[5],
                "created_at": i[6]
            }
            formated.append(user)
        return formated