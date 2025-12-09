from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QScrollArea
from PyQt6.QtCore import Qt
from database.db import db


class NotificationsWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user

        self.setWindowTitle("Уведомления")
        self.setMinimumSize(400, 500)
        self.setStyleSheet("background-color: rgb(250, 221, 195);")

        self.init_ui()
        self.load_notifications()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        self.scroll_area = QScrollArea()
        self.scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_area.setWidget(self.scroll_widget)
        self.scroll_area.setWidgetResizable(True)

        layout.addWidget(self.scroll_area)

        btn_close = QPushButton("Закрыть")
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("background-color: #FFEEE0; padding: 8px;")
        layout.addWidget(btn_close)

    def load_notifications(self):
        """Загрузка уведомлений"""
        notifications = db.get_user_notifications(self.user.user_id)

        if not notifications:
            label = QLabel("Нет уведомлений")
            label.setStyleSheet("color: gray; font-style: italic; padding: 20px;")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.scroll_layout.addWidget(label)
            return

        for notif in notifications:
            bg_color = "#FFF0F0" if not notif.get('is_read', 1) == 0 else "#F0F0F0"
            border_color = "red" if not notif.get('is_read', 1) == 0 else "#CCCCCC"

            text = f"""
            <div style='background-color:{bg_color}; border: 2px solid {border_color}; 
                       border-radius: 8px; padding: 10px; margin: 5px;'>
                <b>{notif['title']}</b><br>
                {notif['message']}<br>
                <small>{notif['created_at']} | Тип: {notif['notification_type']}</small>
            </div>
            """

            label = QLabel(text)
            label.setWordWrap(True)

            # Помечаем как прочитанное при клике
            if not notif.get('is_read', 1) == 0:
                label.mousePressEvent = lambda e, nid=notif['notification_id']: self.mark_as_read(nid)

            self.scroll_layout.addWidget(label)

        self.scroll_layout.addStretch()

    def mark_as_read(self, notification_id):
        """Пометить уведомление как прочитанное"""
        db.mark_notification_read(notification_id)
        self.load_notifications()  # Перезагружаем список

    def closeEvent(self, event):
        """При закрытии обновляем список уведомлений в главном окне"""
        from windows.main_client import MainClientWindow
        event.accept()