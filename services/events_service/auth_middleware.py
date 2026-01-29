from fastapi import HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

# Usa la misma llave que en el Auth Service
SECRET_KEY = "mi_llave_secreta_para_el_sistema_distribuido_2026"
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="http://localhost:8001/login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar el token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("id")
        user_rol: str = payload.get("rol")
        username: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        return {"id": user_id, "rol": user_rol, "username": username}
    except JWTError:
        raise credentials_exception