from psycopg2.extensions import connection

class UserRepository:
    def __init__(self, conn: connection):
        self.__conn = conn
    
    def set_user(self, user):
        cursor = self.__conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO "user"
                (nome, email, senha, language, ultimo_login,
                profile_img, theme, codigo_amizade)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    user["nome"],
                    user["email"],
                    user["senha"],
                    user["lang"],
                    user["ultimo_login"],
                    "logo.png",
                    "default-theme",
                    "000000"
                )
            )
            self.__conn.commit()
            return True

        except Exception:
            self.__conn.rollback()
            raise

        finally:
            cursor.close()

    def get_all_users(self):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            SELECT *
            FROM "user"
            """
        )
        data = cursor.fetchall()
        cursor.close()
        return data
    
    def get_user(self, user_id):
        cursor = self.__conn.cursor()
        try:
            cursor.execute(
                """
                SELECT "id", "nome", "language", "profile_img", "theme","codigo_amizade"
                FROM "user"
                WHERE id = %s
                """,
                (user_id,),
            )
            data = cursor.fetchone()
            if data is None:
                return None
            columns = [col[0] for col in cursor.description]
            cursor.close()
            return dict(zip(columns, data))
        finally:
            cursor.close()
    
    def get_user_battle(self, user_id):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            SELECT "nome", "profile_img"
            FROM "user"
            WHERE id = %s
            """,
            (user_id,),
        )
        data = cursor.fetchone()
        columns = [col[0] for col in cursor.description]
        cursor.close()
        return data, columns
    
    def check_email(self, email):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            SELECT EXISTS (
                SELECT 1 FROM "user" WHERE "email" = %s
            )
            """,
            (email,)
        )
        exists = cursor.fetchone()[0]
        cursor.close()
        return exists
    
    def get_id_by_email(self, user_email):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            SELECT "id"
            FROM "user"
            WHERE email = %s
            """,
            (user_email,),
        )
        data = cursor.fetchone()
        cursor.close()
        return data

    def find_login(self, email):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            SELECT "id", "nome", "email", "senha", "language"
            FROM "user"
            WHERE email = %s
            """,
            (email,),
        )
        data = cursor.fetchone()
        columns = [col[0] for col in cursor.description]
        cursor.close()
        return data, columns
    
    def edit_user(self, id, user):
        cursor = self.__conn.cursor()
        try:
            cursor.execute(
                """
                UPDATE "user"
                SET nome = %s,
                    profile_img = %s,
                    theme = %s
                WHERE id = %s
                """, (
                    user["nome"],
                    user["profile_img"],
                    user["theme"],
                    id
                )
            )
            self.__conn.commit()
            return cursor.rowcount > 0
        
        except Exception:
            self.__conn.rollback()
            raise

        finally:
            cursor.close()

    def set_nome(self, id, nome):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE "user"
            SET nome = %s
            WHERE id = %s
            """,
            (nome, id)
        )
        self.__conn.commit()
        cursor.close()

    def set_lang(self, id, lang):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE "user"
            SET language = %s
            WHERE id = %s
            """,
            (lang, id)
        )
        self.__conn.commit()
        cursor.close()
    
    def set_img(self, id, value):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE "user"
            SET profile_img = %s
            WHERE id = %s
            """,
            (value, id)
        )
        self.__conn.commit()
        cursor.close()

    def set_theme(self, id, value):
            cursor = self.__conn.cursor()
            cursor.execute(
                """
                UPDATE "user"
                SET theme = %s
                WHERE id = %s
                """,
                (value, id)
            )
            self.__conn.commit()
            cursor.close()

    def delete_user(self, id):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            DELETE FROM "user" WHERE id = %s
            """, (id)
        )
        self.__conn.commit()
        cursor.close()