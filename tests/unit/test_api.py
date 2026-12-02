"""Pruebas unitarias de la capa HTTP montando la app con dobles (sin Docker)."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def cliente_unitario():
    deps = Dependencias(RepositorioEnMemoria(), NotificadorEspia(), RelojFijo(AHORA))
    with TestClient(crear_app(deps)) as c:
        yield c


def test_api_traduce_cita_no_encontrada_a_404(cliente_unitario):
    r = cliente_unitario.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_api_traduce_datos_no_validos_a_422(cliente_unitario):
    r = cliente_unitario.post(
        "/citas",
        json={
            "paciente": "Paciente Uno",
            "telefono": "600111222",
            "especialidad": "traumatologia",
            "inicio": LUNES_10,
        },
    )

    assert r.status_code == 422
    assert r.json() == {"detail": "Especialidad desconocida"}


def test_api_traduce_sin_disponibilidad_a_409(cliente_unitario):
    cuerpo = {
        "paciente": "Paciente Uno",
        "telefono": "600111222",
        "especialidad": "dermatologia",
        "inicio": LUNES_10,
    }
    cliente_unitario.post("/citas", json=cuerpo)
    cliente_unitario.post("/citas", json=cuerpo)

    r = cliente_unitario.post("/citas", json=cuerpo)

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}


def test_api_flujo_basico_sin_docker(cliente_unitario):
    assert cliente_unitario.get("/salud").json() == {"estado": "ok"}
    assert len(cliente_unitario.get("/especialidades").json()) == 3

    creada = cliente_unitario.post(
        "/citas",
        json={
            "paciente": "Paciente Uno",
            "telefono": "600 111 222",
            "especialidad": "dermatologia",
            "inicio": LUNES_10,
        },
    )
    assert creada.status_code == 201
    cita_id = creada.json()["id"]

    hist = cliente_unitario.get("/pacientes/600111222/citas")
    assert hist.status_code == 200
    assert hist.json()[0]["estado"] == "activa"

    assert cliente_unitario.delete(f"/citas/{cita_id}").status_code == 204
