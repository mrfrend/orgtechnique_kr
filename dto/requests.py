from dataclasses import dataclass
from typing import Final

REQUEST_STATUSES: Final[list[str]] = [
    "Новая",
    "В обработке",
    "В процессе ремонта",
    "Ожидает запчасти",
    "Готова к выдаче",
    "Выполнена",
    "Отменена",
]


@dataclass
class Request:
    request_id: int
    client_id: int
    operator_id: int | None
    master_id: int | None
    equipment_type_id: int
    equipment_model_id: int
    problem_description: str
    extra_details: str | None
    request_status: str
    priority: str | None
    start_date: str
    completion_date: str | None
    completion_time: str | None
    is_duplicate: bool | None
    created_at: str


@dataclass
class RequestStatusHistory:
    history_id: int
    request_id: int
    status: str
    changed_by: int
    change_date: str
    comment: str | None