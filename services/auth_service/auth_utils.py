import os
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt

# 1. Configuración de Seguridad y Contraseñas
# Usamos 'bcrypt' para las contraseñas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 2. Configuración del Token JWT
SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# --- FUNCIONES DE CONTRASEÑA ---


def get_password_hash(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

# --- FUNCIONES DE TOKEN ---


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
