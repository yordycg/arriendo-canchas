"""Repositorio del dominio de membresías."""

from database.db import DatabaseManager

_db = DatabaseManager


def listar_membresias_activas():
    db = _db()
    query = """
        SELECT
            membresia_id,
            nombre,
            porcentaje_descuento,
            costo_mensual,
            is_active
        FROM membresias
        WHERE is_active = 1
    """
    return db.get_all(query)


def crear_membresia(nombre, porcentaje_descuento, costo_mensual):
    db = _db()
    query = """
        INSERT INTO membresias (nombre, porcentaje_descuento, costo_mensual)
        VALUES (%s, %s, %s)
    """
    db.execute(query, (nombre, porcentaje_descuento, costo_mensual))


def actualizar_membresia(
    membresia_id,
    nombre,
    porcentaje_descuento,
    costo_mensual,
):
    db = _db()
    query = """
        UPDATE membresias
        SET nombre=%s, porcentaje_descuento=%s, costo_mensual=%s
        WHERE membresia_id=%s
    """
    db.execute(
        query,
        (nombre, porcentaje_descuento, costo_mensual, membresia_id),
    )


def obtener_membresia(membresia_id):
    db = _db()
    return db.get_one(
        "SELECT * FROM membresias WHERE membresia_id = %s",
        (membresia_id,),
    )


def eliminar_membresia(membresia_id):
    db = _db()
    db.execute(
        "UPDATE membresias SET is_active = 0 WHERE membresia_id = %s",
        (membresia_id,),
    )


def obtener_plan_usuario(rut):
    db = _db()
    query = """
        SELECT
            u.nombres,
            u.apellido_p,
            u.apellido_m,
            m.nombre as plan_nombre,
            m.porcentaje_descuento,
            m.costo_mensual
        FROM usuarios u
        LEFT JOIN membresias m ON u.membresia_id = m.membresia_id
        WHERE u.rut = %s
    """
    return db.get_one(query, (rut,))


def listar_planes_activos():
    db = _db()
    return db.get_all(
        "SELECT * FROM membresias WHERE is_active = 1 ORDER BY porcentaje_descuento ASC"
    )
