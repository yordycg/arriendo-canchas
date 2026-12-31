from contextlib import contextmanager
from datetime import datetime, time, timedelta
from pathlib import Path
import re
from unittest.mock import patch

from django.test import SimpleTestCase
from django.utils import timezone

from bookings.repository import BookingRepository, resource_spec
from bookings.services import (
    BookingService,
    SlotUnavailableError,
    UserBlockedError,
    VipRequiredError,
)
from database.db import allowed_table


class FakeDB:
    def __init__(self):
        self.calls = []

    def get_all(self, query, params=None):
        self.calls.append(("get_all", query, params))
        return []

    def get_one(self, query, params=None):
        self.calls.append(("get_one", query, params))
        return {}

    def exists(self, query, params=None):
        self.calls.append(("exists", query, params))
        return False

    def execute(self, query, params=None):
        self.calls.append(("execute", query, params))


class ViewBoundaryTests(SimpleTestCase):
    def test_views_do_not_import_database_manager_or_embed_sql(self):
        views = sorted(Path(__file__).resolve().parents[1].glob("*/views.py"))
        self.assertTrue(views)
        forbidden = re.compile(
            r"from database|DatabaseManager|\b(SELECT|INSERT INTO|UPDATE|DELETE FROM)\b"
        )
        for view in views:
            content = view.read_text(encoding="utf-8")
            self.assertIsNone(
                forbidden.search(content),
                msg=f"SQL o acceso directo a DB encontrado en {view}",
            )


class WhitelistTests(SimpleTestCase):
    def test_allowed_table_accepts_schema_tables(self):
        self.assertEqual(allowed_table("reservas_canchas"), "reservas_canchas")
        self.assertEqual(allowed_table("reservas_quinchos"), "reservas_quinchos")

    def test_allowed_table_rejects_unknown_and_injected_names(self):
        with self.assertRaises(ValueError):
            allowed_table("reservas_canchas; DROP TABLE usuarios")
        with self.assertRaises(ValueError):
            allowed_table("tabla_inventada")

    def test_resource_spec_maps_whitelisted_booking_tables(self):
        self.assertEqual(resource_spec("Cancha")["table"], "reservas_canchas")
        self.assertEqual(resource_spec("Quincho")["table"], "reservas_quinchos")
        with self.assertRaises(ValueError):
            resource_spec("Cancha'; DROP TABLE usuarios; --")


class BookingRepositoryTests(SimpleTestCase):
    def setUp(self):
        self.db = FakeDB()
        self.repository = BookingRepository(db=self.db)

    def test_listar_reservas_filters_by_user_with_bound_parameters(self):
        self.repository.listar_reservas(user_rut="11.111.111-1", is_staff=False)
        _, query, params = self.db.calls[0]
        self.assertEqual(params, ["11.111.111-1", "11.111.111-1"])
        self.assertIn("WHERE rc.usuario_rut = %s", query)
        self.assertIn("WHERE rq.usuario_rut = %s", query)
        self.assertNotIn("11.111.111-1", query)

    def test_listar_reservas_staff_does_not_bind_user(self):
        self.repository.listar_reservas(user_rut="11.111.111-1", is_staff=True)
        _, query, params = self.db.calls[0]
        self.assertIsNone(params)
        self.assertNotIn("usuario_rut = %s", query)

    def test_existe_reserva_uses_whitelisted_table_and_params(self):
        self.repository.existe_reserva("Cancha", 4, "2030-01-07", "10:00")
        _, query, params = self.db.calls[0]
        self.assertIn("FROM reservas_canchas", query)
        self.assertIn("cancha_id = %s", query)
        self.assertEqual(params, [4, "2030-01-07", "10:00"])

    def test_obtener_reserva_basica_rejects_non_whitelisted_type(self):
        with self.assertRaises(ValueError):
            self.repository.obtener_reserva_basica("Otro", 1)
        self.assertEqual(self.db.calls, [])

    def test_insertar_reserva_binds_all_values(self):
        self.repository.insertar_reserva(
            "Quincho",
            "2030-01-07",
            "10:00",
            "11:00",
            8500,
            2,
            "22.222.222-2",
        )
        _, query, params = self.db.calls[0]
        self.assertIn("INSERT INTO reservas_quinchos", query)
        self.assertIn("%s", query)
        self.assertNotIn("22.222.222-2", query)
        self.assertEqual(
            params,
            ["2030-01-07", "10:00", "11:00", 8500, 2, "22.222.222-2"],
        )

    def test_transaction_queries_use_cursor_and_params(self):
        cursor = FakeDB()
        cursor.fetchone = lambda: {"contador_faltas": 2}
        self.repository.obtener_faltas(cursor, "22.222.222-2")
        _, query, params = cursor.calls[0]
        self.assertEqual(query, "SELECT contador_faltas FROM usuarios WHERE rut = %s")
        self.assertEqual(params, ["22.222.222-2"])


