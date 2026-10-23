from pydantic import BaseModel, EmailStr
from typing import Optional

# Lo que el usuario envía al registrarse


class UserCreate(BaseModel):
    name: str
    username: str
    email: EmailStr
    password: str
    edad: Optional[int] = None
    ciudad: Optional[str] = "Quito"

# Lo que la API responde (¡Sin la contraseña!)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str


class Token(BaseModel):
    access_token: str    # <--- Asegúrate de que tenga 4 espacios o un TAB
    token_type: str


class LoginRequest(BaseModel):
    username: str
    password: str
