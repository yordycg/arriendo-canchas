"""Servicios de dominio para canchas y quinchos."""

from courts import repository


def listar_infraestructura() -> dict:
    return {
        "canchas": repository.listar_canchas_activas(),
        "quinchos": repository.listar_quinchos_activos(),
    }


def listar_tipos_canchas():
    return repository.listar_tipos_canchas_activos()


def listar_estados_quinchos():
    return repository.listar_estados_quinchos()


def crear_cancha(
    nombre,
    valor_hora,
    tipo_superficie,
    tipo_recinto,
    tipo_cancha_id,
) -> None:
    repository.crear_cancha(
        nombre,
        valor_hora,
        tipo_superficie,
        tipo_recinto,
        tipo_cancha_id,
    )


def actualizar_cancha(
    cancha_id,
    nombre,
    valor_hora,
    tipo_superficie,
    tipo_recinto,
    tipo_cancha_id,
) -> None:
    repository.actualizar_cancha(
        cancha_id,
        nombre,
        valor_hora,
        tipo_superficie,
        tipo_recinto,
        tipo_cancha_id,
    )


def obtener_cancha(cancha_id):
    return repository.obtener_cancha(cancha_id)


def eliminar_cancha(cancha_id) -> None:
    repository.eliminar_cancha(cancha_id)


def crear_quincho(nombre, valor_reserva, solo_vip, estado_quincho_id) -> None:
    repository.crear_quincho(nombre, valor_reserva, solo_vip, estado_quincho_id)


def actualizar_quincho(
    quincho_id,
    nombre,
    valor_reserva,
    solo_vip,
    estado_quincho_id,
) -> None:
    repository.actualizar_quincho(
        quincho_id,
        nombre,
        valor_reserva,
        solo_vip,
        estado_quincho_id,
    )


def obtener_quincho(quincho_id):
    return repository.obtener_quincho(quincho_id)


def eliminar_quincho(quincho_id) -> None:
    repository.eliminar_quincho(quincho_id)
