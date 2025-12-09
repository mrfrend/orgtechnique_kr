import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QScrollArea, QTextEdit,
                             QFileDialog, QMessageBox, QFrame)
from PyQt6.QtCore import Qt
from ui_py.application_card import Ui_Frame
from database.db import db
import os
from datetime import datetime


class RequestDetailWindow(QMainWindow):
    def __init__(self, request_id, user):
        super().__init__()
        self.request_id = request_id
        self.user = user

        self.setWindowTitle(f"Заявка №{request_id}")
        self.setMinimumSize(700, 600)
        self.setStyleSheet("background-color: rgb(250, 221, 195);")

        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Инициализация интерфейса"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Карточка с основной информацией
        self.card_frame = QFrame()
        self.card_ui = Ui_Frame()
        self.card_ui.setupUi(self.card_frame)
        layout.addWidget(self.card_frame)

        # Детальная информация
        self.details_label = QLabel()
        self.details_label.setWordWrap(True)
        self.details_label.setStyleSheet("""
            QLabel {
                padding: 10px;
                border: 1px solid #FFD0A6;
                border-radius: 5px;
                background-color: #FFF8F0;
                margin: 5px;
            }
        """)
        layout.addWidget(self.details_label)

        # Раздел "История взаимодействия"
        layout.addWidget(QLabel("<b>История взаимодействия:</b>"))

        self.history_scroll = QScrollArea()
        self.history_widget = QWidget()
        self.history_layout = QVBoxLayout(self.history_widget)
        self.history_scroll.setWidget(self.history_widget)
        self.history_scroll.setWidgetResizable(True)
        self.history_scroll.setMaximumHeight(200)
        layout.addWidget(self.history_scroll)

        # Раздел "Прикрепленные файлы"
        layout.addWidget(QLabel("<b>Прикрепленные файлы:</b>"))

        self.files_scroll = QScrollArea()
        self.files_widget = QWidget()
        self.files_layout = QVBoxLayout(self.files_widget)
        self.files_scroll.setWidget(self.files_widget)
        self.files_scroll.setWidgetResizable(True)
        self.files_scroll.setMaximumHeight(150)
        layout.addWidget(self.files_scroll)

        # Кнопка прикрепления файла
        self.btn_attach = QPushButton("Прикрепить файл")
        self.btn_attach.setStyleSheet("background-color: #FFEEE0; padding: 8px;")
        self.btn_attach.clicked.connect(self.attach_file)
        layout.addWidget(self.btn_attach)

        # Кнопка закрытия
        btn_close = QPushButton("Закрыть")
        btn_close.setStyleSheet("background-color: #FFEEE0; padding: 8px;")
        btn_close.clicked.connect(self.close)
        layout.addWidget(btn_close)

    def load_data(self):
        """Загрузка данных заявки"""
        try:
            request_info = db.get_request_details(self.request_id, self.user.user_id)

            if not request_info:
                QMessageBox.warning(self, "Ошибка", "Заявка не найдена или у вас нет доступа")
                self.close()
                return

            # Заполняем карточку
            self.card_ui.label_.setText(f"<b>Номер заявки:</b> {request_info.get('request_id', 'N/A')}")
            self.card_ui.label_2.setText(f"<b>Дата регистрации:</b> {request_info.get('start_date', 'N/A')}")
            self.card_ui.label_1.setText(f"<b>Статус:</b> {request_info.get('request_status', 'N/A')}")

            # Детальная информация с проверкой полей
            details_parts = []

            if request_info.get('client_name'):
                details_parts.append(f"<b>Клиент:</b> {request_info['client_name']}")

            if request_info.get('client_phone'):
                details_parts.append(f"<b>Телефон:</b> {request_info['client_phone']}")

            if request_info.get('equipment_type') and request_info.get('equipment_model'):
                details_parts.append(
                    f"<b>Оборудование:</b> {request_info['equipment_type']} {request_info['equipment_model']}")

            if request_info.get('problem_description'):
                details_parts.append(f"<b>Описание проблемы:</b> {request_info['problem_description']}")

            extra_details = request_info.get('extra_details')
            details_parts.append(f"<b>Дополнительные детали:</b> {extra_details if extra_details else 'Нет'}")

            details = "<br>".join(details_parts)

            # Проверка оповещения о выполнении
            if request_info.get('has_completion_notification'):
                details += "<br><br><b style='color:green'>✓ Есть оповещение о выполнении заявки</b>"

            self.details_label.setText(details)

            # Загрузка истории взаимодействия
            self.load_history()

            # Загрузка прикрепленных файлов
            self.load_attachments()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные: {str(e)}")
            print(f"Ошибка в load_data: {e}")
            self.close()
    def load_history(self):
        """Загрузка истории взаимодействия"""
        history = db.get_request_history(self.request_id)

        for item in history:
            if item['type'] == 'status_change':
                text = f"""
                <div style='background-color:#E6F7FF; padding:8px; border-radius:5px; margin:2px;'>
                    <b>Изменение статуса</b><br>
                    <b>Новый статус:</b> {item['status']}<br>
                    <b>Изменил:</b> {item['changed_by']}<br>
                    <b>Дата:</b> {item['timestamp']}<br>
                    <b>Комментарий:</b> {item['message'] or 'Нет'}
                </div>
                """
            else:  # comment
                text = f"""
                <div style='background-color:#F0FFF0; padding:8px; border-radius:5px; margin:2px;'>
                    <b>Комментарий</b><br>
                    <b>Автор:</b> {item['author']}<br>
                    <b>Дата:</b> {item['timestamp']}<br>
                    <b>Сообщение:</b> {item['message']}
                </div>
                """

            label = QLabel(text)
            label.setWordWrap(True)
            self.history_layout.addWidget(label)

    def load_attachments(self):
        """Загрузка прикрепленных файлов"""
        attachments = db.get_request_attachments(self.request_id)

        if not attachments:
            label = QLabel("Файлы не прикреплены")
            label.setStyleSheet("color: gray; font-style: italic;")
            self.files_layout.addWidget(label)
            return

        for file in attachments:
            size_mb = file['file_size'] / (1024 * 1024) if file['file_size'] else 0
            text = f"""
            <b>{file['file_name']}</b><br>
            Размер: {size_mb:.2f} MB | Дата: {file['upload_date']}<br>
            Описание: {file['description'] or 'Нет'}
            """

            label = QLabel(text)
            label.setStyleSheet("""
                border: 1px dashed #FFD0A6;
                border-radius: 5px;
                padding: 8px;
                margin: 2px;
                background-color: white;
            """)
            self.files_layout.addWidget(label)

    def attach_file(self):
        """Прикрепление файла к заявке"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите файл", "", "Все файлы (*)"
        )

        if not file_path:
            return

        try:
            # Создаем папку attachments если нет
            if not os.path.exists("attachments"):
                os.makedirs("attachments")

            # Копируем файл в папку attachments
            file_name = os.path.basename(file_path)
            new_path = f"attachments/{self.request_id}_{file_name}"

            import shutil
            shutil.copy2(file_path, new_path)

            # Получаем размер файла
            file_size = os.path.getsize(new_path)

            # Добавляем запись в БД
            db.add_attachment(
                request_id=self.request_id,
                user_id=self.user.user_id,
                file_name=file_name,
                file_path=new_path,
                file_size=file_size,
                description=f"Добавлен пользователем {self.user.fio}"
            )

            QMessageBox.information(self, "Успех", "Файл успешно прикреплен")
            self.load_attachments()  # Обновляем список файлов

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось прикрепить файл: {str(e)}")