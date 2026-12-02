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


def test_si_la_hora_esta_ocupada_asigna_siguiente_profesional(cliente):
    inicio = dia_laborable(hora=10).isoformat()

    r1 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    r2 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["profesional"] == "Dr. Pablo Santos"
    assert r2.json()["profesional"] == "Dra. Elena Vidal"


def test_si_todos_los_profesionales_estan_ocupados_devuelve_409(cliente, buzon_sms):
    inicio = dia_laborable(hora=10).isoformat()
    cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    r = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}
    assert len(buzon_sms.mensajes()) == 2


def test_telefono_con_espacios_se_normaliza_en_sms(cliente, buzon_sms):
    r = cliente.post("/citas", json=solicitud(telefono="+34 600 111 222"))

    assert r.status_code == 201
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["para"] == "34600111222@sms.reservasalud.test"


def test_texto_exacto_del_sms_de_confirmacion(cliente, buzon_sms):
    inicio = dia_laborable(hora=11, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="dermatologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    cita = r.json()
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["asunto"] == "Cita confirmada"
    assert sms[0]["texto"] == (
        f"ReservaSalud: cita de dermatologia el {inicio:%d/%m/%Y} a las {inicio:%H:%M}"
        f" con Dr. Pablo Santos. Ref. {cita['id']}"
    )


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


def test_dos_citas_cardiologia_1000_y_1015_se_asignan_al_mismo_profesional(cliente):
    # Comportamiento actual del sistema heredado (fijado por caracterización):
    # reservar() solo comprueba si existe otra cita activa con exactamente el mismo inicio
    # (inicio = :i), sin detectar solapamientos de intervalo. Aunque cardiología dura 45 min
    # (10:00-10:45), la cita de las 10:15 se asigna a la misma profesional. Registrado en Issue.
    inicio_1000 = dia_laborable(hora=10, minuto=0).isoformat()
    inicio_1015 = dia_laborable(hora=10, minuto=15).isoformat()

    r1 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio_1000))
    r2 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio_1015))

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["profesional"] == "Dra. Lucía Ferrer"
    assert r2.json()["profesional"] == "Dra. Lucía Ferrer"
