class MailController:
    def __init__(self, repository):
        self.__repository = repository

    def send_mail(self, content):
        try:
            self.__repository.send_mail(content)
        except Exception as e:
            return str(e)

    def get_mail_box(self, user_id):
        try:
            value, columns = self.__repository.get_mail_box(user_id)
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