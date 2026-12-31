"""Repositorio del dominio de reservas.

Todas las consultas usan parametros enlazados. Los nombres de tabla que
dependen del tipo de recurso salen de una lista blanca explícita y se validan
contra ALLOWED_TABLES antes de ejecutar SQL.
"""

from database.db import DatabaseManager, allowed_table

_RESOURCE_SPECS = {
    "Cancha": {
        "table": "reservas_canchas",
        "pk": "reserva_cancha_id",
        "resource_fk": "cancha_id",
        "price_query": "SELECT valor_hora AS precio FROM canchas WHERE cancha_id = %s",
    },
    "Quincho": {
        "table": "reservas_quinchos",
        "pk": "reserva_quincho_id",
        "resource_fk": "quincho_id",
        "price_query": "SELECT valor_reserva AS precio FROM quinchos WHERE quincho_id = %s",
    },
}

_BOOKINGS_SELECT = """
    SELECT
        'Cancha' as tipo,
        rc.reserva_cancha_id as id,
        rc.fecha,
        rc.hora,
        rc.hora_fin,
        rc.valor_pagado,
        er.nombre as estado,
        c.nombre as recurso,
        c.valor_hora as precio_base,
        u.nombres,
        u.apellido_p,
        u.rut as usuario_rut,
        m.nombre as membresia
    FROM reservas_canchas rc
    JOIN canchas c ON rc.cancha_id = c.cancha_id
    JOIN estados_reservas er ON rc.estado_id = er.estado_reserva_id
    JOIN usuarios u ON rc.usuario_rut = u.rut
    LEFT JOIN membresias m ON u.membresia_id = m.membresia_id
    {where_clause_cancha}
    UNION ALL
    SELECT
        'Quincho' as tipo,
        rq.reserva_quincho_id as id,
        rq.fecha,
        rq.hora,
        rq.hora_fin,
        rq.valor_pagado,
        er.nombre as estado,
        q.nombre as recurso,
        q.valor_reserva as precio_base,
        u.nombres,
        u.apellido_p,
        u.rut as usuario_rut,
        m.nombre as membresia
    FROM reservas_quinchos rq
    JOIN quinchos q ON rq.quincho_id = q.quincho_id
    JOIN estados_reservas er ON rq.estado_id = er.estado_reserva_id
    JOIN usuarios u ON rq.usuario_rut = u.rut
    LEFT JOIN membresias m ON u.membresia_id = m.membresia_id
    {where_clause_quincho}
    ORDER BY fecha DESC, hora DESC;
"""

_QUERY_RESERVAS_TODAS = _BOOKINGS_SELECT.format(
    where_clause_cancha="",
    where_clause_quincho="",
)
_QUERY_RESERVAS_USUARIO = _BOOKINGS_SELECT.format(
    where_clause_cancha="WHERE rc.usuario_rut = %s",
    where_clause_quincho="WHERE rq.usuario_rut = %s",
)


def resource_spec(tipo: str) -> dict:
    """Retorna la configuracion permitida de un tipo de reserva."""
    try:
        spec = _RESOURCE_SPECS[tipo]
    except KeyError as exc:
        raise ValueError(f"Tipo de reserva no permitido: {tipo!r}") from exc
    allowed_table(spec["table"])
    return spec


