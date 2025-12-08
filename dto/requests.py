from dataclasses import dataclass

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