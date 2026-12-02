"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj
real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)
    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_sin_disponibilidad_y_no_envia_sms(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert len(espia.enviados) == 2


def test_cancelar_cita_inexistente_lanza_cita_no_encontrada(repo, espia):
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        cancelar(999)

    assert espia.enviados == []


def test_cancelar_cita_pasada_lanza_operacion_no_permitida(repo, espia, reservar):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    reloj_despues = RelojFijo(cita.inicio + timedelta(minutes=1))
    cancelar = CancelarCita(repo, espia, reloj_despues)

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar(cita.id)

    assert len(espia.enviados) == 1


@pytest.mark.parametrize(
    "antelacion",
    [
        pytest.param(timedelta(hours=24, minutes=1), id="24h01m"),
        pytest.param(timedelta(hours=24), id="24h00m-exactas"),
    ],
)
def test_cancelar_con_24h_o_mas_de_antelacion_se_permite(repo, espia, reservar, antelacion):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    cancelar = CancelarCita(repo, espia, RelojFijo(cita.inicio - antelacion))

    cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "cancelada"
    assert len(espia.enviados) == 2
    assert espia.enviados[1][1] == "Cita cancelada"


def test_cancelar_con_23h59m_de_antelacion_se_rechaza(repo, espia, reservar):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    cancelar = CancelarCita(repo, espia, RelojFijo(cita.inicio - timedelta(hours=23, minutes=59)))

    with pytest.raises(OperacionNoPermitida, match="24 horas"):
        cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "activa"
    assert len(espia.enviados) == 1


def test_consultar_historial_normaliza_espacios(repo, reservar):
    reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)
    consultar = ConsultarHistorial(repo)

    citas = consultar("600 111 222")

    assert len(citas) == 1
    assert citas[0].telefono == "600111222"
