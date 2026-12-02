"""Adaptador de reloj que delega en la hora del sistema."""

from datetime import datetime


class RelojSistema:
    def ahora(self) -> datetime:
        return datetime.now()
