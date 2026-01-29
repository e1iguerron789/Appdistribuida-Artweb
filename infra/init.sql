-- Habilitar extensión para mapas (PostGIS)
CREATE EXTENSION IF NOT EXISTS postgis;

-- Crear los Schemas para separar responsabilidades
CREATE SCHEMA IF NOT EXISTS auth;   -- Para usuarios y seguridad
CREATE SCHEMA IF NOT EXISTS core;   -- Para categorías e intereses
CREATE SCHEMA IF NOT EXISTS events; -- Para los eventos del mapa

-- Nota: Tus tablas se crearán automáticamente aquí en la Fase 2 
-- mediante las migraciones de Python (Alembic).