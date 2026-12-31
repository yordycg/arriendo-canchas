"""Servicios de dominio para reservas de canchas y quinchos."""

from datetime import datetime, time, timedelta

from django.utils import timezone

from bookings.repository import BookingRepository, resource_spec

STAFF_ROLES = ("Admin", "Recepcionista")


class BookingError(Exception):
    """Error base de dominio para operaciones de reserva."""


class UserBlockedError(BookingError):
    """El usuario acumulo 5 o mas faltas vigentes."""


class VipRequiredError(BookingError):
    """El quincho exige membresia VIP o Socio."""


class SlotUnavailableError(BookingError):
    """El bloque horario ya esta reservado."""


class BookingService:
    """Coordina las reglas de negocio de reservas sobre el repositorio."""

    def __init__(self, repository: BookingRepository | None = None):
        self.repository = repository if repository is not None else BookingRepository()

    def listar_reservas(self, user_rut: str | None, user_rol: str | None):
        is_staff = user_rol in STAFF_ROLES
        return self.repository.listar_reservas(user_rut=user_rut, is_staff=is_staff)

    def cargar_recursos(self) -> dict:
        return {
            "canchas": self.repository.listar_canchas_activas(),
            "quinchos": self.repository.listar_quinchos_activos(),
        }

    def crear_reserva(
        self,
        recurso_id,
        tipo: str,
        fecha: str,
        hora: str,
        hora_fin: str,
        target_rut: str,
    ):
        resource_spec(tipo)

        user_data = self.repository.obtener_usuario_para_reserva(target_rut)
        if user_data["contador_faltas"] >= 5:
            raise UserBlockedError

        if tipo == "Quincho":
            quincho = self.repository.obtener_quincho_vip(recurso_id)
            if quincho["solo_vip"] and (
                not user_data["membresia_id"] or user_data["membresia_id"] == 1
            ):
                raise VipRequiredError

        if self.repository.existe_reserva(tipo, recurso_id, fecha, hora):
            raise SlotUnavailableError

        res_info = self.repository.obtener_precio_recurso(tipo, recurso_id)

        h_ini = datetime.strptime(hora, "%H:%M")
        h_fin = datetime.strptime(hora_fin, "%H:%M")
        horas_total = (h_fin - h_ini).total_seconds() / 3600

        precio_base = (
            float(res_info["precio"]) * horas_total
            if tipo == "Cancha"
            else float(res_info["precio"])
        )

        memb_info = self.repository.obtener_descuento_usuario(target_rut)
        precio_final = precio_base * (1 - (memb_info["descuento"] / 100))

        self.repository.insertar_reserva(
            tipo,
            fecha,
            hora,
            hora_fin,
            precio_final,
            recurso_id,
            target_rut,
        )
        return precio_final

    def cancelar_reserva(
        self,
        tipo: str,
        booking_id: int,
        user_rut: str | None,
        user_rol: str | None,
    ) -> str | None:
        res = self.repository.obtener_reserva_con_membresia(tipo, booking_id)
        if not res or (
            res["usuario_rut"] != user_rut and user_rol not in STAFF_ROLES
        ):
            return None

        res_hora = res["hora"]
        if isinstance(res_hora, timedelta):
            res_hora = (datetime.min + res_hora).time()
        res_datetime = datetime.combine(res["fecha"], res_hora)
        minutos_faltantes = (res_datetime - datetime.now()).total_seconds() / 60

        es_premium = res["membresia_id"] in [2, 3]
        umbral = 30 if es_premium else 60
        is_staff = user_rol in STAFF_ROLES

        with self.repository.transaction() as cursor:
            self.repository.actualizar_estado_con_cursor(cursor, tipo, booking_id, 3)

            if minutos_faltantes < umbral and not is_staff:
                usuario_rut = res["usuario_rut"]
                faltas_actuales = self.repository.obtener_faltas(cursor, usuario_rut)
                valor_base = float(self.repository.obtener_valor_multa(cursor, 2))
                monto_final = self._calcular_multa(valor_base, faltas_actuales + 1)

                self.repository.incrementar_faltas(cursor, usuario_rut)
                self.repository.insertar_penalizacion(
                    cursor,
                    usuario_rut,
                    2,
                    monto_final,
                    datetime.now().date(),
                )
                msg = f"Cancelación fuera de plazo ({umbral} min). Se ha aplicado una penalización."
            elif is_staff and minutos_faltantes < umbral:
                msg = "Reserva cancelada por personal administrativo (sin penalización)."
            else:
                msg = "Reserva cancelada exitosamente sin penalización."

        return msg

    def registrar_no_show(self, tipo: str, booking_id: int):
        res = self.repository.obtener_reserva_basica(tipo, booking_id)
        if not res:
            return None

        usuario_rut = res["usuario_rut"]
        with self.repository.transaction() as cursor:
            self.repository.actualizar_estado_con_cursor(cursor, tipo, booking_id, 4)
            faltas_actuales = self.repository.obtener_faltas(cursor, usuario_rut)
            valor_base = float(self.repository.obtener_valor_multa(cursor, 1))
            monto_final = self._calcular_multa(valor_base, faltas_actuales + 1)

            self.repository.insertar_penalizacion(
                cursor,
                usuario_rut,
                1,
                monto_final,
                datetime.now().date(),
            )
            self.repository.incrementar_faltas(cursor, usuario_rut)

        return monto_final

    def pagar_reserva(
        self,
        tipo: str,
        booking_id: int,
        user_rut: str | None,
        user_rol: str | None,
    ):
        res = self.repository.obtener_reserva_con_membresia(tipo, booking_id)
        if not res or (
            res["usuario_rut"] != user_rut and user_rol not in STAFF_ROLES
        ):
            return None
        if res["estado_id"] != 1:
            return None

        self.repository.actualizar_estado_reserva(tipo, booking_id, 2)
        return res

    def obtener_bloques_disponibles(
        self,
        recurso_id,
        tipo: str,
        fecha: str,
        duracion: int = 1,
    ) -> list[dict]:
        fecha_obj = datetime.strptime(fecha, "%Y-%m-%d").date()
        now = timezone.localtime(timezone.now())
        is_today = fecha_obj == now.date()
        current_hour = now.hour
        weekday = fecha_obj.weekday()

        reservas = self.repository.listar_reservas_por_recurso_y_fecha(
            tipo, recurso_id, fecha
        )

        def to_sec(t):
            if isinstance(t, timedelta):
                return t.total_seconds()
            if isinstance(t, time):
                return t.hour * 3600 + t.minute * 60
            return 0

        def is_occupied(inicio_s, fin_s):
            for res in reservas:
                if inicio_s < to_sec(res["hora_fin"]) and fin_s > to_sec(res["hora"]):
                    return True
            return False

        bloques = []
        for h in range(8, 23):
            if is_today and h <= current_hour:
                continue

            if weekday < 5:
                if h == 13:
                    continue
                if duracion == 2 and h == 12:
                    continue

            if duracion == 2 and h > 21:
                break

            inicio_s = h * 3600
            fin_s = (h + duracion) * 3600

            if not is_occupied(inicio_s, fin_s):
                bloques.append(
                    {
                        "inicio": f"{h:02d}:00",
                        "fin": f"{(h + duracion):02d}:00",
                    }
                )
        return bloques

    @staticmethod
    def _calcular_multa(valor_base: float, nueva_cantidad_faltas: int) -> float:
        recargo = 0.0
        if nueva_cantidad_faltas >= 5:
            recargo = 1.0
        elif nueva_cantidad_faltas >= 3:
            recargo = 0.5
        return valor_base + (valor_base * recargo)
