"""Repositorio del dominio de infraestructura (canchas y quinchos)."""

from database.db import DatabaseManager

_db = DatabaseManager


def listar_canchas_activas():
    db = _db()
    query = """
        SELECT
            c.cancha_id,
            c.nombre,
            c.valor_hora,
            c.tipo_superficie,
            c.tipo_recinto,
            tc.nombre as tipo_cancha
        FROM canchas c
        JOIN tipos_canchas tc ON c.tipo_cancha_id = tc.tipo_cancha_id
        WHERE c.is_active = 1
    """
    return db.get_all(query)


def listar_quinchos_activos():
    db = _db()
    query = """
        SELECT
            q.quincho_id,
            q.nombre,
            q.valor_reserva,
            q.solo_vip,
            eq.nombre as estado
        FROM quinchos q
        JOIN estados_quinchos eq ON q.estado_quincho_id = eq.estado_quincho_id
        WHERE q.is_active = 1
    """
    return db.get_all(query)


def listar_tipos_canchas_activos():
    db = _db()
    return db.get_all(
        "SELECT tipo_cancha_id, nombre FROM tipos_canchas WHERE is_active = 1"
    )


def listar_estados_quinchos():
    db = _db()
    return db.get_all(
        "SELECT estado_quincho_id, nombre FROM estados_quinchos"
    )


def crear_cancha(
    nombre,
    valor_hora,
    tipo_superficie,
    tipo_recinto,
    tipo_cancha_id,
):
    db = _db()
    query = """
        INSERT INTO canchas (nombre, valor_hora, tipo_superficie, tipo_recinto, tipo_cancha_id)
        VALUES (%s, %s, %s, %s, %s)
    """
    params = (nombre, valor_hora, tipo_superficie, tipo_recinto, tipo_cancha_id)
    db.execute(query, params)


def actualizar_cancha(
    cancha_id,
    nombre,
    valor_hora,
    tipo_superficie,
    tipo_recinto,
    tipo_cancha_id,
):
    db = _db()
    query = """
        UPDATE canchas
        SET nombre=%s, valor_hora=%s, tipo_superficie=%s, tipo_recinto=%s, tipo_cancha_id=%s
        WHERE cancha_id=%s
    """
    params = (
        nombre,
        valor_hora,
        tipo_superficie,
        tipo_recinto,
        tipo_cancha_id,
        cancha_id,
    )
    db.execute(query, params)


def obtener_cancha(cancha_id):
    db = _db()
    return db.get_one(
        "SELECT * FROM canchas WHERE cancha_id = %s",
        (cancha_id,),
    )


def eliminar_cancha(cancha_id):
    db = _db()
    db.execute(
        "UPDATE canchas SET is_active = 0 WHERE cancha_id = %s",
        (cancha_id,),
    )


def crear_quincho(nombre, valor_reserva, solo_vip, estado_quincho_id):
    db = _db()
    query = """
        INSERT INTO quinchos (nombre, valor_reserva, solo_vip, estado_quincho_id)
        VALUES (%s, %s, %s, %s)
    """
    params = (nombre, valor_reserva, solo_vip, estado_quincho_id)
    db.execute(query, params)


def actualizar_quincho(
    quincho_id,
    nombre,
    valor_reserva,
    solo_vip,
    estado_quincho_id,
):
    db = _db()
    query = """
        UPDATE quinchos
        SET nombre=%s, valor_reserva=%s, solo_vip=%s, estado_quincho_id=%s
        WHERE quincho_id=%s
    """
    params = (nombre, valor_reserva, solo_vip, estado_quincho_id, quincho_id)
    db.execute(query, params)


def obtener_quincho(quincho_id):
    db = _db()
    return db.get_one(
        "SELECT * FROM quinchos WHERE quincho_id = %s",
        (quincho_id,),
    )


def eliminar_quincho(quincho_id):
    db = _db()
    db.execute(
        "UPDATE quinchos SET is_active = 0 WHERE quincho_id = %s",
        (quincho_id,),
    )
