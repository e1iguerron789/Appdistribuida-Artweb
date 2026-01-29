from sqlalchemy import Column, Integer, String, Text, Date, Time, ForeignKey
from geoalchemy2 import Geometry
from database import Base

class Evento(Base):
    __tablename__ = "eventos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False) # ID del usuario que viene del Token
    categoria_id = Column(Integer, nullable=False)
    titulo = Column(String(150), nullable=False)
    descripcion = Column(Text)
    fecha = Column(Date, nullable=False)
    hora_inicio = Column(Time)
    
    # Columna Geográfica (Punto: Longitud y Latitud)
    # SRID 4326 es el estándar para mapas tipo Google Maps/Leaflet
    ubicacion = Column(Geometry(geometry_type='POINT', srid=4326))