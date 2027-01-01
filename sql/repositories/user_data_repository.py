from psycopg2.extensions import connection

class UserDataRepository:
    def __init__(self, conn: connection):
        self.__conn = conn
    
    def set_user_data(self, user):
        cursor = self.__conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO "user_data"
                    (user_id, pontos, impetos, xp, nivel, ultimo_login, streak, packs_diarios_abertos, contador_packs_comuns, packs_comprados_comum, packs_comprados_raro, packs_comprados_radiante, has_already_get_daily_bonus, packs_evento, bloqueio_ofensiva)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                    user["user_id"],
                    150,
                    0,
                    0,
                    1,
                    user["ultimo_login"],
                    1,
                    2,
                    4,
                    0,
                    0,
                    0,
                    False,
                    user["packs_evento"],
                    0
                )
            )
            self.__conn.commit()
            return True
        except Exception:
            self.__conn.rollback()
            raise

        finally:
            cursor.close()
    
    def get_user_data(self, user_id):
        cursor = self.__conn.cursor()
        try:
            cursor.execute(
                """
                SELECT "user_data", "pontos", "impetos", "xp", "nivel", "ultimo_login", "streak", "packs_diarios_abertos", "contador_packs_comuns", "packs_comprados_comum", "packs_comprados_raro", "packs_comprados_radiante", "has_already_get_daily_bonus", "packs_evento", "bloqueio_ofensiva"
                FROM "user_data"
                WHERE user_id = %s
                """,
                (user_id,),
            )
            data = cursor.fetchone()
            if data is None:
                return None
            columns = [col[0] for col in cursor.description]
            return dict(zip(columns, data))
        finally:
            cursor.close()
    
    def edit_user_data(self, user):
        cursor = self.__conn.cursor()
        try:
            cursor.execute(
                """
                UPDATE "user_data"
                SET 
                pontos = %s,
                impetos = %s,
                xp = %s,
                nivel = %s,
                ultimo_login = %s,
                streak = %s,
                packs_diarios_abertos = %s,
                contador_packs_comuns = %s,
                packs_comprados_comum = %s,
                packs_comprados_raro = %s,
                packs_comprados_radiante = %s,
                has_already_get_daily_bonus = %s,
                packs_evento = %s,
                bloqueio_ofensiva = %s
                WHERE user_id = %s
                """, (
                    user["pontos"],
                    user["impetos"],
                    user["xp"],
                    user["nivel"],
                    user["ultimo_login"],
                    user["streak"],
                    user["packs_diarios_abertos"],
                    user["contador_packs_comuns"],
                    user["packs_comprados_comum"],
                    user["packs_comprados_raro"],
                    user["packs_comprados_radiante"],
                    user["has_already_get_daily_bonus"],
                    user["packs_evento"],
                    user["bloqueio_ofensiva"],
                    user['user_id']
                )
            )
            self.__conn.commit()
            return cursor.rowcount > 0
        except Exception:
            self.__conn.rollback()
            raise

        finally:
            cursor.close()

    def daily_update(self, user):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE "user_data"
            SET
            pontos = %s,
            ultimo_login = %s,
            streak = %s,
            packs_diarios_abertos = %s,
            packs_comprados_comum = %s,
            packs_comprados_raro = %s,
            has_already_get_daily_bonus = %s,
            packs_evento = %s,
            bloqueio_ofensiva = %s
            WHERE user_id = %s
            """, (
                user["pontos"] ,
                user["ultimo_login"],
                user["streak"],
                user["packs_diarios_abertos"],
                user["packs_comprados_comum"],
                user["packs_comprados_raro"],
                user["has_already_get_daily_bonus"],
                user["packs_evento"],
                user["bloqueio_ofensiva"],
                user['user_id']
            )
        )
        self.__conn.commit()
        cursor.close()
    
    def set_points(self, id, valor):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE "user_data"
            SET pontos = %s
            WHERE user_id = %s
            """,
            (valor, id)
        )
        self.__conn.commit()
        cursor.close()
    
    def set_contador_packs(self, id, valor):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE "user_data"
            SET contador_packs_comuns = %s
            WHERE user_id = %s
            """,
            (valor, id)
        )
        self.__conn.commit()
        cursor.close()

    def set_bonus_diario(self, id, valor):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE "user_data"
            SET has_already_get_daily_bonus = %s
            WHERE user_id = %s
            """,
            (valor, id)
        )
        self.__conn.commit()
        cursor.close()

    def get_points(self, user_id):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            SELECT "pontos"
            FROM "user_data"
            WHERE user_id = %s
            """,
            (user_id,),
        )
        data = cursor.fetchone()
        return data[0]