from tests.caracterizacion.conftest import solicitud


def test_historial_trata_el_telefono_como_texto_literal(cliente):
    telefono = "+34600111222"
    reserva = cliente.post("/citas", json=solicitud(telefono=telefono))
    assert reserva.status_code == 201

    historial = cliente.get(f"/pacientes/{telefono}/citas")
    assert historial.status_code == 200
    assert [cita["id"] for cita in historial.json()] == [reserva.json()["id"]]

    historial_con_apostrofo = cliente.get(f"/pacientes/{telefono}%27/citas")
    assert historial_con_apostrofo.status_code == 200
    assert historial_con_apostrofo.json() == []
