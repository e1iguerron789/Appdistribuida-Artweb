import pytest
from pydantic import ValidationError

from schemas import CategoriaCreate, CategoriaResponse, OpcionCreate, OpcionResponse


@pytest.mark.parametrize("nombre", ["Música", "Deportes", "Arte urbano"])
def test_categoria_valida(nombre):
    assert CategoriaCreate(nombre=nombre).nombre == nombre


def test_categoria_sin_nombre_es_rechazada():
    with pytest.raises(ValidationError):
        CategoriaCreate()


def test_opcion_valida():
    assert OpcionCreate(nombre="Rock", categoria_id=1).categoria_id == 1


@pytest.mark.parametrize("campo", ["nombre", "categoria_id"])
def test_opcion_sin_campo_obligatorio(campo):
    datos = {"nombre": "Rock", "categoria_id": 1}
    del datos[campo]
    with pytest.raises(ValidationError):
        OpcionCreate(**datos)


def test_opcion_categoria_id_no_numerico():
    with pytest.raises(ValidationError):
        OpcionCreate(nombre="Rock", categoria_id="musica")


def test_opcion_response_categoria_opcional():
    assert OpcionResponse(id=1, nombre="Rock", categoria_id=1).categoria is None


def test_opcion_response_con_categoria_anidada():
    r = OpcionResponse(id=1, nombre="Rock", categoria_id=1, categoria={"id": 1, "nombre": "Música"})
    assert r.categoria.nombre == "Música"


def test_categoria_response_desde_objeto():
    class Fila:
        id = 3
        nombre = "Cine"
    assert CategoriaResponse.model_validate(Fila()).nombre == "Cine"
