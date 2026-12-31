"""Servicios de dominio para los dashboards de core."""

from core import repository


def obtener_estadisticas_admin() -> dict:
    stats_usuarios = repository.contar_usuarios_activos()
    stats_reservas = repository.contar_reservas_del_mes()
    stats_ingresos = repository.sumar_ingresos()
    stats_penalizaciones = repository.contar_penalizaciones_pendientes()

    return {
        "total_usuarios": stats_usuarios["total"],
        "total_reservas": stats_reservas["total"],
        "total_ingresos": stats_ingresos["total"],
        "total_penalizaciones": stats_penalizaciones["total"],
    }


def listar_reservas_de_hoy():
    return repository.listar_reservas_de_hoy(limite=5)


def obtener_proxima_reserva(usuario_rut):
    return repository.obtener_proxima_reserva(usuario_rut)
