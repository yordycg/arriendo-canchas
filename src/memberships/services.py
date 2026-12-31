"""Servicios de dominio para membresías."""

from memberships import repository


def listar_membresias():
    return repository.listar_membresias_activas()


def crear_membresia(nombre, porcentaje_descuento, costo_mensual) -> None:
    repository.crear_membresia(nombre, porcentaje_descuento, costo_mensual)


def actualizar_membresia(
    membresia_id,
    nombre,
    porcentaje_descuento,
    costo_mensual,
) -> None:
    repository.actualizar_membresia(
        membresia_id,
        nombre,
        porcentaje_descuento,
        costo_mensual,
    )


def obtener_membresia(membresia_id):
    return repository.obtener_membresia(membresia_id)


def eliminar_membresia(membresia_id) -> None:
    repository.eliminar_membresia(membresia_id)


def obtener_beneficios_usuario(rut):
    return repository.obtener_plan_usuario(rut)


def listar_planes_activos():
    return repository.listar_planes_activos()
