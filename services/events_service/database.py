import os  # <--- Importante
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Ahora lee la variable de entorno que pusimos en el docker-compose
# Si no la encuentra, usa localhost (solo por si acaso corres fuera de docker)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:password123@localhost:5432/sistema_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# --- IMPORTANTE: Mantén el schema correcto en cada archivo ---
# En auth_service usa: schema="auth"
# En core_service usa: schema="core"
# En events_service usa: schema="events"
metadata = MetaData(schema="events") # <--- ¡OJO! CAMBIA ESTO SEGÚN EL SERVICIO
Base = declarative_base(metadata=metadata)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()