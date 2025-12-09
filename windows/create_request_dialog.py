from PyQt6.QtWidgets import QDialog, QMessageBox
from ui_py.create_request import Ui_Dialog
from database.db import db


class CreateRequestDialog(Ui_Dialog, QDialog):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)
        self.user = user

        self.setWindowTitle(f"Новая заявка - {user.fio}")

        # Загружаем типы оборудования
        self.load_equipment_types()

        # Подключаем сигналы
        self.combo_type.currentIndexChanged.connect(self.on_type_changed)
        self.btn_create.clicked.connect(self.create_request)
        self.btn_cancel.clicked.connect(self.reject)

        # Устанавливаем дефолтные значения
        self.combo_priority.setCurrentText("Средний")

    def load_equipment_types(self):
        """Загрузка типов оборудования"""
        types = db.get_equipment_types()
        self.combo_type.clear()
        for eq_type in types:
            self.combo_type.addItem(eq_type['type_name'], eq_type['type_id'])

        if types:
            self.on_type_changed(0)  # Загружаем модели для первого типа

    def on_type_changed(self, index):
        """При изменении типа оборудования загружаем модели"""
        type_id = self.combo_type.currentData()
        if type_id:
            models = db.get_equipment_models(type_id)
            self.combo_model.clear()
            for model in models:
                self.combo_model.addItem(model['model_name'], model['model_id'])

    def create_request(self):
        """Создание новой заявки"""
        # Получаем данные
        type_id = self.combo_type.currentData()
        model_id = self.combo_model.currentData()
        problem = self.text_problem.toPlainText().strip()
        details = self.text_details.toPlainText().strip()
        priority = self.combo_priority.currentText()

        # Проверяем данные
        if not type_id or not model_id:
            QMessageBox.warning(self, "Ошибка", "Выберите тип и модель оборудования")
            return

        if not problem:
            QMessageBox.warning(self, "Ошибка", "Введите описание проблемы")
            return

        if len(problem) < 10:
            QMessageBox.warning(self, "Ошибка", "Описание проблемы должно быть не менее 10 символов")
            return

        # Создаем заявку
        try:
            request_id = db.create_request(
                client_id=self.user.user_id,
                equipment_type_id=type_id,
                equipment_model_id=model_id,
                problem_description=problem,
                extra_details=details,
                priority=priority
            )

            QMessageBox.information(
                self,
                "Успех",
                f"Заявка №{request_id} успешно создана!\n"
                f"Статус: Новая\n"
                f"Оператор будет связываться с вами."
            )
            self.accept()  # Закрываем диалог с успехом

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось создать заявку: {str(e)}")