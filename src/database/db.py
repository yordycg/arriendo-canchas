"""Adaptador de bajo nivel para MySQL.

Las vistas no deben importar este modulo: el acceso a datos vive en los
repositorios y servicios de dominio de cada app. Aqui solo se concentran la
conexion, las consultas parametrizadas y la lista blanca de tablas conocidas.
"""

from contextlib import contextmanager

import pymysql
from django.conf import settings

# Tablas reales definidas en src/database/sql/01_schema.sql. Cualquier
# identificador dinamico debe pasar por allowed_table() antes de llegar a SQL.
ALLOWED_TABLES = frozenset(
    {
        "estados_usuarios",
        "estados_reservas",
        "estados_quinchos",
        "roles",
        "membresias",
        "tipos_canchas",
        "tipos_penalizaciones",
        "canchas",
        "torneos",
        "usuarios",
        "quinchos",
        "reservas_canchas",
        "reservas_quinchos",
        "equipos",
        "equipos_usuarios",
        "partidos",
        "usuarios_penalizaciones",
        "auditoria_login",
    }
)


def allowed_table(table: str) -> str:
    """Valida y retorna un nombre de tabla perteneciente a la lista blanca."""
    if table not in ALLOWED_TABLES:
        raise ValueError(f"Tabla no permitida: {table!r}")
    return table


class DatabaseManager:
    def get_connection(self):
        return pymysql.connect(
            host=settings.DB_CONFIG["HOST"],
            user=settings.DB_CONFIG["USER"],
            password=settings.DB_CONFIG["PASSWORD"],
            database=settings.DB_CONFIG["NAME"],
            port=settings.DB_CONFIG["PORT"],
            charset='utf8mb4',
            # Mecanismo que permite ir fila x fila...
            # DictCursor: retorna los datos como diccionarios de python.
            cursorclass=pymysql.cursors.DictCursor,
        )

    @contextmanager
    def transaction(self):
        """
        Administrador de contexto para transacciones manuales.
        Permite ejecutar multiples consultas dentro de una sola transaccion
        garantizando el commit o rollback automatico.
        """
        connection = self.get_connection()
        cursor = connection.cursor()
        try:
            yield cursor
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    def execute(self, query, params=None):
        """Ejecutar una sola query."""
        # Conectarse a la db de mysql
        connection = self.get_connection()
        cursor = connection.cursor()

        # Procedimiento dentro de la db...
        cursor.execute(query, params)
        connection.commit()

        # Cerrar conexion de mysql
        cursor.close()
        connection.close()

    def exists(self, query, params=None):
        """Verificar si un registro existe."""
        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(query, params)
        # Obtener solo la 1era fila, y ya saber si existe un registro asociado.
        result = cursor.fetchone()

        cursor.close()
        connection.close()

        # Retornar el resultado sino esta vacio.
        return result is not None

    def get_all(self, query, params=None):
        """Retorna todas las filas."""
        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(query, params)
        # Obtener todos los datos...
        result = cursor.fetchall()

        cursor.close()
        connection.close()

        return result

    def get_one(self, query, params=None):
        """Retornar un registro."""
        connection = self.get_connection()
        cursor = connection.cursor()

        cursor.execute(query, params)
        result = cursor.fetchone()

        cursor.close()
        connection.close()

        return result
