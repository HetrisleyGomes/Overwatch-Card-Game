class UserController:
    def __init__(self, repository):
        self.__repository = repository

    def create_user(self, user):
        try:
            self.__repository.set_user(user)
            id = self.__repository.get_id_by_email(user['email'])
            return id
        except Exception as e:
            return str(e)
        
    def get_user(self, id):
        try:
            cursor, columns = self.__repository.get_user(id)
            data = self.dict_convert(cursor, columns)
            return data
        except Exception as e:
            return str(e)
        
    def get_users(self):
        try:
            cursor = self.__repository.get_all_users()
            data = self.dict_convert_list(cursor)
            return data
        except Exception as e:
            return str(e)
        
    def check_email(self, email):
        try:
            return self.__repository.check_email(email)
        except Exception as e:
            return str(e)

    def edit_user(self, id, user):
        try:
            self.__repository.edit_user(id, user)
            return True
        except Exception as e:
            return str(e)
        
    def set_nome(self, id, nome):
        try:
            self.__repository.set_nome(id, nome)
            return True
        except Exception as e:
            return str(e)
    
    def set_lang(self, id, lang):
        try:
            self.__repository.set_lang(id, lang)
            return True
        except Exception as e:
            return str(e)
    
    def set_foto(self, id, img):
        try:
            self.__repository.set_img(id, img)
            return True
        except Exception as e:
            return str(e)

    def set_tema(self, id, tema_id):
        try:
            self.__repository.set_theme(id, tema_id)
            return True
        except Exception as e:
            return str(e)

    def delete_user(self, id):
        try:
            self.__repository.delete_user(id)
            return True
        except Exception as e:
            return str(e)
        
    def find_user(self, email):
        try:
            cursor, columns = self.__repository.find_login(email)
            data = self.dict_convert(cursor, columns)
            return data
        except Exception as e:
            return str(e)

    def get_user_battle(self, user_id):
        try:
            cursor, columns = self.__repository.get_user_battle(user_id)
            data = self.dict_convert(cursor, columns)
            return data
        except Exception as e:
            return str(e)
        
    def dict_convert(self, value, columns):
        data = dict(zip(columns, value))
        return data

    def dict_convert_list(self, value):
        formated = []
        for i in value:
            print("AQUI --------------")
            print(i)
            print(value)
            user = {
                "id": i[0],
                "nome": i[1],
                "lang": i[2],
                "profile_img": i[3],
                "theme": i[4],
                "codigo_amizade": i[5],
            }
            formated.append(user)
        return formated