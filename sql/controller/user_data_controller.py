class UserDataController:
    def __init__(self, repository):
        self.__repository = repository

    def create_user(self, user):
        try:
            self.__repository.set_user_data(user)
        except Exception as e:
            return str(e)
        
    def get_user_data(self, id):
        try:
            cursor, columns = self.__repository.get_user_data(id)
            data = self.dict_convert(cursor, columns)
            return data
        except Exception as e:
            return str(e)

    def get_points(self, user_id):
        try:
            return self.__repository.get_points(user_id)
        except Exception as e:
            return str(e)

    def edit_user_data(self, user):
        try:
            self.__repository.edit_user_data(user)
            return True
        except Exception as e:
            return str(e)
        
    def change_points(self, id, points):
        try:
            self.__repository.set_points(id, points)
            return True
        except Exception as e:
            return str(e)
        
    def daily_update(self, user):
        try:
            self.__repository.daily_update(user)
            return True
        except Exception as e:
            return str(e)
    
    def delete_user(self, id):
        try:
            self.__repository.delete_user(id)
            return True
        except Exception as e:
            return str(e)
        
    def dict_convert(self, value, columns):
        data = dict(zip(columns, value))
        return data