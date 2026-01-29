import os
import json
import redis
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from typing import List
from fastapi.middleware.cors import CORSMiddleware
import models, schemas, auth_middleware
from database import engine, get_db

# 1. Configuración de Seguridad
security = HTTPBearer()

# 2. Configuración de Redis
# Intentamos conectar con el contenedor 'redis_broker'.
REDIS_HOST = os.getenv("REDIS_HOST", "redis_broker")
try:
    # socket_connect_timeout evita que la app se cuelgue si Redis no responde rápido
    redis_client = redis.Redis(host=REDIS_HOST, port=6379, db=0, socket_connect_timeout=3)
    redis_client.ping() # Probamos conexión
    print(f"✅ Conectado a Redis en: {REDIS_HOST}")
except Exception as e:
    print(f"⚠️ Advertencia: No se pudo conectar a Redis: {e}")
    redis_client = None

# Crear tablas
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Events Service - Motor Geográfico",
    description="Servicio distribuido para gestión de eventos con PostGIS"
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"service": "Events Service", "status": "online"}

# --- ENDPOINT: CREAR EVENTO ---
@app.post("/eventos", response_model=schemas.EventoResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event_in: schemas.EventoCreate, 
    db: Session = Depends(get_db),
    auth: HTTPAuthorizationCredentials = Depends(security)
):
    # Validamos el token
    current_user = auth_middleware.get_current_user(auth.credentials)
    
    # Convertimos lat/lon a un punto geográfico de PostGIS
    punto = f'SRID=4326;POINT({event_in.longitud} {event_in.latitud})'
    
    new_event = models.Evento(
        user_id=current_user["id"],
        categoria_id=event_in.categoria_id,
        titulo=event_in.titulo,
        descripcion=event_in.descripcion,
        fecha=event_in.fecha,
        hora_inicio=event_in.hora_inicio,
        ubicacion=punto
    )
    
    try:
        # 1. Guardar en Base de Datos Principal (PostgreSQL)
        db.add(new_event)
        db.commit()
        db.refresh(new_event)
        
        # 2. Notificar a Redis (Sistema Asíncrono para el Worker)
        if redis_client:
            try:
                mensaje = {
                    "event_id": new_event.id,
                    "titulo": new_event.titulo,
                    "categoria_id": event_in.categoria_id,
                    "ubicacion": {"lat": event_in.latitud, "lon": event_in.longitud},
                    "creador_id": current_user["id"]
                }
                # IMPORTANTE: El canal debe ser 'nuevos_eventos' para coincidir con el Worker
                redis_client.publish("nuevos_eventos", json.dumps(mensaje))
                print(f"📡 Evento publicado en Redis: {new_event.titulo}")
            except Exception as redis_error:
                print(f"❌ Error publicando en Redis: {redis_error}")
        
        return new_event
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al guardar el evento: {str(e)}"
        )

# --- ENDPOINT: BUSCAR CERCANOS ---
@app.get("/eventos/cerca", response_model=List[schemas.EventoResponse])
def get_nearby_events(
    lat: float, 
    lon: float, 
    radio_km: float = 5.0, 
    db: Session = Depends(get_db)
):
    user_point = func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326)
    
    events = db.query(models.Evento).filter(
        func.ST_DWithin(models.Evento.ubicacion, user_point, radio_km * 1000)
    ).all()
    
    return events

# --- ENDPOINT: RECOMENDADOS (Lógica del Mapa) ---
@app.post("/eventos/recomendados")
def get_recommended(
    ubicacion: dict,
    db: Session = Depends(get_db),
    auth: HTTPAuthorizationCredentials = Depends(security)
):
    # 1. Validar usuario
    current_user = auth_middleware.get_current_user(auth.credentials)
    user_id = current_user["id"]
    
    lat = ubicacion.get("lat_usuario")
    lon = ubicacion.get("lng_usuario")

    # 2. Obtener IDs de los intereses del usuario
    query_intereses = text("""
        SELECT DISTINCT op.categoria_id 
        FROM core.user_intereses ui
        JOIN core.opciones_interes op ON ui.opcion_id = op.id
        WHERE ui.user_id = :uid
    """)
    res_intereses = db.execute(query_intereses, {"uid": user_id}).fetchall()
    ids_categorias = [row[0] for row in res_intereses]
    
    ids_str = ','.join(map(str, ids_categorias)) if ids_categorias else '0'

    # 3. Consulta PostGIS + Relevancia
    sql = f"""
        SELECT 
            e.id, e.titulo, e.descripcion, e.fecha, e.hora_inicio, 
            cat.nombre as categoria_nombre,
            ST_Y(e.ubicacion::geometry) as latitud, 
            ST_X(e.ubicacion::geometry) as longitud,
            
            (ST_DistanceSphere(e.ubicacion::geometry, ST_MakePoint(:lon, :lat)) / 1000) as distancia_km,
            
            (
                CASE WHEN e.categoria_id IN ({ids_str}) THEN 50 ELSE 0 END +
                CASE 
                    WHEN (ST_DistanceSphere(e.ubicacion::geometry, ST_MakePoint(:lon, :lat)) / 1000) < 1 THEN 20 
                    WHEN (ST_DistanceSphere(e.ubicacion::geometry, ST_MakePoint(:lon, :lat)) / 1000) < 3 THEN 10 
                    ELSE 0 
                END
            ) as relevancia

        FROM events.eventos e
        JOIN core.categorias_interes cat ON e.categoria_id = cat.id
        ORDER BY relevancia DESC, distancia_km ASC
    """
    
    results = db.execute(text(sql), {"lat": lat, "lon": lon}).mappings().all()
    
    return {"eventos": list(results)}