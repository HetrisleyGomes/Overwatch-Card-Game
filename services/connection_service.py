from sql.connection import get_db_connection

from sql.controller.user_controller import UserController
from sql.repositories.user_repository import UserRepository

from sql.controller.user_data_controller import UserDataController
from sql.repositories.user_data_repository import UserDataRepository

from sql.controller.progress_controller import ProgressController
from sql.repositories.progress_repository import ProgressRepository

def get_user_controller():
    conn = get_db_connection()
    if conn is None:
        raise ConnectionError("Erro de conexão.")

    return UserController(UserRepository(conn))

def get_progress_controller():
    conn = get_db_connection()
    if conn is None:
        raise ConnectionError("Erro de conexão.")

    return ProgressController(ProgressRepository(conn))

def get_data_controller():
    conn = get_db_connection()
    if conn is None:
        raise ConnectionError("Erro de conexão.")

    return UserDataController(UserDataRepository(conn))