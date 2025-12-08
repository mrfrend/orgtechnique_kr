from pathlib import Path
from typing import Iterable

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from dto.report import (
    MasterReportFilter,
    MasterReportRow,
    HistoryReportRow,
    PartUsageRow,
)
from dto.user import User
from database.db import db


class MasterReportService:
    def __init__(self):
        self.db = db

    def build_report(self, master: User, filters: MasterReportFilter, file_path: str) -> None:
        file = Path(file_path)
        if not file.suffix:
            file = file.with_suffix(".xlsx")

        rows = self.db.get_master_requests_for_report(master.user_id, filters)
        request_ids = [row.request_id for row in rows]
        history = self.db.get_request_history_bulk(request_ids)
        parts = self.db.get_request_parts_bulk(request_ids)

        wb = Workbook()
        self._fill_requests_sheet(wb.active, rows)
        wb.active.title = "Заявки"
        self._fill_history_sheet(wb.create_sheet("История"), history)
        self._fill_parts_sheet(wb.create_sheet("Запчасти"), parts)
        file.parent.mkdir(parents=True, exist_ok=True)
        wb.save(file)

    def _fill_requests_sheet(self, sheet, rows: list[MasterReportRow]) -> None:
        headers = [
            "Номер",
            "Клиент",
            "Тип оборудования",
            "Модель",
            "Статус",
            "Дата начала",
            "Дата завершения",
            "Описание проблемы",
            "Доп. сведения",
            "Приоритет",
            "Время исполнения (мин.)",
        ]
        sheet.append(headers)
        for row in rows:
            sheet.append([
                row.request_id,
                row.client_fio or "",
                row.equipment_type or "",
                row.equipment_model or "",
                row.status,
                row.start_date or "",
                row.completion_date or "",
                row.problem_description,
                row.extra_details or "",
                row.priority or "",
                row.completion_time or "",
            ])
        self._autosize(sheet)

    def _fill_history_sheet(self, sheet, history: dict[int, list[HistoryReportRow]]) -> None:
        sheet.append(["Заявка", "Статус", "Дата", "Комментарий", "Кто изменил"])
        for request_id, entries in history.items():
            for entry in entries:
                sheet.append([
                    request_id,
                    entry.status,
                    entry.change_date,
                    entry.comment or "",
                    entry.changed_by_name,
                ])
        self._autosize(sheet)

    def _fill_parts_sheet(self, sheet, parts: dict[int, list[PartUsageRow]]) -> None:
        sheet.append(["Заявка", "Запчасть", "Количество", "Статус"])
        for request_id, items in parts.items():
            for item in items:
                sheet.append([
                    request_id,
                    item.part_name,
                    item.quantity,
                    item.status,
                ])
        self._autosize(sheet)

    def _autosize(self, sheet) -> None:
        for column_cells in sheet.columns:
            length = max(len(str(cell.value)) if cell.value else 0 for cell in column_cells)
            sheet.column_dimensions[get_column_letter(column_cells[0].column)].width = length + 2
