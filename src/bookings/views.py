import logging
from datetime import datetime, timedelta

from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from authentication.decorators import login_required_manual, role_required
from bookings.services import (
    BookingService,
    SlotUnavailableError,
    UserBlockedError,
    VipRequiredError,
)

logger = logging.getLogger(__name__)


@login_required_manual
@role_required(['Admin', 'Recepcionista'])
def booking_no_show(request, tipo, id):
    """
    Marca una reserva como No Asistida (ID: 4) y aplica una penalización automática.
    """
    service = BookingService()

    try:
        monto_final = service.registrar_no_show(tipo, id)
        if monto_final is None:
            return redirect('bookings:booking_list')

        return render(request, 'bookings/booking_list.html', {
            'reservas': service.listar_reservas(
                request.session.get("user_rut"),
                request.session.get("user_rol"),
            ),
            'sw_alert': {
                'type': 'success',
                'title': 'No Asistencia Registrada',
                'message': f'La reserva ha sido marcada como No Asistida. Se aplicó una multa de ${monto_final:,.0f} al usuario.',
                'redirect': reverse('bookings:booking_list')
            }
        })

    except Exception:
        logger.exception("Error al registrar no-show de la reserva")
        return redirect('bookings:booking_list')


@login_required_manual
def booking_list(request):
    context = {}
    service = BookingService()
    try:
        bookings = service.listar_reservas(
            request.session.get("user_rut"),
            request.session.get("user_rol"),
        )

        # Convertir timedeltas (mysql) a objetos time
        for b in bookings:
            if isinstance(b["hora"], timedelta):
                b["hora"] = (datetime.min + b["hora"]).time()
            if isinstance(b["hora_fin"], timedelta):
                b["hora_fin"] = (datetime.min + b["hora_fin"]).time()

        context = {"reservas": bookings}
        return render(request, "bookings/booking_list.html", context)
    except Exception:
        logger.exception("Error al cargar el listado de reservas")
        context = {
            "sw_alert": {
                "type": "error",
                "title": "Error del Sistema",
                "message": "No pudimos obtener el listado de reservas.",
            }
        }
        return render(request, "bookings/booking_list.html", context)


@login_required_manual
def booking_create(request):
    service = BookingService()
    user_rut = request.session.get("user_rut")
    user_rol = request.session.get("user_rol")
    is_staff = user_rol in ["Admin", "Recepcionista"]

    context = {"today": datetime.now().date(), "is_staff": is_staff}

    if request.method == "POST":
        recurso_id = request.POST.get("recurso_id")
        tipo = request.POST.get("tipo")
        fecha = request.POST.get("fecha")
        hora = request.POST.get("hora")
        hora_fin = request.POST.get("hora_fin")

        # Si es staff, puede haber elegido a otro usuario
        target_rut = request.POST.get("usuario_rut") if is_staff else user_rut
        if not target_rut:
            target_rut = user_rut

        try:
            precio_final = service.crear_reserva(
                recurso_id,
                tipo,
                fecha,
                hora,
                hora_fin,
                target_rut,
            )
            context = {
                "sw_alert": {
                    "type": "success",
                    "title": "¡Reserva Exitosa!",
                    "message": f"Total a pagar: ${precio_final:,.0f}",
                    "redirect": reverse("bookings:booking_list"),
                }
            }
            return render(request, "bookings/booking_form.html", context)
        except UserBlockedError:
            context = {
                "sw_alert": {
                    "type": "error",
                    "title": "Usuario Bloqueado",
                    "message": "Tienes 5 o más faltas vigentes. No puedes realizar nuevas reservas.",
                },
                **service.cargar_recursos(),
                "today": datetime.now().date(),
                "is_staff": is_staff,
            }
            return render(request, "bookings/booking_form.html", context)
        except VipRequiredError:
            context = {
                "sw_alert": {
                    "type": "warning",
                    "title": "Acceso Restringido",
                    "message": "Este quincho es exclusivo para niveles VIP o Socio.",
                },
                **service.cargar_recursos(),
                "today": datetime.now().date(),
                "is_staff": is_staff,
            }
            return render(request, "bookings/booking_form.html", context)
        except SlotUnavailableError:
            context = {
                "sw_alert": {
                    "type": "error",
                    "title": "No Disponible",
                    "message": "Lo sentimos, este horario ya no está disponible.",
                },
                **service.cargar_recursos(),
                "today": datetime.now().date(),
                "is_staff": is_staff,
            }
            return render(request, "bookings/booking_form.html", context)
        except Exception:
            logger.exception("Error al crear reserva")
            context = {
                "sw_alert": {
                    "type": "error",
                    "title": "Error",
                    "message": "No se pudo procesar la reserva.",
                },
                **service.cargar_recursos(),
                "today": datetime.now().date(),
                "is_staff": is_staff,
            }
            return render(request, "bookings/booking_form.html", context)

    context.update(service.cargar_recursos())
    return render(request, "bookings/booking_form.html", context)


@login_required_manual
def booking_cancel(request, tipo, id):
    """
    Cancela una reserva aplicando la regla de anticipación según membresía.
    Normal: 60 min / VIP-Socio: 30 min.
    """
    service = BookingService()
    user_rut = request.session.get("user_rut")
    user_rol = request.session.get("user_rol")

    try:
        msg = service.cancelar_reserva(tipo, id, user_rut, user_rol)
        if msg is None:
            return redirect("bookings:booking_list")

        context = {
            "reservas": service.listar_reservas(user_rut, user_rol),
            "sw_alert": {
                "type": "success",
                "title": "Cancelación",
                "message": msg,
                "redirect": reverse("bookings:booking_list"),
            },
        }
        return render(request, "bookings/booking_list.html", context)
    except Exception:
        logger.exception("Error al cancelar reserva")
        context = {
            "reservas": service.listar_reservas(user_rut, user_rol),
            "sw_alert": {
                "type": "error",
                "title": "Error",
                "message": "No se pudo procesar la cancelación.",
            },
        }
        return render(request, "bookings/booking_list.html", context)


@login_required_manual
def booking_pay(request, tipo, id):
    """
    Cambia el estado de una reserva a 'Pagada' (2).
    """
    service = BookingService()
    user_rut = request.session.get("user_rut")
    user_rol = request.session.get("user_rol")

    try:
        res = service.pagar_reserva(tipo, id, user_rut, user_rol)
        if res is None:
            return redirect("bookings:booking_list")

        context = {
            "reservas": service.listar_reservas(user_rut, user_rol),
            "sw_alert": {
                "type": "success",
                "title": "Pago Exitoso",
                "message": f"Se ha registrado el pago de la reserva por ${res['valor_pagado']:,.0f}.",
                "redirect": reverse("bookings:booking_list"),
            },
        }
        return render(request, "bookings/booking_list.html", context)

    except Exception:
        logger.exception("Error al pagar reserva")
        return redirect("bookings:booking_list")


@login_required_manual
def get_available_blocks(request):
    recurso_id = request.GET.get("recurso_id")
    tipo = request.GET.get("tipo")
    fecha = request.GET.get("fecha")
    duracion = int(request.GET.get("duracion", 1))

    if not all([recurso_id, tipo, fecha]):
        return JsonResponse({"error": "Faltan parámetros"}, status=400)

    service = BookingService()
    try:
        bloques = service.obtener_bloques_disponibles(
            recurso_id,
            tipo,
            fecha,
            duracion,
        )
        return JsonResponse({"bloques": bloques})
    except Exception as e:
        logger.exception("Error al obtener bloques disponibles")
        return JsonResponse({"error": str(e)}, status=500)
