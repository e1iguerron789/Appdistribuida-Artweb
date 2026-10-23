from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt, JWTError

import auth_utils


# ---------- Contraseñas ----------

PASSWORDS = [
    "123456",
    "MiClaveSegura2026",
    "contraseña_con_ñ",
    "con espacios en medio",
    "!@#$%^&*()",
    "a" * 50,
    "😀emoji",
    "x",
]


@pytest.mark.parametrize("password", PASSWORDS)
def test_hash_no_es_igual_a_la_contrasena(password):
    assert auth_utils.get_password_hash(password) != password


@pytest.mark.parametrize("password", PASSWORDS)
def test_verificar_contrasena_correcta(password):
    hashed = auth_utils.get_password_hash(password)
    assert auth_utils.verify_password(password, hashed) is True


@pytest.mark.parametrize("password", PASSWORDS)
def test_verificar_contrasena_incorrecta(password):
    hashed = auth_utils.get_password_hash(password)
    assert auth_utils.verify_password(password + "mal", hashed) is False


def test_mismo_password_genera_hashes_distintos():
    # bcrypt usa "sal" aleatoria, así que dos hashes nunca deben coincidir
    assert auth_utils.get_password_hash("abc") != auth_utils.get_password_hash("abc")


def test_hash_tiene_formato_bcrypt():
    assert auth_utils.get_password_hash("abc").startswith("$2b$")


# ---------- Tokens JWT ----------

def decodificar(token):
    return jwt.decode(token, auth_utils.SECRET_KEY, algorithms=[auth_utils.ALGORITHM])


@pytest.mark.parametrize("datos", [
    {"sub": "ana"},
    {"sub": "luis", "id": 1},
    {"sub": "admin", "id": 99, "rol": "admin"},
    {"sub": "pepe", "id": 5, "rol": "user"},
])
def test_token_conserva_los_datos(datos):
    payload = decodificar(auth_utils.create_access_token(datos))
    for clave, valor in datos.items():
        assert payload[clave] == valor


def test_token_incluye_expiracion():
    payload = decodificar(auth_utils.create_access_token({"sub": "ana"}))
    assert "exp" in payload


def test_expiracion_es_aproximadamente_la_configurada():
    payload = decodificar(auth_utils.create_access_token({"sub": "ana"}))
    esperado = datetime.now(timezone.utc) + timedelta(minutes=auth_utils.ACCESS_TOKEN_EXPIRE_MINUTES)
    real = datetime.fromtimestamp(payload["exp"], timezone.utc)
    assert abs((real - esperado).total_seconds()) < 5


def test_crear_token_no_modifica_el_diccionario_original():
    datos = {"sub": "ana"}
    auth_utils.create_access_token(datos)
    assert datos == {"sub": "ana"}


def test_token_con_otra_llave_es_rechazado():
    token = auth_utils.create_access_token({"sub": "ana"})
    with pytest.raises(JWTError):
        jwt.decode(token, "llave-equivocada", algorithms=[auth_utils.ALGORITHM])


def test_token_alterado_es_rechazado():
    token = auth_utils.create_access_token({"sub": "ana"})
    with pytest.raises(JWTError):
        decodificar(token[:-3] + "abc")


def test_token_tiene_tres_partes():
    assert len(auth_utils.create_access_token({"sub": "ana"}).split(".")) == 3
