"""Repositorio del dominio de autenticación y registro."""

from database.db import DatabaseManager

_db = DatabaseManager


def buscar_usuario_login(usuario_login):
    db = _db()
    query = """
        SELECT
            rut,
            nombres,
            CONCAT(apellido_p, ' ', apellido_m) AS apellidos,
            email,
            password,
            intentos_fallidos,
            estado_usuario_id,
            r.nombre AS rol_nombre,
            m.nombre AS membresia_nombre
        FROM usuarios u
        INNER JOIN roles r ON u.rol_id = r.rol_id
        LEFT JOIN membresias m ON u.membresia_id = m.membresia_id
        WHERE (u.email = %s OR u.rut = %s) AND u.is_active = 1;
    """
    return db.get_one(query, (usuario_login, usuario_login))


def insertar_auditoria(usuario_ingresado, estado_login, password_ingresada=None) -> None:
    db = _db()
    query = """
        INSERT INTO auditoria_login
        (usuario, estado_login, password_ingresada)
        VALUES (%s, %s, %s);
    """
    db.execute(query, (usuario_ingresado, estado_login, password_ingresada))


def actualizar_intentos_fallidos(rut, intentos) -> None:
    db = _db()
    query = """
        UPDATE usuarios
        SET intentos_fallidos = %s
        WHERE rut = %s;
    """
    db.execute(query, (intentos, rut))


def bloquear_usuario(rut) -> None:
    db = _db()
    query = """
        UPDATE usuarios
        SET estado_usuario_id = 4
        WHERE rut = %s;
    """
    db.execute(query, (rut,))


def restablecer_intentos_fallidos(rut) -> None:
    db = _db()
    query = """
        UPDATE usuarios
        SET intentos_fallidos = 0
        WHERE rut = %s;
    """
    db.execute(query, (rut,))


def existe_rut(rut) -> bool:
    db = _db()
    return db.exists('SELECT rut FROM usuarios WHERE rut = %s;', (rut,))


def existe_email(email) -> bool:
    db = _db()
    return db.exists('SELECT email FROM usuarios WHERE email = %s;', (email,))


def registrar_usuario(
    rut,
    nombres,
    apellido_p,
    apellido_m,
    email,
    password_hashed,
) -> None:
    db = _db()
    query = """
        INSERT INTO usuarios
        (rut, nombres, apellido_p, apellido_m, email, password, estado_usuario_id, rol_id, membresia_id)
        VALUES (%s, %s, %s, %s, %s, %s, 1, 3, 1)
    """
    db.execute(
        query,
        (rut, nombres, apellido_p, apellido_m, email, password_hashed),
    )
