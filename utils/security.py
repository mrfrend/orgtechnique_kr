import hashlib

class Security:
    @classmethod
    def hash_password(cls, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    @classmethod
    def check_password(cls, password: str, hash: str) -> bool:
        return cls.hash_password(password) == hash