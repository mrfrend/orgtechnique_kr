from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QPushButton, QScrollArea, QMessageBox
from PyQt6.QtCore import Qt
from ui_py.client_applics import Ui_MainWindow
from database.db import db
from windows.request_detail_window import RequestDetailWindow


class ClientRequestsWindow(Ui_MainWindow, QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)
        self.user = user

        self.setWindowTitle(f"Мои заявки - {user.fio}")
        self.button_back.clicked.connect(self.close)
        self.create_button.clicked.connect(self.create_new_request)

        # Удаляем старый ScrollBar из UI
        if hasattr(self, 'verticalScrollBar'):
            self.verticalScrollBar.setParent(None)

        self.load_requests()

    def load_requests(self):
        """Загрузка списка заявок"""
        try:
            requests = db.get_user_requests(self.user.user_id)

            # Создаем контейнер для заявок
            container = QWidget()
            layout = QVBoxLayout(container)
            layout.setSpacing(10)

            if not requests:
                label = QLabel("У вас пока нет заявок")
                label.setStyleSheet("color: gray; font-style: italic; padding: 20px;")
                label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(label)
            else:
                for req in requests:
                    btn = QPushButton()
                    btn.setText(self.create_request_button_text(req))
                    btn.setStyleSheet(self.get_button_style(req['request_status']))
                    btn.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn.clicked.connect(lambda checked, r_id=req['request_id']: self.open_request_details(r_id))
                    layout.addWidget(btn)

            layout.addStretch()

            # Создаем ScrollArea
            scroll = QScrollArea()
            scroll.setWidget(container)
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("border: none; background-color: transparent;")

            # Очищаем текущий layout и добавляем ScrollArea
            while self.verticalLayout.count():
                item = self.verticalLayout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

            self.verticalLayout.addWidget(scroll)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить заявки: {str(e)}")
            import traceback
            print(traceback.format_exc())

    def create_request_button_text(self, request):
        """Создание текста для кнопки заявки"""
        status_colors = {
            'Новая': '#FFA500',  # оранжевый
            'В обработке': '#0000FF',  # синий
            'В процессе ремонта': '#800080',  # фиолетовый
            'Ожидает запчасти': '#FF0000',  # красный
            'Готова к выдаче': '#008000',  # зеленый
            'Выполнена': '#006400',  # темно-зеленый
            'Отменена': '#808080'  # серый
        }

        color = status_colors.get(request['request_status'], '#000000')
        status_text = request['request_status']

        # Простой текст без HTML тегов
        return f"""Заявка №{request['request_id']}
    Дата: {request['start_date']}
    Оборудование: {request['type_name']} {request['model_name']}
    Проблема: {request['problem_description'][:100]}...
    Статус: {status_text}"""

    def get_button_style(self, status):
        """Стиль кнопки в зависимости от статуса"""
        base_style = """
        QPushButton {
            background-color: #FFEEE0;
            border: 2px solid #FFD0A6;
            border-radius: 8px;
            padding: 15px;
            text-align: left;
            margin: 5px;
            font-size: 12px;
        }
        QPushButton:hover {
            background-color: #FFE4CC;
            border: 2px solid #FFB366;
        }
        QPushButton:pressed {
            background-color: #FFD8B2;
        }
        """
        return base_style

    def open_request_details(self, request_id):
        """Открыть детали заявки"""
        try:
            self.detail_window = RequestDetailWindow(request_id, self.user)
            self.detail_window.show()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть заявку: {str(e)}")

    def create_new_request(self):
        """Создать новую заявку"""
        from windows.create_request_dialog import CreateRequestDialog
        dialog = CreateRequestDialog(self.user)
        if dialog.exec():
            # Перезагружаем список заявок после создания новой
            self.load_requests()