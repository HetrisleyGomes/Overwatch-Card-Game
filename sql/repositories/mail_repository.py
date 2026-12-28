from psycopg2.extensions import connection
from psycopg2.extras import Json

class MailRepository:
    def __init__(self, conn: connection):
        self.__conn = conn

    # Cartas ------------------
    def send_mail(self, content):
        cursor = self.__conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO "user_inbox"
                    (user_id, type, title, message, data)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    content["user_id"],
                    content["type"],
                    content["title"],
                    content["message"],
                    Json(content["data"])
                )
            )

            self.__conn.commit()
        except Exception:
            self.__conn.rollback()
            raise
        finally:
            cursor.close()

    def get_mail_box(self, user_id):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            SELECT user_id, type, title, message, data, is_read, created_at, id
            FROM "user_inbox"
            WHERE user_id = %s

            """, (
                user_id,
            )
        )
        data = cursor.fetchall()
        cursor.close()
        return data

    def get_mail(self, mail_id):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            SELECT user_id, type, title, message, data, is_read, created_at, id
            FROM "user_inbox"
            WHERE id = %s

            """, (
                mail_id,
            )
        )
        data = cursor.fetchone()
        columns = [col[0] for col in cursor.description]
        cursor.close()
        return data, columns

    def mark_as_read(self, mail_id):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE user_inbox 
            SET is_read = %s
            WHERE id = %s
            """,
            (True, mail_id)
        )
        self.__conn.commit()
        cursor.close()

    def mark_all_as_read(self, user_id):
        cursor = self.__conn.cursor()
        cursor.execute(
            """
            UPDATE user_inbox 
            SET is_read = %s
            WHERE user_id = %s
            """,
            (True, user_id)
        )
        self.__conn.commit()
        cursor.close()

    def get_unread_count(self, user_id):
        cursor = self.__conn.cursor()
        cursor.execute("""
            SELECT COUNT(*)
            FROM user_inbox AS u
            WHERE u.is_read = FALSE
            AND u.user_id = %s
        """, (user_id,))

        unread_count = cursor.fetchone()[0]
        return unread_count
    

    def delete_mail(self, mail_id):
        cursor = self.__conn.cursor()
        cursor.execute(
            "DELETE FROM user_inbox WHERE id = %s",
            (mail_id,)
        )
        self.__conn.commit()
        cursor.close()

    def delete_mailbox(self, user_id):
        cursor = self.__conn.cursor()
        cursor.execute(
            "DELETE FROM user_inbox WHERE user_id = %s",
            (user_id,)
        )
        self.__conn.commit()
        cursor.close()
    