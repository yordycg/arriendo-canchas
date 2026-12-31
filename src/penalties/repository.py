"""Repositorio del dominio de penalizaciones."""

from database.db import DatabaseManager

_db = DatabaseManager

_QUERY_PENALIZACIONES = """
    SELECT
        up.usuario_penalizado_id,
        u.rut,
        CONCAT(u.nombres, ' ', u.apellido_p) as nombre_usuario,
        tp.nombre as tipo_penalizacion,
        up.monto_cobrado as valor_multa,
        up.fecha,
        up.pagada
    FROM usuarios_penalizaciones up
    JOIN usuarios u ON up.usuario_rut = u.rut
    JOIN tipos_penalizaciones tp ON up.tipo_penalizacion_id = tp.tipo_penalizacion_id
    ORDER BY up.fecha DESC
"""

_QUERY_PENALIZACIONES_USUARIO = """
    SELECT
        up.usuario_penalizado_id,
        tp.nombre as tipo_penalizacion,
        up.monto_cobrado as valor_multa,
        up.fecha,
        up.pagada
    FROM usuarios_penalizaciones up
    JOIN tipos_penalizaciones tp ON up.tipo_penalizacion_id = tp.tipo_penalizacion_id
    WHERE up.usuario_rut = %s
    ORDER BY up.fecha DESC
"""


def transaction():
    return _db().transaction()


def listar_penalizaciones():
    db = _db()
    return db.get_all(_QUERY_PENALIZACIONES)


def listar_penalizaciones_usuario(usuario_rut):
    db = _db()
    return db.get_all(_QUERY_PENALIZACIONES_USUARIO, (usuario_rut,))


def listar_usuarios_clientes_activos():
    db = _db()
    query = """
        SELECT u.rut, CONCAT(u.nombres, ' ', u.apellido_p, ' ', IFNULL(u.apellido_m, '')) as nombre
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.rol_id
        WHERE u.is_active = 1 AND r.nombre = 'Cliente'
    """
    return db.get_all(query)


def listar_tipos_penalizacion():
    db = _db()
    return db.get_all(
        "SELECT tipo_penalizacion_id, nombre, valor_multa FROM tipos_penalizaciones"
    )


def obtener_penalizacion(penalty_id):
    db = _db()
    return db.get_one(
        "SELECT usuario_rut FROM usuarios_penalizaciones WHERE usuario_penalizado_id = %s",
        [penalty_id],
    )


def pagar_penalizacion(penalty_id) -> None:
    db = _db()
    db.execute(
        "UPDATE usuarios_penalizaciones SET pagada = 1 WHERE usuario_penalizado_id = %s",
        (penalty_id,),
    )


def obtener_usuario_penalizacion(cursor, penalty_id):
    cursor.execute(
        "SELECT usuario_rut FROM usuarios_penalizaciones WHERE usuario_penalizado_id = %s",
        [penalty_id],
    )
    return cursor.fetchone()


def eliminar_penalizacion(cursor, penalty_id) -> None:
    cursor.execute(
        "DELETE FROM usuarios_penalizaciones WHERE usuario_penalizado_id = %s",
        [penalty_id],
    )


def descontar_falta(cursor, usuario_rut) -> None:
    cursor.execute(
        "UPDATE usuarios SET contador_faltas = GREATEST(0, contador_faltas - 1) WHERE rut = %s",
        [usuario_rut],
    )


def obtener_faltas(cursor, usuario_rut) -> int:
    cursor.execute(
        "SELECT contador_faltas FROM usuarios WHERE rut = %s",
        [usuario_rut],
    )
    usuario_info = cursor.fetchone()
    return usuario_info["contador_faltas"] if usuario_info else 0


def obtener_valor_multa(cursor, tipo_id):
    cursor.execute(
        "SELECT valor_multa FROM tipos_penalizaciones WHERE tipo_penalizacion_id = %s",
        [tipo_id],
    )
    tipo_info = cursor.fetchone()
    return tipo_info["valor_multa"] if tipo_info else 0.0


def insertar_penalizacion(
    cursor,
    usuario_rut,
    tipo_id,
    monto_final,
    fecha,
) -> None:
    cursor.execute(
        "INSERT INTO usuarios_penalizaciones "
        "(usuario_rut, tipo_penalizacion_id, monto_cobrado, fecha, pagada) "
        "VALUES (%s, %s, %s, %s, 0)",
        [usuario_rut, tipo_id, monto_final, fecha],
    )


def incrementar_faltas(cursor, usuario_rut) -> None:
    cursor.execute(
        "UPDATE usuarios SET contador_faltas = contador_faltas + 1 WHERE rut = %s",
        [usuario_rut],
    )
