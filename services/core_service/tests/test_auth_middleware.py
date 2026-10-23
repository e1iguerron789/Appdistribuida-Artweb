from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from jose import jwt

import auth_middleware


def crear_token(datos, llave=None, minutos=30):
    datos = {**datos, "exp": datetime.now(timezone.utc) + timedelta(minutes=minutos)}
    return jwt.encode(datos, llave or auth_middleware.SECRET_KEY, algorithm=auth_middleware.ALGORITHM)


# ---------- get_current_user ----------

@pytest.mark.parametrize("datos", [
    {"sub": "ana", "id": 1, "rol": "user"},
    {"sub": "admin", "id": 99, "rol": "admin"},
    {"sub": "luis", "id": 7, "rol": "user"},
])
def test_token_valido_devuelve_usuario(datos):
    usuario = auth_middleware.get_current_user(crear_token(datos))
    assert usuario == {"id": datos["id"], "rol": datos["rol"], "username": datos["sub"]}


def test_token_sin_id_es_rechazado():
    with pytest.raises(HTTPException) as e:
        auth_middleware.get_current_user(crear_token({"sub": "ana", "rol": "user"}))
    assert e.value.status_code == 401


def test_token_sin_rol_devuelve_rol_none():
    usuario = auth_middleware.get_current_user(crear_token({"sub": "ana", "id": 1}))
    assert usuario["rol"] is None


def test_token_vencido_es_rechazado():
    with pytest.raises(HTTPException) as e:
        auth_middleware.get_current_user(crear_token({"sub": "ana", "id": 1}, minutos=-1))
    assert e.value.status_code == 401


def test_token_con_otra_llave_es_rechazado():
    token = crear_token({"sub": "ana", "id": 1}, llave="llave-de-un-atacante")
    with pytest.raises(HTTPException) as e:
        auth_middleware.get_current_user(token)
    assert e.value.status_code == 401


@pytest.mark.parametrize("token", ["", "abc", "a.b.c", "no.es.un.jwt"])
def test_token_basura_es_rechazado(token):
    with pytest.raises(HTTPException) as e:
        auth_middleware.get_current_user(token)
    assert e.value.status_code == 401


def test_token_alterado_es_rechazado():
    token = crear_token({"sub": "ana", "id": 1, "rol": "user"})
    with pytest.raises(HTTPException):
        auth_middleware.get_current_user(token[:-3] + "abc")


def test_error_401_incluye_cabecera_bearer():
    with pytest.raises(HTTPException) as e:
        auth_middleware.get_current_user("abc")
    assert e.value.headers == {"WWW-Authenticate": "Bearer"}


# ---------- get_admin_user ----------

def test_admin_tiene_acceso():
    admin = {"id": 1, "rol": "admin", "username": "admin"}
    assert auth_middleware.get_admin_user(admin) == admin


@pytest.mark.parametrize("rol", ["user", "Admin", "ADMIN", "", None, "superuser"])
def test_no_admin_recibe_403(rol):
    with pytest.raises(HTTPException) as e:
        auth_middleware.get_admin_user({"id": 1, "rol": rol, "username": "x"})
    assert e.value.status_code == 403


def test_flujo_completo_token_admin():
    usuario = auth_middleware.get_current_user(crear_token({"sub": "root", "id": 1, "rol": "admin"}))
    assert auth_middleware.get_admin_user(usuario)["username"] == "root"


def test_flujo_completo_token_user_no_es_admin():
    usuario = auth_middleware.get_current_user(crear_token({"sub": "ana", "id": 2, "rol": "user"}))
    with pytest.raises(HTTPException):
        auth_middleware.get_admin_user(usuario)
