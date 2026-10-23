from pydantic import BaseModel, field_validator, ConfigDict
from datetime import date, time
from typing import Optional
from geoalchemy2.shape import to_shape


class EventoCreate(BaseModel):
    categoria_id: int
    titulo: str
    descripcion: Optional[str] = None
    fecha: date
    hora_inicio: Optional[time] = None
    latitud: float
    longitud: float


class EventoResponse(BaseModel):
    id: int
    user_id: int
    titulo: str
    descripcion: Optional[str] = None
    fecha: date
    latitud: float = 0.0
    longitud: float = 0.0

    @field_validator("latitud", "longitud", mode="before")
    @classmethod
    def extract_coords(cls, v, info):
        # 'v' es el objeto 'ubicacion' (Geometry) que viene de la DB
        if v is not None and not isinstance(v, float):
            # Convertimos el binario de PostGIS a un punto de Python (Shapely)
            point = to_shape(v)
            if info.field_name == "latitud":
                return point.y
            if info.field_name == "longitud":
                return point.x
        return v

    model_config = ConfigDict(from_attributes=True)
