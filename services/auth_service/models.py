from sqlalchemy import Column, Integer, String, Enum, DateTime
from sqlalchemy.sql import func
import enum

from database import Base
from sqlalchemy import Column, Integer, String, Enum, DateTime
# ... resto del código
class UserRole(str, enum.Enum):
    user = "user"
    admin = "admin"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    username = Column(String(255), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    edad = Column(Integer, nullable=True)
    rol = Column(Enum(UserRole), default=UserRole.user)
    ciudad = Column(String(255), default="Quito")
    created_at = Column(DateTime(timezone=True), server_default=func.now())