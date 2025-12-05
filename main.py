from sys import argv, exit
from PyQt6.QtWidgets import QApplication, QWidget


if __name__ == '__main__':
    app = QApplication(argv)
    window = QWidget()
    window.show()
    exit(app.exec())