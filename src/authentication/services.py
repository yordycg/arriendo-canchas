"""Servicios de dominio para autenticación y registro."""

import logging

from authentication import repository

logger = logging.getLogger(__name__)


def buscar_usuario_login(usuario_login):
    return repository.buscar_usuario_login(usuario_login)


def registrar_auditoria(usuario_ingresado, estado_login, password_ingresada=None) -> None:
    try:
        repository.insertar_auditoria(
            usuario_ingresado,
            estado_login,
            password_ingresada,
        )
    except Exception:
        logger.exception("No se pudo guardar el registro de auditoría")


def registrar_intento_fallido(rut, nuevos_intentos) -> None:
    repository.actualizar_intentos_fallidos(rut, nuevos_intentos)
    if nuevos_intentos >= 3:
        repository.bloquear_usuario(rut)


def restablecer_intentos(rut) -> None:
    repository.restablecer_intentos_fallidos(rut)


def existe_rut(rut) -> bool:
    return repository.existe_rut(rut)


def existe_email(email) -> bool:
    return repository.existe_email(email)


def registrar_usuario(
    rut,
    nombres,
    apellido_p,
    apellido_m,
    email,
    password_hashed,
) -> None:
    repository.registrar_usuario(
        rut,
        nombres,
        apellido_p,
        apellido_m,
        email,
        password_hashed,
    )
