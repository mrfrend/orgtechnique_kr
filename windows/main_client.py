from ui_py.main_client import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow
from dto.user import User


class MainClientWindow(Ui_MainWindow, QMainWindow):
    def __init__(self, user: User) -> None:
        super().__init__()

        self.setupUi(self)
        self.user = user
        self.setWindowTitle("Окно клиента")
