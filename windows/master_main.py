from typing import List, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from ui_py.master_main import Ui_MainWindow
from dto.requests import Request, REQUEST_STATUSES
from dto.user import User
from dto.report import MasterReportFilter
from database.db import db
from windows.components.application_card import ApplicationCard
from windows.master_applic_actions import MasterApplicActionsWindow
from windows.master_request import MasterRequestDialog
from services.reporting.master_report_service import MasterReportService


class MasterMainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, user: User) -> None:
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("Окно мастера")
        self.user = user
        self.requests: List[Request] = []
        self.cards: list[ApplicationCard] = []
        self.actions_dialog: MasterApplicActionsWindow | None = None
        self.request_dialog: MasterRequestDialog | None = None
        self.selected_request: Optional[Request] = None
        self.report_service = MasterReportService()

        self._setup_filter_controls()
        self._setup_scroll_area()
        self.pushButton_save.clicked.connect(self.load_requests)
        self.pushButton_save_2.clicked.connect(self.open_request_dialog)
        self.pushButton_save_3.clicked.connect(self.generate_report)

    def _setup_filter_controls(self) -> None:
        self.filter_layout = QHBoxLayout()
        self.filter_label = QLabel("Фильтр по статусу:")
        self.filter_combo = QComboBox()
        self.filter_combo.addItem("Все статусы", None)
        for status in REQUEST_STATUSES:
            self.filter_combo.addItem(status, status)
        self.filter_button = QPushButton("Применить")
        self.filter_button.clicked.connect(self.load_requests)

        self.filter_layout.addWidget(self.filter_label)
        self.filter_layout.addWidget(self.filter_combo)
        self.filter_layout.addWidget(self.filter_button)
        self.verticalLayout_2.insertLayout(0, self.filter_layout)

    def _setup_scroll_area(self) -> None:
        # контейнер внутри scrollArea управляется вертикальным layout
        if not self.scrollAreaWidgetContents.layout():
            layout = QVBoxLayout(self.scrollAreaWidgetContents)
            layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        else:
            layout = self.scrollAreaWidgetContents.layout()
        self.scroll_layout = layout

    def load_requests(self) -> None:
        status = self.filter_combo.currentData()
        try:
            self.requests = db.get_master_requests(self.user.user_id, status)
        except Exception as exc:
            self._show_error(f"Не удалось загрузить заявки: {exc}")
            return

        self._populate_cards()

    def _populate_cards(self) -> None:
        for i in reversed(range(self.scroll_layout.count())):
            item = self.scroll_layout.takeAt(i)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        self.cards.clear()
        if not self.requests:
            empty_label = QLabel("Заявок не найдено")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.scroll_layout.addWidget(empty_label)
            self.selected_request = None
            return

        for request in self.requests:
            card = ApplicationCard(request, self.scrollAreaWidgetContents)
            card.clicked.connect(self.on_card_clicked)
            card.double_clicked.connect(self.on_card_double_click)
            self.cards.append(card)
            self.scroll_layout.addWidget(card)

    def on_card_clicked(self, request: Request) -> None:
        self.selected_request = request
        for card in self.cards:
            card.set_selected(card.request.request_id == request.request_id)

    def on_card_double_click(self, request: Request) -> None:
        self.actions_dialog = MasterApplicActionsWindow(request, self.user, self)
        self.actions_dialog.status_changed.connect(self.load_requests)
        self.actions_dialog.finished.connect(lambda _: self.load_requests())
        self.actions_dialog.exec()

    def open_request_dialog(self) -> None:
        if not self.selected_request:
            self._show_error("Сначала выберите заявку в списке.")
            return

        self.request_dialog = MasterRequestDialog(self.selected_request, self.user, self)
        self.request_dialog.request_created.connect(self.load_requests)
        self.request_dialog.exec()

    def generate_report(self) -> None:
        filters = MasterReportFilter(status=self.filter_combo.currentData())
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить отчёт мастера",
            "",
            "Excel (*.xlsx);;Все файлы (*)",
        )
        if not file_path:
            return

        try:
            self.report_service.build_report(self.user, filters, file_path)
        except Exception as exc:
            self._show_error(f"Не удалось сформировать отчёт: {exc}")
            return

        QMessageBox.information(self, "Отчёт сформирован", "Отчёт успешно сохранён.")

    def _show_error(self, message: str) -> None:
        QMessageBox.critical(self, "Ошибка", message)
