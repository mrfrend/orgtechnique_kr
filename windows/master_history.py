from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QLabel, QMainWindow, QMessageBox, QVBoxLayout

from ui_py.master_history import Ui_MainWindow
from dto.requests import RequestStatusHistory, Request
from dto.user import User
from database.db import db


class MasterHistoryWindow(QMainWindow, Ui_MainWindow):
    closed = pyqtSignal()

    def __init__(self, request: Request, master: User, parent=None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self.request = request
        self.master = master

        self.setWindowTitle(f"История заявки №{request.request_id}")
        self.label_status_changes.setText(
            f"<b>Заявка №{request.request_id}</b><br>"
            f"Текущий статус: {request.request_status}<br>"
            f"Описание: {request.problem_description}"
        )

        self.pushButton_back.clicked.connect(self.close)
        self.load_history()

    def load_history(self) -> None:
        for i in reversed(range(self.verticalLayout_history.count())):
            item = self.verticalLayout_history.takeAt(i)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        try:
            history = db.get_request_history(self.request.request_id)
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить историю: {exc}")
            return

        if not history:
            label = QLabel("История отсутствует")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.verticalLayout_history.addWidget(label)
            return

        for record in history:
            entry = QFrame()
            entry.setFrameShape(QFrame.Shape.StyledPanel)
            entry_layout = QVBoxLayout(entry)
            status_label = QLabel(f"Статус: <b>{record.status}</b>")
            date_label = QLabel(f"Дата изменения: {record.change_date}")
            comment_text = record.comment or "Комментарий отсутствует"
            comment_label = QLabel(f"Комментарий: {comment_text}")
            comment_label.setWordWrap(True)

            entry_layout.addWidget(status_label)
            entry_layout.addWidget(date_label)
            entry_layout.addWidget(comment_label)
            self.verticalLayout_history.addWidget(entry)

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self.closed.emit()
        super().closeEvent(event)
