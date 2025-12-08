from ui_py.main_client import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow


class MainClientWindow(Ui_MainWindow, QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
