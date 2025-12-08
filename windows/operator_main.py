from ui_py.operator_main import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow
from dto.user import User


class OperatorMainWindow(Ui_MainWindow, QMainWindow):
    def __init__(self, user: User) -> None:
        super().__init__()
        self.setupUi(self)
        self.user = user
        self.setWindowTitle("Окно оператора")

