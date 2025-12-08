from ui_py.operator_main import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow
from dto.user import User


class OperatorMainWindow(Ui_MainWindow, QMainWindow):
    def __init__(self, user: User) -> None:
        super().__init__()
        self.setWindowTitle("Окно оператора")
        self.setupUi(self)
        self.user = user    

