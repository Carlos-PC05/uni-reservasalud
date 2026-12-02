from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(dias_vista=7, hora=10)
    reserva = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat())).json()

    r = cliente.delete(f"/citas/{reserva['id']}")

    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 2
    assert sms[1]["para"] == "34600111222@sms.reservasalud.test"
    assert sms[1]["asunto"] == "Cita cancelada"
    assert sms[1]["texto"] == (
        f"ReservaSalud: se ha cancelado su cita de dermatologia del {inicio:%d/%m/%Y}"
        f" a las {inicio:%H:%M}. Ref. {reserva['id']}"
    )


def test_cancelar_dos_veces_devuelve_409(cliente, buzon_sms):
    reserva = cliente.post("/citas", json=solicitud()).json()
    cliente.delete(f"/citas/{reserva['id']}")

    r = cliente.delete(f"/citas/{reserva['id']}")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}
    assert len(buzon_sms.mensajes()) == 2


def test_cancelar_cita_inexistente_devuelve_404(cliente, buzon_sms):
    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}
    assert buzon_sms.mensajes() == []


def test_cita_cancelada_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=12).isoformat()
    c1 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio)).json()
    cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    borrado = cliente.delete(f"/citas/{c1['id']}")
    nueva = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert borrado.status_code == 204
    assert nueva.status_code == 201
    assert nueva.json()["profesional"] == "Dr. Pablo Santos"


def test_historial_ordenado_por_fecha_y_con_estado(cliente):
    telefono = "600111222"
    inicio_tarde = dia_laborable(dias_vista=10, hora=12).isoformat()
    inicio_temprano = dia_laborable(dias_vista=7, hora=9).isoformat()
    cita_tarde = cliente.post(
        "/citas", json=solicitud(telefono=telefono, inicio=inicio_tarde)
    ).json()
    cita_temprano = cliente.post(
        "/citas", json=solicitud(telefono=telefono, inicio=inicio_temprano)
    ).json()
    cliente.delete(f"/citas/{cita_tarde['id']}")

    r = cliente.get(f"/pacientes/{telefono}/citas")

    assert r.status_code == 200
    citas = r.json()
    assert len(citas) == 2
    assert citas[0]["id"] == cita_temprano["id"]
    assert citas[0]["estado"] == "activa"
    assert citas[1]["id"] == cita_tarde["id"]
    assert citas[1]["estado"] == "cancelada"


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/600999888/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_las_tres_con_su_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
