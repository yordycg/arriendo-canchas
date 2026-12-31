"""Repositorio del dominio de dashboards (core)."""

from database.db import DatabaseManager

_db = DatabaseManager


def contar_usuarios_activos():
    db = _db()
    return db.get_one(
        "SELECT COUNT(*) as total FROM usuarios WHERE is_active = 1"
    )


def contar_reservas_del_mes():
    db = _db()
    query = """
        SELECT
            (SELECT COUNT(*) FROM reservas_canchas WHERE MONTH(fecha) = MONTH(CURRENT_DATE) AND YEAR(fecha) = YEAR(CURRENT_DATE)) +
            (SELECT COUNT(*) FROM reservas_quinchos WHERE MONTH(fecha) = MONTH(CURRENT_DATE) AND YEAR(fecha) = YEAR(CURRENT_DATE)) as total
    """
    return db.get_one(query)


def sumar_ingresos():
    db = _db()
    query = """
        SELECT
            (SELECT IFNULL(SUM(valor_pagado), 0) FROM reservas_canchas WHERE estado_id = 2) +
            (SELECT IFNULL(SUM(valor_pagado), 0) FROM reservas_quinchos WHERE estado_id = 2) +
            (SELECT IFNULL(SUM(monto_cobrado), 0) FROM usuarios_penalizaciones WHERE pagada = 1) as total
    """
    return db.get_one(query)


def contar_penalizaciones_pendientes():
    db = _db()
    return db.get_one(
        "SELECT COUNT(*) as total FROM usuarios_penalizaciones WHERE pagada = 0"
    )


def listar_reservas_de_hoy(limite: int = 5):
    db = _db()
    query = """
        SELECT * FROM (
            SELECT
                rc.reserva_cancha_id as id, 'Cancha' as tipo, rc.fecha, rc.hora,
                CONCAT(u.nombres, ' ', u.apellido_p) as cliente,
                c.nombre as recurso, er.nombre as estado, er.estado_reserva_id
            FROM reservas_canchas rc
            JOIN usuarios u ON rc.usuario_rut = u.rut
            JOIN canchas c ON rc.cancha_id = c.cancha_id
            JOIN estados_reservas er ON rc.estado_id = er.estado_reserva_id
            WHERE rc.fecha = CURRENT_DATE AND rc.estado_id IN (1, 2)

            UNION ALL

            SELECT
                rq.reserva_quincho_id as id, 'Quincho' as tipo, rq.fecha, rq.hora,
                CONCAT(u.nombres, ' ', u.apellido_p) as cliente,
                q.nombre as recurso, er.nombre as estado, er.estado_reserva_id
            FROM reservas_quinchos rq
            JOIN usuarios u ON rq.usuario_rut = u.rut
            JOIN quinchos q ON rq.quincho_id = q.quincho_id
            JOIN estados_reservas er ON rq.estado_id = er.estado_reserva_id
            WHERE rq.fecha = CURRENT_DATE AND rq.estado_id IN (1, 2)
        ) AS reservas_hoy
        ORDER BY hora ASC
        LIMIT %s
    """
    return db.get_all(query, [limite])


def obtener_proxima_reserva(usuario_rut):
    db = _db()
    query = """
        SELECT * FROM (
            SELECT
                rc.reserva_cancha_id as id, 'Cancha' as tipo, rc.fecha, rc.hora,
                c.nombre as recurso
            FROM reservas_canchas rc
            JOIN canchas c ON rc.cancha_id = c.cancha_id
            WHERE rc.usuario_rut = %s AND (rc.fecha > CURRENT_DATE OR (rc.fecha = CURRENT_DATE AND rc.hora >= CURRENT_TIME)) AND rc.estado_id IN (1, 2)

            UNION ALL

            SELECT
                rq.reserva_quincho_id as id, 'Quincho' as tipo, rq.fecha, rq.hora,
                q.nombre as recurso
            FROM reservas_quinchos rq
            JOIN quinchos q ON rq.quincho_id = q.quincho_id
            WHERE rq.usuario_rut = %s AND (rq.fecha > CURRENT_DATE OR (rq.fecha = CURRENT_DATE AND rq.hora >= CURRENT_TIME)) AND rq.estado_id IN (1, 2)
        ) AS proximas
        ORDER BY fecha ASC, hora ASC
        LIMIT 1
    """
    return db.get_one(query, (usuario_rut, usuario_rut))
