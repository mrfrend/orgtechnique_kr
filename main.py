from windows.auth import AuthWindow
from PyQt6.QtWidgets import QApplication


if __name__ == '__main__':
    app = QApplication([])
    window = AuthWindow()
    window.show()
    app.exec()