from dataclasses import dataclass


@dataclass
class MasterReportFilter:
    status: str | None = None


@dataclass
class MasterReportRow:
    request_id: int
    client_fio: str | None
    equipment_type: str | None
    equipment_model: str | None
    status: str
    start_date: str | None
    completion_date: str | None
    problem_description: str
    extra_details: str | None
    priority: str | None
    completion_time: int | None


@dataclass
class HistoryReportRow:
    history_id: int
    request_id: int
    status: str
    change_date: str
    comment: str | None
    changed_by_name: str


@dataclass
class PartUsageRow:
    request_id: int
    part_name: str
    quantity: int
    status: str
