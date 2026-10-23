from pydantic import BaseModel
from typing import Optional

# Esquemas para Categorías


class CategoriaCreate(BaseModel):
    nombre: str


class CategoriaResponse(BaseModel):
    id: int
    nombre: str

    class Config:
        from_attributes = True

# Esquemas para Opciones


class OpcionCreate(BaseModel):
    nombre: str
    categoria_id: int


class OpcionResponse(BaseModel):
    id: int
    nombre: str
    categoria_id: int
    # Añadimos esto para que el frontend vea el nombre de la categoría
    categoria: Optional[CategoriaResponse] = None

    class Config:
        from_attributes = True
