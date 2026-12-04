"""[A] Fernet encryption for sensitive fields (phone, request reason)."""
from cryptography.fernet import Fernet
from app import config


def _fernet() -> Fernet:
    if not config.FERNET_KEY:
        raise RuntimeError("FERNET_KEY missing in .env")
    return Fernet(config.FERNET_KEY.encode())


def encrypt(text: str) -> str:
    return _fernet().encrypt(text.encode()).decode()


def decrypt(token: str) -> str:
    return _fernet().decrypt(token.encode()).decode()
