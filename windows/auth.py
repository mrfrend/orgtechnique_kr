from ui_py.auth import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow, QMessageBox
from database.db import db
from dto.user import UserType
from windows.admin_main import AdminMainWindow
from windows.main_client import MainClientWindow
from windows.master_main import MasterMainWindow
from windows.operator_main import OperatorMainWindow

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

            user_role = user_info.user_type
            self.main_window = None
            match user_role:
                case UserType.ADMIN:
                    self.main_window = AdminMainWindow(user_info)
                    print("Admin")
                
                case UserType.MASTER:
                    self.main_window = MasterMainWindow(user_info)
                    print("Master")                
                case UserType.ORDERER:
                    self.main_window = MainClientWindow(user_info)
                    print("Orderer")

                case UserType.OPERATOR:
                    self.main_window = OperatorMainWindow(user_info)
                    print("Operator")            
            self.main_window.show()
            self.close()

                    






    
    