class BookingRepository:
    """Acceso a datos de reservas de canchas y quinchos."""

    def __init__(self, db: DatabaseManager | None = None):
        self.db = db if db is not None else DatabaseManager()

    def transaction(self):
        return self.db.transaction()

    def listar_reservas(self, user_rut: str | None = None, is_staff: bool = False):
        if is_staff:
            return self.db.get_all(_QUERY_RESERVAS_TODAS)
        return self.db.get_all(_QUERY_RESERVAS_USUARIO, [user_rut, user_rut])

    def listar_canchas_activas(self):
        return self.db.get_all(
            "SELECT cancha_id as id, nombre, valor_hora as precio, 'Cancha' as tipo "
            "FROM canchas WHERE is_active = 1"
        )

    def listar_quinchos_activos(self):
        return self.db.get_all(
            "SELECT quincho_id as id, nombre, valor_reserva as precio, 'Quincho' as tipo, solo_vip "
            "FROM quinchos WHERE is_active = 1"
        )

    def obtener_usuario_para_reserva(self, rut: str):
        return self.db.get_one(
            "SELECT contador_faltas, membresia_id FROM usuarios WHERE rut = %s",
            [rut],
        )

    def obtener_quincho_vip(self, quincho_id):
        return self.db.get_one(
            "SELECT solo_vip FROM quinchos WHERE quincho_id = %s",
            [quincho_id],
        )

    def existe_reserva(self, tipo: str, recurso_id, fecha, hora) -> bool:
        spec = resource_spec(tipo)
        query = (
            f"SELECT 1 FROM {allowed_table(spec['table'])} "
            f"WHERE {spec['resource_fk']} = %s AND fecha = %s AND hora = %s AND estado_id != 3"
        )
        return self.db.exists(query, [recurso_id, fecha, hora])

    def obtener_precio_recurso(self, tipo: str, recurso_id):
        spec = resource_spec(tipo)
        return self.db.get_one(spec["price_query"], [recurso_id])

    def obtener_descuento_usuario(self, rut: str):
        return self.db.get_one(
            "SELECT COALESCE(m.porcentaje_descuento, 0) as descuento "
            "FROM usuarios u "
            "LEFT JOIN membresias m ON u.membresia_id = m.membresia_id "
            "WHERE u.rut = %s",
            [rut],
        )

    def insertar_reserva(
        self,
        tipo: str,
        fecha,
        hora,
        hora_fin,
        valor_pagado,
        recurso_id,
        usuario_rut: str,
    ) -> None:
        spec = resource_spec(tipo)
        query = (
            f"INSERT INTO {allowed_table(spec['table'])} "
            f"(fecha, hora, hora_fin, valor_pagado, estado_id, {spec['resource_fk']}, usuario_rut) "
            "VALUES (%s, %s, %s, %s, 1, %s, %s)"
        )
        self.db.execute(
            query,
            [fecha, hora, hora_fin, valor_pagado, recurso_id, usuario_rut],
        )

    def obtener_reserva_con_membresia(self, tipo: str, booking_id: int):
        spec = resource_spec(tipo)
        query = (
            f"SELECT r.*, u.membresia_id FROM {allowed_table(spec['table'])} r "
            "JOIN usuarios u ON r.usuario_rut = u.rut "
            f"WHERE r.{spec['pk']} = %s"
        )
        return self.db.get_one(query, [booking_id])

    def obtener_reserva_basica(self, tipo: str, booking_id: int):
        spec = resource_spec(tipo)
        query = (
            f"SELECT usuario_rut, fecha FROM {allowed_table(spec['table'])} "
            f"WHERE {spec['pk']} = %s"
        )
        return self.db.get_one(query, [booking_id])

    def actualizar_estado_reserva(self, tipo: str, booking_id: int, estado_id: int) -> None:
        spec = resource_spec(tipo)
        query = (
            f"UPDATE {allowed_table(spec['table'])} SET estado_id = %s "
            f"WHERE {spec['pk']} = %s"
        )
        self.db.execute(query, [estado_id, booking_id])

    def actualizar_estado_con_cursor(
        self, cursor, tipo: str, booking_id: int, estado_id: int
    ) -> None:
        spec = resource_spec(tipo)
        query = (
            f"UPDATE {allowed_table(spec['table'])} SET estado_id = %s "
            f"WHERE {spec['pk']} = %s"
        )
        cursor.execute(query, [estado_id, booking_id])

    def obtener_faltas(self, cursor, usuario_rut: str) -> int:
        cursor.execute(
            "SELECT contador_faltas FROM usuarios WHERE rut = %s",
            [usuario_rut],
        )
        return cursor.fetchone()["contador_faltas"]

    def obtener_valor_multa(self, cursor, tipo_penalizacion_id: int):
        cursor.execute(
            "SELECT valor_multa FROM tipos_penalizaciones WHERE tipo_penalizacion_id = %s",
            [tipo_penalizacion_id],
        )
        return cursor.fetchone()["valor_multa"]

    def insertar_penalizacion(
        self,
        cursor,
        usuario_rut: str,
        tipo_penalizacion_id: int,
        monto_cobrado,
        fecha,
    ) -> None:
        cursor.execute(
            "INSERT INTO usuarios_penalizaciones "
            "(usuario_rut, tipo_penalizacion_id, monto_cobrado, fecha, pagada) "
            "VALUES (%s, %s, %s, %s, 0)",
            [usuario_rut, tipo_penalizacion_id, monto_cobrado, fecha],
        )

    def incrementar_faltas(self, cursor, usuario_rut: str) -> None:
        cursor.execute(
            "UPDATE usuarios SET contador_faltas = contador_faltas + 1 WHERE rut = %s",
            [usuario_rut],
        )

    def listar_reservas_por_recurso_y_fecha(self, tipo: str, recurso_id, fecha):
        spec = resource_spec(tipo)
        query = (
            f"SELECT hora, hora_fin FROM {allowed_table(spec['table'])} "
            f"WHERE {spec['resource_fk']} = %s AND fecha = %s AND estado_id != 3"
        )
        return self.db.get_all(query, [recurso_id, fecha])
