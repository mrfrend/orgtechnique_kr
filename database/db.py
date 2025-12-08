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

db = Database()
        

