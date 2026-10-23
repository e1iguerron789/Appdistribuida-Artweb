from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship  # <-- ESTA ES LA LÍNEA QUE FALTA
from database import Base


class CategoriaInteres(Base):
    __tablename__ = "categorias_interes"
    __table_args__ = {"schema": "core"}

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False)

    # Relación con las opciones
    opciones = relationship("OpcionInteres", back_populates="categoria", cascade="all, delete-orphan")


class OpcionInteres(Base):
    __tablename__ = "opciones_interes"
    __table_args__ = {"schema": "core"}

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False)
    categoria_id = Column(Integer, ForeignKey("core.categorias_interes.id"))

    # Relación con la categoría padre
    categoria = relationship("CategoriaInteres", back_populates="opciones")


class UserInteres(Base):
    __tablename__ = "user_intereses"
    __table_args__ = {"schema": "core"}

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)  # ID del usuario del Auth Service
    opcion_id = Column(Integer, ForeignKey("core.opciones_interes.id"))
