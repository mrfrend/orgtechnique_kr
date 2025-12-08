from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame

from ui_py.application_card import Ui_Frame
from dto.requests import Request


class ApplicationCard(QFrame, Ui_Frame):
    clicked = pyqtSignal(object)
    double_clicked = pyqtSignal(object)

    def __init__(self, request: Request, parent=None) -> None:
        super().__init__(parent)
        self.setupUi(self)
        self.request = request
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._selected = False
        self.update_content(request)

    def update_content(self, request: Request) -> None:
        self.request = request
        self.label_.setText(f"Заявка №{request.request_id}")
        self.label_2.setText(f"Создана: {request.created_at}")
        self.label_1.setText(f"Статус: {request.request_status}")
        note = request.extra_details or "Без комментария"
        self.label_note.setText(f"Комментарий: {note}")
        self.set_selected(self._selected)

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.request)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:  # type: ignore[override]
        if event.button() == Qt.MouseButton.LeftButton:
            self.double_clicked.emit(self.request)
        super().mouseDoubleClickEvent(event)

    def set_selected(self, selected: bool) -> None:
        self._selected = selected
        if selected:
            self.setStyleSheet("background-color: rgb(255, 250, 230);")
        else:
            self.setStyleSheet("background-color: rgb(250, 221, 195);")
