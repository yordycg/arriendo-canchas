"""Servicios de dominio para penalizaciones."""

from penalties import repository


def listar_penalizaciones():
    return repository.listar_penalizaciones()


def listar_mis_penalizaciones(usuario_rut):
    return repository.listar_penalizaciones_usuario(usuario_rut)


def obtener_datos_formulario() -> dict:
    return {
        "usuarios": repository.listar_usuarios_clientes_activos(),
        "tipos": repository.listar_tipos_penalizacion(),
    }


def crear_penalizacion(usuario_rut, tipo_id, fecha) -> None:
    with repository.transaction() as cursor:
        faltas_actuales = repository.obtener_faltas(cursor, usuario_rut)
        valor_base = float(repository.obtener_valor_multa(cursor, tipo_id))
        monto_final = _calcular_multa(valor_base, faltas_actuales + 1)

        repository.insertar_penalizacion(
            cursor,
            usuario_rut,
            tipo_id,
            monto_final,
            fecha,
        )
        repository.incrementar_faltas(cursor, usuario_rut)


def obtener_penalizacion(penalty_id):
    return repository.obtener_penalizacion(penalty_id)


def pagar_penalizacion(penalty_id) -> None:
    repository.pagar_penalizacion(penalty_id)


def eliminar_penalizacion(penalty_id) -> None:
    rut_result = repository.obtener_penalizacion(penalty_id)
    with repository.transaction() as cursor:
        repository.eliminar_penalizacion(cursor, penalty_id)
        if rut_result:
            repository.descontar_falta(cursor, rut_result["usuario_rut"])


def _calcular_multa(valor_base: float, nueva_cantidad_faltas: int) -> float:
    recargo = 0.0
    if nueva_cantidad_faltas >= 5:
        recargo = 1.0
    elif nueva_cantidad_faltas >= 3:
        recargo = 0.5
    return valor_base + (valor_base * recargo)
