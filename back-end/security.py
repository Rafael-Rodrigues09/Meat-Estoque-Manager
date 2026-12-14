from pwdlib import PasswordHash
import jwt
import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()
JWT_KEY = os.getenv("JWT_SECRET_KEY")
if not JWT_KEY: raise RuntimeError("JWT_KEY invalida")

ALGORITHM = "HS256"
TOKEN_EXPIRATION_HOURS = 7

pwd_hash = PasswordHash.recommended()

#Generate Hash Password
def generate_hash(password):
    return pwd_hash.hash(password)

def verify_hash(password, password_hash):
    return pwd_hash.verify(password, password_hash)

#Generate JWT_TOKEN
def create_access_token(data):
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expiration_date = now + timedelta(hours=TOKEN_EXPIRATION_HOURS)
    to_encode["exp"] = expiration_date
    return jwt.encode(to_encode, JWT_KEY, algorithm=ALGORITHM)

def verify_access_token(token):
    try:
        payload = jwt.decode(token, JWT_KEY, algorithms=[ALGORITHM])
        if not payload.get("sub") or not payload.get("exp"):
            raise jwt.InvalidTokenError("Token inválido")
        return payload
    except jwt.ExpiredSignatureError: raise jwt.ExpiredSignatureError("Token expirado")
    except jwt.InvalidTokenError: raise jwt.InvalidTokenError("Token inválido")