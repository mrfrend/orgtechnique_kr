from pathlib import Path
import mimetypes

from PyQt6.QtWidgets import QDialog, QMessageBox
from PyQt6.QtCore import pyqtSignal

from ui_py.master_applic_actions import Ui_Dialog
from dto.requests import Request, REQUEST_STATUSES
from dto.user import User
from database.db import db
from windows.master_history import MasterHistoryWindow
from windows.dialog_select_file import DialogSelectFile


class MasterApplicActionsWindow(QDialog, Ui_Dialog):
    status_changed = pyqtSignal()
    history_closed = pyqtSignal()

    def __init__(self, request: Request, master: User, parent=None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self.request = request
        self.master = master

        self.comboBox_status.addItems(REQUEST_STATUSES)
        idx = self.comboBox_status.findText(request.request_status)
        if idx >= 0:
            self.comboBox_status.setCurrentIndex(idx)

        self.pushButton_save_status.clicked.connect(self.on_save_status)
        self.pushButton_history.clicked.connect(self.on_open_history)
        self.pushButton_pin_file.clicked.connect(self.on_attach_file)

        self.history_window: MasterHistoryWindow | None = None
        self.file_dialog: DialogSelectFile | None = None

    def on_save_status(self) -> None:
        new_status = self.comboBox_status.currentText()
        if new_status == self.request.request_status:
            QMessageBox.information(self, "Изменение статуса", "Статус не изменился.")
            return

        try:
            db.update_request_status(self.request.request_id, new_status, self.master.user_id)
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", f"Не удалось обновить статус: {exc}")
            return

        self.request.request_status = new_status
        QMessageBox.information(self, "Успешно", "Статус заявки обновлён.")
        self.status_changed.emit()
        self.accept()

    def on_open_history(self) -> None:
        if self.history_window:
            self.history_window.close()
        self.history_window = MasterHistoryWindow(self.request, self.master, self)
        self.history_window.closed.connect(self.on_history_closed)
        self.history_window.show()

    def on_history_closed(self) -> None:
        self.history_window = None
        self.history_closed.emit()

    def on_attach_file(self) -> None:
        self.file_dialog = DialogSelectFile(self)
        self.file_dialog.file_selected.connect(self._save_attachment)
        self.file_dialog.exec()

    def _save_attachment(self, file_path: Path) -> None:
        try:
            file_data = file_path.read_bytes()
            mime_type, _ = mimetypes.guess_type(str(file_path))
            file_size = file_path.stat().st_size
            db.add_attachment(
                request_id=self.request.request_id,
                user_id=self.master.user_id,
                file_name=file_path.name,
                mime_type=mime_type,
                file_size=file_size,
                file_data=file_data,
            )
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", f"Не удалось прикрепить файл: {exc}")
            return

        QMessageBox.information(self, "Файл прикреплён", "Файл успешно сохранён в заявке.")

    def closeEvent(self, event) -> None:  # type: ignore[override]
        if self.history_window:
            self.history_window.close()
        super().closeEvent(event)