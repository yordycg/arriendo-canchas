"""Servicios de dominio para usuarios y perfiles."""

from users import repository


def listar_usuarios():
    return repository.listar_usuarios_activos()


def obtener_dropdowns() -> dict:
    return {
        "roles": repository.listar_roles(),
        "estados": repository.listar_estados_usuarios(),
        "membresias": repository.listar_membresias(),
    }


def existe_rut(rut) -> bool:
    return repository.existe_rut(rut)


def crear_usuario(
    rut,
    nombres,
    apellido_p,
    apellido_m,
    email,
    password_hashed,
    sexo,
    telefono,
    estado_usuario_id,
    rol_id,
    membresia_id,
) -> None:
    repository.crear_usuario(
        (
            rut,
            nombres,
            apellido_p,
            apellido_m,
            email,
            password_hashed,
            sexo,
            telefono,
            estado_usuario_id,
            rol_id,
            membresia_id,
        )
    )


def eliminar_usuario(rut) -> None:
    repository.eliminar_usuario(rut)


def actualizar_usuario(
    rut,
    nombres,
    apellido_p,
    apellido_m,
    email,
    sexo,
    telefono,
    estado_usuario_id,
    rol_id,
    membresia_id,
    password_hashed=None,
) -> None:
    if password_hashed:
        repository.actualizar_usuario_con_password(
            (
                nombres,
                apellido_p,
                apellido_m,
                email,
                sexo,
                telefono,
                estado_usuario_id,
                rol_id,
                membresia_id,
                password_hashed,
                rut,
            )
        )
    else:
        repository.actualizar_usuario_sin_password(
            (
                nombres,
                apellido_p,
                apellido_m,
                email,
                sexo,
                telefono,
                estado_usuario_id,
                rol_id,
                membresia_id,
                rut,
            )
        )


def obtener_usuario(rut):
    return repository.obtener_usuario(rut)


def obtener_perfil(rut):
    return repository.obtener_perfil(rut)


def email_en_uso(email, rut_excluir):
    return repository.email_en_uso(email, rut_excluir)


def actualizar_perfil(
    telefono,
    email,
    rut,
    password_hashed=None,
) -> None:
    if password_hashed:
        repository.actualizar_perfil_con_password(
            telefono,
            email,
            password_hashed,
            rut,
        )
    else:
        repository.actualizar_perfil_sin_password(telefono, email, rut)
