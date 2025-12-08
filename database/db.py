import sqlite3
from utils.security import Security
from dto.user import User

class Database:
    def __init__(self):
        self.connection = sqlite3.connect("orgtech.db")
        self.connection.row_factory = sqlite3.Row

    def login(self, login: str, password: str):
        cur = self.connection.cursor()
        cur.execute("SELECT * from users WHERE login = ? AND password_hash = ?", (login, Security.hash_password(password)))
        result = cur.fetchone()
        if result:
            user = User(**result)
            return user
        return None

db = Database()
        

