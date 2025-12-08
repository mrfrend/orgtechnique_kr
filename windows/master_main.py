from ui_py.master_main import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow


class MasterMainWindow(Ui_MainWindow, QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
