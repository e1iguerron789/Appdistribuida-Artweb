import pytest
from fastapi.testclient import TestClient
from jose import jwt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import database

# Base de datos SQLite en memoria, compartida entre hilos del TestClient.
# SQLite no tiene esquemas, así que el esquema "auth" de Postgres se traduce a ninguno.
engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
).execution_options(schema_translate_map={"auth": None})
# main.py crea las tablas al importarse, así que el engine se cambia antes de importarlo
database.engine = engine

import auth_utils  # noqa: E402
import models  # noqa: E402
from database import get_db  # noqa: E402
from main import app  # noqa: E402

TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    models.Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    models.Base.metadata.drop_all(bind=engine)


def nuevo_usuario(**cambios):
    datos = {
        "name": "Ana Pérez",
        "username": "ana",
        "email": "ana@example.com",
        "password": "Clave123",
    }
    datos.update(cambios)
    return datos


def registrar(client, **cambios):
    return client.post("/register", json=nuevo_usuario(**cambios))


def buscar_usuario(username):
    db = TestingSession()
    try:
        return db.query(models.User).filter_by(username=username).first()
    finally:
        db.close()


def decodificar(token):
    return jwt.decode(token, auth_utils.SECRET_KEY, algorithms=[auth_utils.ALGORITHM])


# ---------- /register ----------

def test_registro_exitoso_devuelve_201(client):
    assert registrar(client).status_code == 201


def test_registro_devuelve_datos_del_usuario(client):
    body = registrar(client).json()
    assert body["username"] == "ana"
    assert body["email"] == "ana@example.com"
    assert "id" in body


def test_registro_no_devuelve_password(client):
    assert "password" not in registrar(client).json()


def test_registro_guarda_password_hasheado(client):
    registrar(client)
    user = buscar_usuario("ana")
    assert user.password != "Clave123"
    assert auth_utils.verify_password("Clave123", user.password)


def test_registro_rol_por_defecto_es_user(client):
    registrar(client)
    assert buscar_usuario("ana").rol == models.UserRole.user


def test_registro_username_duplicado(client):
    registrar(client)
    assert registrar(client, email="otra@example.com").status_code == 400


def test_registro_email_duplicado(client):
    registrar(client)
    assert registrar(client, username="otra").status_code == 400


def test_registro_duplicado_mensaje(client):
    registrar(client)
    assert registrar(client).json()["detail"] == "Email o username ya registrado"


def test_registro_email_invalido_devuelve_422(client):
    assert registrar(client, email="no-es-correo").status_code == 422


@pytest.mark.parametrize("campo", ["name", "username", "email", "password"])
def test_registro_sin_campo_obligatorio_devuelve_422(client, campo):
    datos = nuevo_usuario()
    del datos[campo]
    assert client.post("/register", json=datos).status_code == 422


def test_registro_ids_distintos(client):
    a = registrar(client).json()
    b = registrar(client, username="luis", email="luis@example.com").json()
    assert a["id"] != b["id"]


# ---------- /login ----------

def test_login_exitoso(client):
    registrar(client)
    r = client.post("/login", json={"username": "ana", "password": "Clave123"})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"


def test_login_token_contiene_usuario_y_rol(client):
    user_id = registrar(client).json()["id"]
    token = client.post("/login", json={"username": "ana", "password": "Clave123"}).json()["access_token"]
    payload = decodificar(token)
    assert payload["sub"] == "ana"
    assert payload["id"] == user_id
    assert payload["rol"] == "user"


def test_login_password_incorrecto_devuelve_401(client):
    registrar(client)
    r = client.post("/login", json={"username": "ana", "password": "otra"})
    assert r.status_code == 401


def test_login_usuario_inexistente_devuelve_401(client):
    r = client.post("/login", json={"username": "nadie", "password": "Clave123"})
    assert r.status_code == 401


def test_login_mismo_mensaje_para_usuario_o_password_mal(client):
    # No se debe revelar si el usuario existe
    registrar(client)
    a = client.post("/login", json={"username": "ana", "password": "otra"}).json()
    b = client.post("/login", json={"username": "nadie", "password": "x"}).json()
    assert a["detail"] == b["detail"]


def test_login_con_email_en_vez_de_username_falla(client):
    registrar(client)
    r = client.post("/login", json={"username": "ana@example.com", "password": "Clave123"})
    assert r.status_code == 401


def test_login_sin_password_devuelve_422(client):
    assert client.post("/login", json={"username": "ana"}).status_code == 422
