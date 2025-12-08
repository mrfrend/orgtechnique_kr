from dataclasses import dataclass
from enum import StrEnum

class UserType(StrEnum):
    MASTER = "Мастер"
    OPERATOR = "Оператор"
    ORDERER = "Заказчик"
    ADMIN = "Администратор"
    
@dataclass
class User:
    user_id: int
    fio: str
    phone: str
    login: str
    password_hash: str
    user_type: UserType
    created_at: str
    is_active: int
