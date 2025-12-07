-- Включение поддержки внешних ключей
PRAGMA foreign_keys = ON;

-- Удаление существующих таблиц
DROP TABLE IF EXISTS user_logs;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS work_reports;
DROP TABLE IF EXISTS request_parts;
DROP TABLE IF EXISTS parts;
DROP TABLE IF EXISTS attachments;
DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS request_status_history;
DROP TABLE IF EXISTS requests;
DROP TABLE IF EXISTS equipment_models;
DROP TABLE IF EXISTS equipment_types;
DROP TABLE IF EXISTS users;

-- 1. Таблица пользователей
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    phone TEXT NOT NULL,
    login TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    user_type TEXT NOT NULL CHECK(user_type IN ('Администратор', 'Мастер', 'Оператор', 'Заказчик')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1
);

-- 2. Таблица типов оргтехники
CREATE TABLE equipment_types (
    type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT NOT NULL UNIQUE,
    description TEXT
);

-- 3. Таблица моделей оргтехники
CREATE TABLE equipment_models (
    model_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_id INTEGER NOT NULL,
    model_name TEXT NOT NULL,
    manufacturer TEXT,
    FOREIGN KEY (type_id) REFERENCES equipment_types(type_id) ON DELETE CASCADE
);

-- 4. Таблица заявок (основная)
CREATE TABLE requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL,
    operator_id INTEGER,
    master_id INTEGER,
    equipment_type_id INTEGER NOT NULL,
    equipment_model_id INTEGER NOT NULL,
    problem_description TEXT NOT NULL,
    extra_details TEXT,
    request_status TEXT NOT NULL DEFAULT 'Новая'
        CHECK(request_status IN ('Новая', 'В обработке', 'В процессе ремонта',
                                'Ожидает запчасти', 'Готова к выдаче', 'Выполнена', 'Отменена')),
    priority TEXT DEFAULT 'Средний'
        CHECK(priority IN ('Низкий', 'Средний', 'Высокий', 'Критический')),
    start_date DATE NOT NULL DEFAULT CURRENT_DATE,
    completion_date DATE,
    completion_time INTEGER,
    work_description TEXT,  -- Описание выполненной работы (вместо отдельной таблицы)
    parts_used_summary TEXT,  -- Сводка по использованным запчастям
    hours_spent DECIMAL(5,2),
    total_cost DECIMAL(10,2),
    is_duplicate BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (operator_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (master_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (equipment_type_id) REFERENCES equipment_types(type_id) ON DELETE RESTRICT,
    FOREIGN KEY (equipment_model_id) REFERENCES equipment_models(model_id) ON DELETE RESTRICT
);

-- 5. История изменений статусов заявок
CREATE TABLE request_status_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL,
    status TEXT NOT NULL,
    changed_by INTEGER NOT NULL,
    change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    comment TEXT,
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (changed_by) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 6. Таблица комментариев
CREATE TABLE comments (
    comment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    is_internal BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 7. Таблица прикрепленных файлов
CREATE TABLE attachments (
    attachment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    file_name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER,
    mime_type TEXT,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT,
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 8. Таблица запчастей
CREATE TABLE parts (
    part_id INTEGER PRIMARY KEY AUTOINCREMENT,
    part_name TEXT NOT NULL,
    part_number TEXT UNIQUE,
    manufacturer TEXT,
    price DECIMAL(10,2),
    quantity_in_stock INTEGER DEFAULT 0,
    min_quantity INTEGER DEFAULT 5,
    unit TEXT DEFAULT 'шт.'
);

-- 9. Таблица заказанных запчастей для заявок
CREATE TABLE request_parts (
    request_part_id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL,
    part_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    ordered_date DATE,
    received_date DATE,
    status TEXT DEFAULT 'Требуется'
        CHECK(status IN ('Требуется', 'Заказано', 'Доставлено', 'Установлено')),
    FOREIGN KEY (request_id) REFERENCES requests(request_id) ON DELETE CASCADE,
    FOREIGN KEY (part_id) REFERENCES parts(part_id) ON DELETE CASCADE
);

-- 10. Таблица уведомлений
CREATE TABLE notifications (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    notification_type TEXT NOT NULL
        CHECK(notification_type IN ('Новая заявка', 'Статус изменен',
                                   'Новый комментарий', 'Запчасти прибыли',
                                   'Заявка завершена', 'Системное')),
    is_read BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    related_request_id INTEGER,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (related_request_id) REFERENCES requests(request_id) ON DELETE SET NULL
);

-- 11. Таблица логов действий пользователей
CREATE TABLE user_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    details TEXT,
    ip_address TEXT,
    log_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- =============================================
-- ВСТАВКА ТЕСТОВЫХ ДАННЫХ
-- =============================================

-- 1. Добавление типов оборудования
INSERT INTO equipment_types (type_name, description) VALUES
('Компьютер', 'Стационарный компьютер'),
('Ноутбук', 'Портативный компьютер'),
('Принтер', 'Печатающее устройство'),
('Монитор', 'Дисплей'),
('Сканер', 'Устройство сканирования'),
('МФУ', 'Многофункциональное устройство'),
('Роутер', 'Сетевое оборудование'),
('ИБП', 'Источник бесперебойного питания');

-- 2. Добавление моделей оборудования
INSERT INTO equipment_models (type_id, model_name, manufacturer) VALUES
(1, 'DEXP Aquilon O286', 'DEXP'),
(1, 'DEXP Atlas H388', 'DEXP'),
(1, 'HP ProDesk 400 G6', 'HP'),
(2, 'MSI GF76 Katana 11UC-879XRU черный', 'MSI'),
(2, 'MSI Modern 15 B12M-211RU черный', 'MSI'),
(2, 'Lenovo IdeaPad 3', 'Lenovo'),
(3, 'HP LaserJet Pro M404dn', 'HP'),
(3, 'Canon PIXMA G1411', 'Canon'),
(3, 'Epson L805', 'Epson'),
(4, 'Samsung S24R350', 'Samsung'),
(4, 'Acer Nitro VG240Y', 'Acer'),
(5, 'Canon CanoScan LiDE 400', 'Canon');

-- 3. Добавление пользователей (пароли захешированы как 'pass123')
INSERT INTO users (fio, phone, login, password_hash, user_type) VALUES
('Носов Иван Михайлович', '89210563128', 'login1', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Мастер'),
('Ильин Александр Андреевич', '89535078985', 'login2', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Мастер'),
('Никифоров Иван Дмитриевич', '89210673849', 'login3', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Мастер'),
('Елисеев Артём Леонидович', '89990563748', 'login4', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Оператор'),
('Титов Сергей Кириллович', '89994563847', 'login5', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Оператор'),
('Григорьев Семён Викторович', '89219567849', 'login11', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Заказчик'),
('Сорокин Дмитрий Ильич', '89219567841', 'login12', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Заказчик'),
('Белоусов Егор Ярославович', '89219567842', 'login13', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Заказчик'),
('Суслов Михаил Александрович', '89219567843', 'login14', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Заказчик'),
('Васильев Вячеслав Александрович', '89219567844', 'login15', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Мастер'),
('Администратор Системы', '88002000600', 'admin', 'e6c3da5b206634d7f3f3586d747ffdb36b5c675757b380c6a5fe5c570c714349', 'Администратор');

INSERT INTO requests (
    client_id, operator_id, master_id,
    equipment_type_id, equipment_model_id,
    problem_description, extra_details,
    request_status, priority, start_date,
    completion_date
) VALUES
(6, 4, 2, 1, 1, 'Перестал работать', 'Системный блок не реагирует на кнопку включения', 'В процессе ремонта', 'Высокий', '2023-06-06', NULL),
(7, 5, 3, 1, 2, 'Перестал работать', 'Нет изображения на мониторе, системник пищит', 'В процессе ремонта', 'Средний', '2023-05-05', NULL),
(8, 4, 3, 2, 4, 'Выключается', 'Ноутбук выключается при нагрузке через 10-15 минут', 'Готова к выдаче', 'Низкий', '2022-07-07', '2023-01-01'),
(9, 5, NULL, 2, 5, 'Выключается', 'Ноутбук самопроизвольно выключается', 'Новая', 'Средний', '2023-08-02', NULL),
(10, 4, NULL, 3, 7, 'Перестала включаться', 'Принтер не реагирует на кнопку питания', 'Новая', 'Высокий', '2023-08-02', NULL),
(6, 5, 11, 4, 10, 'Мерцает экран', 'Монитор мерцает при яркости выше 50%', 'В обработке', 'Критический', '2023-09-10', NULL),
(7, 4, 2, 3, 8, 'Бумага зажевывается', 'При печати заминает бумагу, оставляет полосы', 'Ожидает запчасти', 'Средний', '2023-09-05', NULL);

-- 5. Добавление комментариев
INSERT INTO comments (request_id, user_id, message, is_internal) VALUES
(1, 2, 'Интересно... Проверю блок питания и материнскую плату.', 0),
(1, 6, 'Спасибо! Буду ждать обратной связи.', 0),
(2, 3, 'Будем разбираться! Скорее всего проблема с видеокартой.', 0),
(3, 3, 'Сделаем всё на высшем уровне! Замена термопасты и чистка от пыли.', 0),
(4, 5, 'Нужно провести диагностику. Заберу технику завтра.', 1),
(5, 4, 'Клиент сказал, что был скачок напряжения.', 1),
(6, 11, 'Возможно проблема с матрицей. Нужна замена.', 0),
(7, 2, 'Заказал ролик протяжки бумаги. Ждем доставку.', 1);

-- 6. Добавление запчастей
INSERT INTO parts (part_name, part_number, manufacturer, price, quantity_in_stock, min_quantity, unit) VALUES
('Картридж для принтера HP', 'HP-CE505A', 'HP', 2500.00, 10, 5, 'шт.'),
('Матрица ноутбука 15.6"', 'LCD-156-01', 'LG', 4500.00, 3, 2, 'шт.'),
('Оперативная память DDR4 8GB', 'RAM-DDR4-8G', 'Kingston', 3200.00, 15, 10, 'шт.'),
('Жесткий диск 1TB', 'HDD-1TB-01', 'Seagate', 4200.00, 8, 5, 'шт.'),
('SSD накопитель 512GB', 'SSD-512G-01', 'Samsung', 5500.00, 12, 8, 'шт.'),
('Блок питания 500W', 'PSU-500W-01', 'Corsair', 3800.00, 6, 3, 'шт.'),
('Клавиатура для ноутбука', 'KB-MS-01', 'Microsoft', 1800.00, 7, 4, 'шт.'),
('Ролик протяжки бумаги', 'RP-CAN-01', 'Canon', 1200.00, 2, 5, 'шт.'),
('Видеокарта GTX 1650', 'GPU-GTX1650', 'NVIDIA', 18500.00, 4, 2, 'шт.'),
('Материнская плата LGA1200', 'MB-LGA1200', 'ASUS', 8900.00, 5, 3, 'шт.');

-- 7. Добавление запчастей к заявкам
INSERT INTO request_parts (request_id, part_id, quantity, status) VALUES
(7, 8, 1, 'Заказано'),
(1, 10, 1, 'Требуется'),
(2, 9, 1, 'Доставлено'),
(6, 2, 1, 'Требуется'),
(3, 3, 1, 'Установлено'),
(3, 5, 1, 'Установлено');

-- 8. Добавление истории статусов
INSERT INTO request_status_history (request_id, status, changed_by, comment) VALUES
(1, 'Новая', 4, 'Заявка зарегистрирована оператором'),
(1, 'В обработке', 4, 'Назначен мастер'),
(1, 'В процессе ремонта', 2, 'Начал диагностику'),
(2, 'Новая', 5, 'Заявка принята'),
(2, 'В обработке', 5, 'Передано мастеру'),
(2, 'В процессе ремонта', 3, 'Обнаружена проблема с видеокартой'),
(3, 'Новая', 4, 'Регистрация заявки'),
(3, 'В процессе ремонта', 3, 'Выполняется чистка и замена термопасты'),
(3, 'Готова к выдаче', 3, 'Ремонт завершен, можно забирать');

-- 9. Добавление уведомлений
INSERT INTO notifications (user_id, title, message, notification_type, related_request_id) VALUES
(6, 'Новый комментарий', 'Мастер оставил комментарий к вашей заявке', 'Новый комментарий', 1),
(7, 'Статус изменен', 'Статус вашей заявки изменен на "В процессе ремонта"', 'Статус изменен', 2),
(2, 'Новая заявка', 'Вам назначена новая заявка №1', 'Новая заявка', 1),
(3, 'Новая заявка', 'Вам назначена новая заявка №2', 'Новая заявка', 2),
(11, 'Новая заявка', 'Вам назначена новая заявка №6', 'Новая заявка', 6);

-- 10. Добавление логов
INSERT INTO user_logs (user_id, action, details) VALUES
(4, 'LOGIN', 'Пользователь выполнил вход в систему'),
(4, 'CREATE_REQUEST', 'Создана заявка №1'),
(5, 'CREATE_REQUEST', 'Создана заявка №2'),
(2, 'UPDATE_STATUS', 'Изменен статус заявки №1 на "В процессе ремонта"'),
(3, 'ADD_COMMENT', 'Добавлен комментарий к заявке №2'),
(3, 'COMPLETE_REQUEST', 'Завершена заявка №3 с описанием работы');



