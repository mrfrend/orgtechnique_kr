from pathlib import Path

from PyQt6.QtWidgets import QDialog, QFileDialog, QMessageBox
from PyQt6.QtCore import pyqtSignal

from ui_py.dialog_select_file import Ui_Dialog


class DialogSelectFile(QDialog, Ui_Dialog):
    file_selected = pyqtSignal(Path)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self.selected_path: Path | None = None
        self.select_button.clicked.connect(self.choose_file)
        self.save_button.clicked.connect(self.accept_selection)

    def choose_file(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Выбрать файл")
        if file_path:
            self.selected_path = Path(file_path)
            self.lineEdit_path.setText(file_path)

    def accept_selection(self) -> None:
        if not self.selected_path:
            QMessageBox.warning(self, "Файл не выбран", "Пожалуйста, выберите файл.")
            return
        self.file_selected.emit(self.selected_path)
        self.accept()
