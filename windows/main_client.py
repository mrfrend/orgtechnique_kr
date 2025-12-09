from ui_py.main_client import Ui_MainWindow
from PyQt6.QtWidgets import QMainWindow
from dto.user import User
from windows.client_requests_window import ClientRequestsWindow
from windows.notifications_window import NotificationsWindow
from windows.create_request_dialog import CreateRequestDialog


class MainClientWindow(Ui_MainWindow, QMainWindow):
    def __init__(self, user: User) -> None:
        super().__init__()
        self.setupUi(self)
        self.user = user
        self.setWindowTitle(f"Клиентская система - {user.fio}")

        # Подключаем кнопки
        self.notif_button.clicked.connect(self.show_notifications)
        self.create_button.clicked.connect(self.create_new_request)
        self.browse_button.clicked.connect(self.show_requests)

        # Проверяем новые уведомления
        self.check_notifications()

    def check_notifications(self):
        """Проверка новых уведомлений"""
        from database.db import db
        try:
            notifications = db.get_user_notifications(self.user.user_id, unread_only=True)

            if notifications:
                self.notif_button.setText(f"Уведомления ({len(notifications)})")
                self.notif_button.setStyleSheet("""
                    QPushButton {
                        background-color: #FFEEE0;
                        border: 2px solid red;
                        border-radius: 5px;
                        padding: 5px;
                        font-weight: bold;
                    }
                """)
            else:
                self.notif_button.setText("Уведомления")
                self.notif_button.setStyleSheet("""
                    QPushButton {
                        background-color: #FFEEE0;
                        border: 1px solid #FFD0A6;
                        border-radius: 5px;
                        padding: 5px;
                    }
                """)
        except Exception as e:
            print(f"Ошибка при проверке уведомлений: {e}")
            self.notif_button.setText("Уведомления")

    def show_notifications(self):
        """Показать уведомления"""
        try:
            self.notif_window = NotificationsWindow(self.user)
            self.notif_window.show()
            # Обновляем кнопку после показа окна уведомлений
            self.notif_window.destroyed.connect(self.check_notifications)
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть уведомления: {str(e)}")

    def show_requests(self):
        """Показать заявки - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        try:
            # Закрываем предыдущее окно если открыто
            if hasattr(self, 'requests_window') and self.requests_window:
                try:
                    self.requests_window.close()
                except:
                    pass

            # Создаем новое окно
            self.requests_window = ClientRequestsWindow(self.user)
            self.requests_window.show()

        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть заявки: {str(e)}")
            import traceback
            print(traceback.format_exc())

    def create_new_request(self):
        """Создать новую заявку"""
        try:
            dialog = CreateRequestDialog(self.user)
            if dialog.exec():
                # Заявка создана успешно
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.information(self, "Успех", "Заявка успешно создана!")
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Ошибка", f"Не удалось создать заявку: {str(e)}")