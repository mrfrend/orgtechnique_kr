import sqlite3

from utils.security import Security
from dto.user import User
from dto.requests import Request, RequestStatusHistory, REQUEST_STATUSES
from dto.parts import Part
from dto.report import (
    MasterReportFilter,
    MasterReportRow,
    HistoryReportRow,
    PartUsageRow,
)

from typing import Optional, Dict, Any

class Database:
    def __init__(self):
        self.connection = sqlite3.connect("orgtech.db")
        self.connection.row_factory = sqlite3.Row

    def login(self, login: str, password: str):
        cur = self.connection.cursor()
        cur.execute("SELECT * from users WHERE login = ? AND password_hash = ?", (login, Security.hash_password(password)))
        result = cur.fetchone()
        if result:
            user = User(**result)
            return user
        return None

    def get_master_requests(self, master_id: int, status: str | None = None) -> list[Request]:
        query = """
            SELECT
                request_id,
                client_id,
                operator_id,
                master_id,
                equipment_type_id,
                equipment_model_id,
                problem_description,
                extra_details,
                request_status,
                priority,
                start_date,
                completion_date,
                completion_time,
                is_duplicate,
                created_at
            FROM requests
            WHERE master_id = ?
        """
        params: list[object] = [master_id]
        if status and status in REQUEST_STATUSES:
            query += " AND request_status = ?"
            params.append(status)

        query += " ORDER BY created_at DESC"

        cur = self.connection.cursor()
        cur.execute(query, params)
        rows = cur.fetchall()
        return [Request(**dict(row)) for row in rows]

    def update_request_status(self, request_id: int, new_status: str, changed_by: int, comment: str | None = None) -> None:
        if new_status not in REQUEST_STATUSES:
            raise ValueError("Недопустимый статус заявки")

        cur = self.connection.cursor()
        cur.execute(
            "UPDATE requests SET request_status = ? WHERE request_id = ?",
            (new_status, request_id),
        )

        cur.execute(
            """
            INSERT INTO request_status_history (request_id, status, changed_by, comment)
            VALUES (?, ?, ?, ?)
            """,
            (request_id, new_status, changed_by, comment),
        )
        self.connection.commit()

    def get_request_history(self, request_id: int) -> list[RequestStatusHistory]:
        cur = self.connection.cursor()
        cur.execute(
            """
            SELECT history_id, request_id, status, changed_by, change_date, comment
            FROM request_status_history
            WHERE request_id = ?
            ORDER BY change_date DESC
            """,
            (request_id,),
        )
        return [RequestStatusHistory(**dict(row)) for row in cur.fetchall()]

    def get_parts(self) -> list[Part]:
        cur = self.connection.cursor()
        cur.execute("SELECT part_id, part_name FROM parts ORDER BY part_name")
        return [Part(**dict(row)) for row in cur.fetchall()]

    def create_request_part(
        self,
        request_id: int,
        part_id: int,
        quantity: int,
        master_id: int,
        comment: str | None,
        status: str,
    ) -> None:
        cur = self.connection.cursor()
        cur.execute(
            """
            INSERT INTO request_parts (request_id, part_id, quantity)
            VALUES (?, ?, ?)
            """,
            (request_id, part_id, quantity),
        )
        cur.execute(
            """
            INSERT INTO request_status_history (request_id, status, changed_by, comment)
            VALUES (?, ?, ?, ?)
            """,
            (request_id, status, master_id, comment),
        )
        self.connection.commit()

    def get_master_requests_for_report(
        self, master_id: int, filters: MasterReportFilter
    ) -> list[MasterReportRow]:
        query = """
            SELECT
                r.request_id,
                u.fio AS client_fio,
                et.type_name AS equipment_type,
                em.model_name AS equipment_model,
                r.request_status AS status,
                r.start_date,
                r.completion_date,
                r.problem_description,
                r.extra_details,
                r.priority,
                r.completion_time
            FROM requests r
            LEFT JOIN users u ON u.user_id = r.client_id
            LEFT JOIN equipment_types et ON et.type_id = r.equipment_type_id
            LEFT JOIN equipment_models em ON em.model_id = r.equipment_model_id
            WHERE r.master_id = ?
        """
        params: list[object] = [master_id]
        if filters.status:
            query += " AND r.request_status = ?"
            params.append(filters.status)

        query += " ORDER BY r.start_date DESC"

        cur = self.connection.cursor()
        cur.execute(query, params)
        rows = cur.fetchall()
        return [MasterReportRow(**dict(row)) for row in rows]

    def get_request_history_bulk(
        self, request_ids: list[int]
    ) -> dict[int, list[HistoryReportRow]]:
        if not request_ids:
            return {}

        placeholders = ",".join("?" for _ in request_ids)
        query = f"""
            SELECT
                h.history_id,
                h.request_id,
                h.status,
                h.change_date,
                h.comment,
                COALESCE(u.fio, 'Неизвестно') AS changed_by_name
            FROM request_status_history h
            LEFT JOIN users u ON u.user_id = h.changed_by
            WHERE h.request_id IN ({placeholders})
            ORDER BY h.change_date DESC
        """
        cur = self.connection.cursor()
        cur.execute(query, request_ids)
        result: dict[int, list[HistoryReportRow]] = {}
        for row in cur.fetchall():
            history_row = HistoryReportRow(**dict(row))
            result.setdefault(history_row.request_id, []).append(history_row)
        return result

    def get_request_parts_bulk(
        self, request_ids: list[int]
    ) -> dict[int, list[PartUsageRow]]:
        if not request_ids:
            return {}

        placeholders = ",".join("?" for _ in request_ids)
        query = f"""
            SELECT
                rp.request_id,
                p.part_name,
                rp.quantity,
                rp.status
            FROM request_parts rp
            JOIN parts p ON p.part_id = rp.part_id
            WHERE rp.request_id IN ({placeholders})
        """
        cur = self.connection.cursor()
        cur.execute(query, request_ids)
        result: dict[int, list[PartUsageRow]] = {}
        for row in cur.fetchall():
            usage_row = PartUsageRow(**dict(row))
            result.setdefault(usage_row.request_id, []).append(usage_row)
        return result

    def add_attachment(
        self,
        request_id: int,
        user_id: int,
        file_name: str,
        mime_type: str | None,
        file_size: int,
        file_data: bytes,
        description: str | None = None,
    ) -> None:
        cur = self.connection.cursor()
        cur.execute(
            """
            INSERT INTO attachments (request_id, user_id, file_name, mime_type, file_size, file_data, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (request_id, user_id, file_name, mime_type, file_size, file_data, description),
        )
        self.connection.commit()

    def get_equipment_types(self):
        """Получить все типы оборудования"""
        cur = self.connection.cursor()
        cur.execute("SELECT type_id, type_name FROM equipment_types ORDER BY type_name")
        return [dict(row) for row in cur.fetchall()]

    def get_equipment_models(self, type_id=None):
        """Получить модели оборудования"""
        cur = self.connection.cursor()
        if type_id:
            cur.execute("""
                SELECT model_id, model_name 
                FROM equipment_models 
                WHERE type_id = ? 
                ORDER BY model_name
            """, (type_id,))
        else:
            cur.execute("SELECT model_id, model_name FROM equipment_models ORDER BY model_name")
        return [dict(row) for row in cur.fetchall()]

    def create_request(self, client_id: int, equipment_type_id: int,
                       equipment_model_id: int, problem_description: str,
                       extra_details: str = "", priority: str = "Средний") -> int:
        """Создать новую заявку"""
        cur = self.connection.cursor()

        # Находим свободного оператора
        cur.execute("""
            SELECT user_id FROM users 
            WHERE user_type = 'Оператор' AND is_active = 1 
            LIMIT 1
        """)
        operator = cur.fetchone()
        operator_id = operator['user_id'] if operator else None

        # Вставляем заявку
        cur.execute("""
            INSERT INTO requests 
            (client_id, operator_id, equipment_type_id, equipment_model_id, 
             problem_description, extra_details, priority, request_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Новая')
        """, (client_id, operator_id, equipment_type_id, equipment_model_id,
              problem_description, extra_details, priority))

        request_id = cur.lastrowid

        # Добавляем запись в историю статусов
        if operator_id:
            cur.execute("""
                INSERT INTO request_status_history 
                (request_id, status, changed_by, comment)
                VALUES (?, 'Новая', ?, 'Заявка создана клиентом')
            """, (request_id, operator_id))
        else:
            cur.execute("""
                INSERT INTO request_status_history 
                (request_id, status, changed_by, comment)
                VALUES (?, 'Новая', ?, 'Заявка создана клиентом')
            """, (request_id, client_id))

        self.connection.commit()
        return request_id

    def get_user_requests(self, client_id: int):
        """Получение заявок пользователя - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        cur = self.connection.cursor()
        query = """
        SELECT 
            r.request_id,
            r.start_date,
            r.problem_description,
            r.request_status,
            r.priority,
            et.type_name,
            em.model_name
        FROM requests r
        LEFT JOIN equipment_types et ON r.equipment_type_id = et.type_id
        LEFT JOIN equipment_models em ON r.equipment_model_id = em.model_id
        WHERE r.client_id = ?
        ORDER BY r.start_date DESC
        """
        cur.execute(query, (client_id,))
        results = cur.fetchall()
        return [dict(row) for row in results] if results else []

    def get_request_details(self, request_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """Получение детальной информации о заявке"""
        cursor = self.connection.cursor()

        try:
            # Основной запрос
            cursor.execute("""
                SELECT 
                    r.request_id,
                    r.start_date,
                    r.problem_description,
                    r.extra_details,
                    r.request_status,
                    r.priority,
                    et.type_name as equipment_type,
                    em.model_name as equipment_model,
                    u.fio as client_name,
                    u.phone as client_phone
                FROM requests r
                JOIN equipment_types et ON r.equipment_type_id = et.type_id
                JOIN equipment_models em ON r.equipment_model_id = em.model_id
                JOIN users u ON r.client_id = u.user_id
                WHERE r.request_id = ? AND r.client_id = ?
            """, (request_id, user_id))

            result = cursor.fetchone()
            if not result:
                return None

            data = dict(result)

            # Отдельный запрос для уведомлений
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM notifications 
                WHERE related_request_id = ? 
                AND user_id = ? 
                AND notification_type = 'Заявка завершена'
            """, (request_id, user_id))

            notif_result = cursor.fetchone()
            data['has_completion_notification'] = notif_result['count'] > 0 if notif_result else False

            return data

        except sqlite3.Error as e:
            print(f"Ошибка SQL в get_request_details: {e}")
            return None
        except Exception as e:
            print(f"Ошибка в get_request_details: {e}")
            return None
    def get_request_history(self, request_id: int):
        """Получить историю взаимодействия"""
        cursor = self.connection.cursor()

        # Комментарии
        cursor.execute("""
            SELECT c.message, u.fio as author, c.created_at, 'comment' as type
            FROM comments c
            JOIN users u ON c.user_id = u.user_id
            WHERE c.request_id = ? AND c.is_internal = 0
            ORDER BY c.created_at
        """, (request_id,))
        comments = cursor.fetchall()

        # История статусов
        cursor.execute("""
            SELECT h.status, u.fio as changed_by, h.change_date, h.comment, 'status' as type
            FROM request_status_history h
            JOIN users u ON h.changed_by = u.user_id
            WHERE h.request_id = ?
            ORDER BY h.change_date
        """, (request_id,))
        statuses = cursor.fetchall()

        # Объединяем и сортируем по дате
        all_history = []
        for row in comments:
            all_history.append({
                'type': 'comment',
                'message': row['message'],
                'author': row['author'],
                'timestamp': row['created_at']
            })

        for row in statuses:
            all_history.append({
                'type': 'status',
                'status': row['status'],
                'changed_by': row['changed_by'],
                'timestamp': row['change_date'],
                'comment': row['comment']
            })

        # Сортировка по дате
        all_history.sort(key=lambda x: x['timestamp'])
        return all_history

    def get_request_attachments(self, request_id: int):
        """Получить прикрепленные файлы"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT file_name, file_size, upload_date, description
            FROM attachments
            WHERE request_id = ?
            ORDER BY upload_date DESC
        """, (request_id,))
        return [dict(row) for row in cursor.fetchall()]

    def add_attachment(self, request_id: int, user_id: int,
                       file_name: str, file_path: str, file_size: int, description: str = ""):
        """Добавить прикрепленный файл"""
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO attachments 
            (request_id, user_id, file_name, file_path, file_size, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (request_id, user_id, file_name, file_path, file_size, description))
        self.connection.commit()

    def get_user_notifications(self, user_id: int, unread_only: bool = False):
        """Получить уведомления пользователя"""
        cursor = self.connection.cursor()
        if unread_only:
            cursor.execute("""
                SELECT * FROM notifications 
                WHERE user_id = ? AND is_read = 0
                ORDER BY created_at DESC
            """, (user_id,))
        else:
            cursor.execute("""
                SELECT * FROM notifications 
                WHERE user_id = ?
                ORDER BY created_at DESC
            """, (user_id,))
        return [dict(row) for row in cursor.fetchall()]

    def mark_notification_read(self, notification_id: int):
        """Пометить уведомление как прочитанное"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE notifications SET is_read = 1 
            WHERE notification_id = ?
        """, (notification_id,))
        self.connection.commit()

db = Database()
        

