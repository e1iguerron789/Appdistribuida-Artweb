import pytest
from pydantic import ValidationError

from schemas import UserCreate, LoginRequest, Token, UserResponse


def usuario_valido(**cambios):
    datos = {
        "name": "Ana Pérez",
        "username": "ana",
        "email": "ana@example.com",
        "password": "Clave123",
    }
    datos.update(cambios)
    return datos


# ---------- UserCreate ----------

@pytest.mark.parametrize("email", [
    "ana@example.com",
    "ana.perez@uni.edu.ec",
    "ana+eventos@gmail.com",
    "a_b-c@sub.dominio.org",
    "ANA@EXAMPLE.COM",
])
def test_email_valido_es_aceptado(email):
    assert UserCreate(**usuario_valido(email=email)).email


@pytest.mark.parametrize("email", [
    "sin-arroba.com",
    "ana@",
    "@example.com",
    "ana@@example.com",
    "ana example@correo.com",
    "",
    "ana@example",
])
def test_email_invalido_es_rechazado(email):
    with pytest.raises(ValidationError):
        UserCreate(**usuario_valido(email=email))


@pytest.mark.parametrize("campo", ["name", "username", "email", "password"])
def test_campo_obligatorio_faltante(campo):
    datos = usuario_valido()
    del datos[campo]
    with pytest.raises(ValidationError):
        UserCreate(**datos)


def test_ciudad_por_defecto_es_quito():
    assert UserCreate(**usuario_valido()).ciudad == "Quito"


def test_edad_por_defecto_es_none():
    assert UserCreate(**usuario_valido()).edad is None


@pytest.mark.parametrize("edad", [18, 25, 60, "30"])
def test_edad_numerica_es_aceptada(edad):
    assert UserCreate(**usuario_valido(edad=edad)).edad == int(edad)


@pytest.mark.parametrize("edad", ["veinte", "1.5", [20]])
def test_edad_no_numerica_es_rechazada(edad):
    with pytest.raises(ValidationError):
        UserCreate(**usuario_valido(edad=edad))


def test_ciudad_personalizada():
    assert UserCreate(**usuario_valido(ciudad="Cuenca")).ciudad == "Cuenca"


# ---------- LoginRequest / Token / UserResponse ----------

@pytest.mark.parametrize("campo", ["username", "password"])
def test_login_campo_obligatorio(campo):
    datos = {"username": "ana", "password": "Clave123"}
    del datos[campo]
    with pytest.raises(ValidationError):
        LoginRequest(**datos)


def test_login_valido():
    login = LoginRequest(username="ana", password="Clave123")
    assert login.username == "ana"


def test_token_requiere_ambos_campos():
    with pytest.raises(ValidationError):
        Token(access_token="abc")


def test_user_response_no_expone_password():
    assert "password" not in UserResponse.model_fields
