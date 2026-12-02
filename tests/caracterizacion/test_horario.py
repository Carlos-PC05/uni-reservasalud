from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto", "detalle"),
    [
        pytest.param(7, 45, "Fuera del horario de consulta", id="07:45"),
        pytest.param(8, 0, None, id="08:00"),
        pytest.param(8, 15, None, id="08:15"),
        pytest.param(10, 0, None, id="10:00"),
        pytest.param(10, 10, "Las citas empiezan cada 15 minutos", id="10:10"),
        pytest.param(19, 15, None, id="19:15"),
        pytest.param(19, 30, None, id="19:30"),
        pytest.param(19, 45, "Fuera del horario de consulta", id="19:45"),
    ],
)
def test_hora_de_inicio(cliente, hora, minuto, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    respuesta = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    if detalle is None:
        assert respuesta.status_code == 201
        assert respuesta.json()["inicio"] == inicio.isoformat()
    else:
        assert respuesta.status_code == 422
        assert respuesta.json() == {"detail": detalle}


def test_no_se_puede_reservar_en_sabado(cliente):
    laboral = dia_laborable(dias_vista=14)
    sabado = laboral + timedelta(days=5 - laboral.weekday())

    respuesta = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))

    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_1930_termina_a_las_2015(cliente):
    inicio = dia_laborable(hora=19, minuto=30)
    fin = inicio.replace(hour=20, minute=15)

    respuesta = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["fin"] == fin.isoformat()