class FakeCursor:
    def __init__(self, fetchone_value=None):
        self.fetchone_value = fetchone_value
        self.executed = []

    def execute(self, query, params=None):
        self.executed.append((query, params))

    def fetchone(self):
        return self.fetchone_value


class FakeRepository:
    def __init__(self):
        self.user_data = {"contador_faltas": 0, "membresia_id": 2}
        self.quincho = {"solo_vip": False}
        self.available = False
        self.price = {"precio": 10000}
        self.discount = {"descuento": 15}
        self.reserva = None
        self.booking_time = time(10, 0)
        self.booking_date = timezone.localdate()
        self.booking_membership = 1
        self.booking_state = 1
        self.booking_user = "22.222.222-2"
        self.booking_value = 10000
        self.cursor = FakeCursor()
        self.faltas = 0
        self.multa = 5000
        self.calls = []

    @contextmanager
    def transaction(self):
        self.calls.append(("transaction",))
        yield self.cursor

    def listar_reservas(self, user_rut=None, is_staff=False):
        self.calls.append(("listar_reservas", user_rut, is_staff))
        return []

    def listar_canchas_activas(self):
        return [{"id": 1}]

    def listar_quinchos_activos(self):
        return [{"id": 2}]

    def obtener_usuario_para_reserva(self, rut):
        return self.user_data

    def obtener_quincho_vip(self, quincho_id):
        return self.quincho

    def existe_reserva(self, tipo, recurso_id, fecha, hora):
        return self.available

    def obtener_precio_recurso(self, tipo, recurso_id):
        return self.price

    def obtener_descuento_usuario(self, rut):
        return self.discount

    def insertar_reserva(self, *args):
        self.calls.append(("insertar_reserva", args))

    def obtener_reserva_con_membresia(self, tipo, booking_id):
        if self.reserva is None:
            return None
        return self.reserva

    def obtener_reserva_basica(self, tipo, booking_id):
        if self.reserva is None:
            return None
        return self.reserva

    def actualizar_estado_reserva(self, tipo, booking_id, estado_id):
        self.calls.append(("actualizar_estado_reserva", tipo, booking_id, estado_id))

    def actualizar_estado_con_cursor(self, cursor, tipo, booking_id, estado_id):
        self.calls.append(("actualizar_estado", tipo, booking_id, estado_id))

    def obtener_faltas(self, cursor, usuario_rut):
        self.calls.append(("obtener_faltas", usuario_rut))
        return self.faltas

    def obtener_valor_multa(self, cursor, tipo_penalizacion_id):
        self.calls.append(("obtener_valor_multa", tipo_penalizacion_id))
        return self.multa

    def insertar_penalizacion(self, cursor, usuario_rut, tipo_id, monto, fecha):
        self.calls.append(
            ("insertar_penalizacion", usuario_rut, tipo_id, monto, fecha)
        )

    def incrementar_faltas(self, cursor, usuario_rut):
        self.calls.append(("incrementar_faltas", usuario_rut))

    def listar_reservas_por_recurso_y_fecha(self, tipo, recurso_id, fecha):
        return []


