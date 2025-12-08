from PyQt6.QtWidgets import QDialog, QMessageBox
from PyQt6.QtCore import pyqtSignal

from ui_py.master_request import Ui_Dialog
from dto.requests import Request
from dto.user import User
from dto.parts import Part
from database.db import db


class MasterRequestDialog(QDialog, Ui_Dialog):
    request_created = pyqtSignal()

    def __init__(self, request: Request, master: User, parent=None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self.request = request
        self.master = master
        self.parts: list[Part] = []

        self.spinBox.setMinimum(1)
        self.load_parts()

        self.pushButton_save_3.clicked.connect(self.on_submit)

    def load_parts(self) -> None:
        try:
            self.parts = db.get_parts()
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить список запчастей: {exc}")
            self.close()
            return

        self.comboBox.clear()
        for part in self.parts:
            self.comboBox.addItem(part.part_name, part.part_id)

    def on_submit(self) -> None:
        part_id = self.comboBox.currentData()
        quantity = self.spinBox.value()
        comment = self.textEdit.toPlainText().strip() or None

        if part_id is None:
            QMessageBox.warning(self, "Запрос", "Выберите запчасть из списка.")
            return

        try:
            db.create_request_part(
                request_id=self.request.request_id,
                part_id=part_id,
                quantity=quantity,
                master_id=self.master.user_id,
                comment=comment,
                status="Ожидает запчасти",
            )
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", f"Не удалось отправить запрос: {exc}")
            return

        QMessageBox.information(self, "Успешно", "Запрос на запчасть отправлен.")
        self.request_created.emit()
        self.accept()
