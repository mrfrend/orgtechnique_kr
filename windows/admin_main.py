from ui_py.admin_main import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow
from dto.user import User


class AdminMainWindow(Ui_MainWindow, QMainWindow):
    def __init__(self, user: User) -> None:
        super().__init__()
        self.setupUi(self)
        self.user = user
        self.setWindowTitle("Окно администратора")