class BookingServiceTests(SimpleTestCase):
    def setUp(self):
        self.repository = FakeRepository()
        self.service = BookingService(repository=self.repository)

    def _reserva(self, hora, fecha=None, membresia=1):
        return {
            "usuario_rut": "22.222.222-2",
            "hora": hora,
            "fecha": fecha or timezone.localdate(),
            "membresia_id": membresia,
            "estado_id": self.repository.booking_state,
            "valor_pagado": self.repository.booking_value,
        }

    def test_crear_reserva_rechaza_tipo_fuera_de_lista_blanca(self):
        with self.assertRaises(ValueError):
            self.service.crear_reserva(
                1, "TipoInventado", "2030-01-07", "10:00", "11:00", "22.222.222-2"
            )

    def test_crear_reserva_rechaza_usuario_con_cinco_faltas(self):
        self.repository.user_data = {"contador_faltas": 5, "membresia_id": 2}
        with self.assertRaises(UserBlockedError):
            self.service.crear_reserva(
                1, "Cancha", "2030-01-07", "10:00", "11:00", "22.222.222-2"
            )

    def test_crear_reserva_rechaza_quincho_vip_para_membresia_normal(self):
        self.repository.user_data = {"contador_faltas": 0, "membresia_id": 1}
        self.repository.quincho = {"solo_vip": True}
        with self.assertRaises(VipRequiredError):
            self.service.crear_reserva(
                2, "Quincho", "2030-01-07", "10:00", "11:00", "22.222.222-2"
            )

    def test_crear_reserva_rechaza_bloque_ocupado(self):
        self.repository.available = True
        with self.assertRaises(SlotUnavailableError):
            self.service.crear_reserva(
                1, "Cancha", "2030-01-07", "10:00", "11:00", "22.222.222-2"
            )

    def test_crear_reserva_aplica_descuento_y_persiste_parametros(self):
        precio = self.service.crear_reserva(
            1, "Cancha", "2030-01-07", "10:00", "11:00", "22.222.222-2"
        )
        self.assertEqual(precio, 8500.0)
        insert_calls = [c for c in self.repository.calls if c[0] == "insertar_reserva"]
        self.assertEqual(
            insert_calls[0][1],
            ("Cancha", "2030-01-07", "10:00", "11:00", 8500.0, 1, "22.222.222-2"),
        )

    def test_no_show_aplica_recargo_progresivo_y_transacciona(self):
        self.repository.reserva = {
            "usuario_rut": "22.222.222-2",
            "fecha": timezone.localdate(),
        }
        self.repository.faltas = 2  # nueva cantidad = 3 -> recargo 50%
        self.repository.multa = 5000
        monto = self.service.registrar_no_show("Cancha", 7)
        self.assertEqual(monto, 7500.0)
        self.assertIn(("actualizar_estado", "Cancha", 7, 4), self.repository.calls)
        penalty = [
            c for c in self.repository.calls if c[0] == "insertar_penalizacion"
        ][0]
        self.assertEqual(penalty[2], 1)
        self.assertEqual(penalty[3], 7500.0)
        self.assertIn(("incrementar_faltas", "22.222.222-2"), self.repository.calls)

    def test_cancelacion_tardia_aplica_penalizacion(self):
        inicio = datetime.now() + timedelta(minutes=10)
        self.repository.reserva = self._reserva(inicio.time(), inicio.date(), 1)
        msg = self.service.cancelar_reserva(
            "Cancha", 7, "22.222.222-2", "Cliente"
        )
        self.assertIn("Cancelación fuera de plazo (60 min)", msg)
        self.assertIn(
            ("actualizar_estado", "Cancha", 7, 3),
            self.repository.calls,
        )
        penalty = [
            c for c in self.repository.calls if c[0] == "insertar_penalizacion"
        ][0]
        self.assertEqual(penalty[2], 2)
        self.assertEqual(penalty[3], 5000.0)

    def test_cancelacion_fuera_de_plazo_sin_penalizacion(self):
        inicio = datetime.now() + timedelta(hours=2)
        self.repository.reserva = self._reserva(inicio.time(), inicio.date(), 1)
        msg = self.service.cancelar_reserva(
            "Cancha", 7, "22.222.222-2", "Cliente"
        )
        self.assertEqual(msg, "Reserva cancelada exitosamente sin penalización.")
        self.assertFalse(
            any(c[0] == "insertar_penalizacion" for c in self.repository.calls)
        )

    def test_cancelacion_staff_no_penaliza(self):
        inicio = datetime.now() + timedelta(minutes=5)
        self.repository.reserva = self._reserva(inicio.time(), inicio.date(), 1)
        msg = self.service.cancelar_reserva(
            "Cancha", 7, "22.222.222-2", "Recepcionista"
        )
        self.assertIn("personal administrativo", msg)
        self.assertFalse(
            any(c[0] == "insertar_penalizacion" for c in self.repository.calls)
        )

    def test_pagar_reserva_solo_cambia_estado_pendiente(self):
        self.repository.reserva = self._reserva(time(10, 0))
        resultado = self.service.pagar_reserva(
            "Cancha", 7, "22.222.222-2", "Cliente"
        )
        self.assertIsNotNone(resultado)
        self.assertIn(
            ("actualizar_estado_reserva", "Cancha", 7, 2),
            self.repository.calls,
        )

    def test_pagar_reserva_no_toca_reserva_pagada(self):
        self.repository.reserva = self._reserva(time(10, 0))
        self.repository.reserva["estado_id"] = 2
        resultado = self.service.pagar_reserva(
            "Cancha", 7, "22.222.222-2", "Cliente"
        )
        self.assertIsNone(resultado)
        self.assertFalse(
            any(c[0] == "actualizar_estado_reserva" for c in self.repository.calls)
        )

    def test_bloques_disponibles_excluyen_horas_ocupadas_y_colacion(self):
        # 2099-01-05 es lunes; no es hoy, por lo que no filtra horas pasadas.
        with patch("bookings.services.timezone.localtime") as localtime:
            localtime.return_value = timezone.make_aware(
                datetime(2099, 1, 5, 0, 0)
            )
            bloques = self.service.obtener_bloques_disponibles(
                1, "Cancha", "2099-01-05", 1
            )
        inicios = [b["inicio"] for b in bloques]
        self.assertNotIn("13:00", inicios)
        self.assertIn("08:00", inicios)
        self.assertIn("22:00", inicios)
