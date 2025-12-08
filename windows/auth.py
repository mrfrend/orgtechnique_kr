from ui_py.auth import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow, QMessageBox
from database.db import db

class AuthWindow(Ui_MainWindow, QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
        self.pushButton.clicked.connect(self.on_login)
    
    def on_login(self):
        login = self.login_edit.text()
        password = self.password_edit.text()
        user_info = db.login(login, password)
        if user_info is None:
            QMessageBox.warning(self, "Ошибка авторизации", "Неверный логин или пароль.")
        else:
            QMessageBox.information(self, "Успешная авторизация", "Вы успешно авторизовались.")





    