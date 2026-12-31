"""Repositorio del dominio de usuarios."""

from database.db import DatabaseManager

_db = DatabaseManager


def listar_usuarios_activos():
    db = _db()
    query = """
        SELECT
            u.rut,
            u.nombres,
            u.apellido_p,
            u.apellido_m,
            u.sexo,
            u.telefono,
            u.email,
            eu.nombre as estado_usuario,
            r.nombre as rol,
            COALESCE(m.nombre, 'Sin Membresia') AS membresia -- COALESCE por si es NULL
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.rol_id
        JOIN estados_usuarios eu ON u.estado_usuario_id = eu.estado_usuario_id
        LEFT JOIN membresias m ON u.membresia_id = m.membresia_id
        WHERE u.is_active = 1; -- Solo usuarios activos
    """
    return db.get_all(query)


def listar_roles():
    db = _db()
    return db.get_all("SELECT rol_id, nombre FROM roles;")


def listar_estados_usuarios():
    db = _db()
    return db.get_all("SELECT estado_usuario_id, nombre FROM estados_usuarios;")


def listar_membresias():
    db = _db()
    return db.get_all("SELECT membresia_id, nombre FROM membresias;")


def existe_rut(rut) -> bool:
    db = _db()
    return db.exists("SELECT * FROM usuarios WHERE rut = %s;", (rut,))


def crear_usuario(params) -> None:
    db = _db()
    query = """
        INSERT INTO usuarios
        (rut, nombres, apellido_p, apellido_m, email, password, sexo, telefono, estado_usuario_id, rol_id, membresia_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);
    """
    db.execute(query, params)


def eliminar_usuario(rut) -> None:
    db = _db()
    db.execute("UPDATE usuarios SET is_active = 0 WHERE rut = %s;", (rut,))


def actualizar_usuario_con_password(params) -> None:
    db = _db()
    query = """
        UPDATE usuarios
        SET nombres=%s, apellido_p=%s, apellido_m=%s,
        email=%s, sexo=%s, telefono=%s,
        estado_usuario_id=%s, rol_id=%s, membresia_id=%s,
        password=%s
        WHERE rut=%s;
    """
    db.execute(query, params)


def actualizar_usuario_sin_password(params) -> None:
    db = _db()
    query = """
        UPDATE usuarios
        SET nombres=%s, apellido_p=%s, apellido_m=%s,
        email=%s, sexo=%s, telefono=%s,
        estado_usuario_id=%s, rol_id=%s, membresia_id=%s
        WHERE rut=%s;
    """
    db.execute(query, params)


def obtener_usuario(rut):
    db = _db()
    query = """
        SELECT * FROM usuarios
        WHERE rut = %s;
    """
    return db.get_one(query, (rut,))


def obtener_perfil(rut):
    db = _db()
    query = """
        SELECT
            u.rut, u.nombres, u.apellido_p, u.apellido_m,
            u.email, u.telefono, u.password,
            r.nombre as rol, m.nombre as membresia
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.rol_id
        LEFT JOIN membresias m ON u.membresia_id = m.membresia_id
        WHERE u.rut = %s
    """
    return db.get_one(query, (rut,))


def email_en_uso(email, rut_excluir):
    db = _db()
    return db.get_one(
        "SELECT rut FROM usuarios WHERE email = %s AND rut != %s",
        (email, rut_excluir),
    )


def actualizar_perfil_con_password(telefono, email, password_hashed, rut) -> None:
    db = _db()
    db.execute(
        "UPDATE usuarios SET telefono = %s, email = %s, password = %s WHERE rut = %s",
        (telefono, email, password_hashed, rut),
    )


def actualizar_perfil_sin_password(telefono, email, rut) -> None:
    db = _db()
    db.execute(
        "UPDATE usuarios SET telefono = %s, email = %s WHERE rut = %s",
        (telefono, email, rut),
    )
