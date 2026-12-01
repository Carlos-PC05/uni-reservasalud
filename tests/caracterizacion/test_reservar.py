import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9)
    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )
    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "12345678"}, "Teléfono no válido"),
        ({"telefono": "600-111-222"}, "Teléfono no válido"),
        ({"inicio": "fecha-ilegible"}, "Fecha no válida"),
        ({"inicio": "2020-01-06T10:00:00"}, "No se puede reservar en el pasado"),
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []
