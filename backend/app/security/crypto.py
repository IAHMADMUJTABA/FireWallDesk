from cryptography.fernet import Fernet
from app import config
def make_cipher():
    if not config.FERNET_KEY:
        raise RuntimeError("fernet key missing in env")
    key_bytes = config.FERNET_KEY.encode()
    return Fernet(key_bytes)
def encrypt(text):
    cipher = make_cipher()
    raw_bytes = text.encode()
    locked_bytes = cipher.encrypt(raw_bytes)
    return locked_bytes.decode()
def decrypt(token):
    cipher = make_cipher()
    locked_bytes = token.encode()
    raw_byts = cipher.decrypt(locked_bytes)
    return raw_byts.decode()