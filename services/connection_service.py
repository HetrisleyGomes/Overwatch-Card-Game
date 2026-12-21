from sql.connection import get_db_connection

from sql.controller.user_controller import UserController
from sql.repositories.user_repository import UserRepository

from sql.controller.user_data_controller import UserDataController
from sql.repositories.user_data_repository import UserDataRepository

from sql.controller.progress_controller import ProgressController
from sql.repositories.progress_repository import ProgressRepository

from sql.controller.mail_controller import MailController
from sql.repositories.mail_repository import MailRepository

def create_conn():
    conn = get_db_connection()
    if conn is None:
        raise ConnectionError("Erro de conexão.")
    return conn

def get_user_controller():
    return UserController(UserRepository(create_conn()))

def get_progress_controller():
    return ProgressController(ProgressRepository(create_conn()))

def get_data_controller():
    return UserDataController(UserDataRepository(create_conn()))

def get_mail_controller():
    return MailController(MailRepository(create_conn()))