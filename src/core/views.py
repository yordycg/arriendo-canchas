import logging
from datetime import datetime

from django.shortcuts import render
from django.http import JsonResponse
from authentication.decorators import login_required_manual, role_required
from core import services

logger = logging.getLogger(__name__)


@login_required_manual
def session_keep_alive(request):
    """
    Vista AJAX para refrescar la sesión del usuario.
    - Accede a la session, y Django la marca como modificada y actualiza el 'expire_date'
    """
    request.session['last_touch'] = str(datetime.now())
    return JsonResponse({'status': 'ok'})


@role_required(['Admin'])
@login_required_manual
def admin_view(request):
    context = {}
    try:
        context = services.obtener_estadisticas_admin()
    except Exception:
        logger.exception("Error al cargar dashboard admin")

    return render(request, 'core/dashboards/admin.html', context)


@role_required(['Recepcionista'])
@login_required_manual
def recepcion_view(request):
    context = {}
    try:
        # Consultar las próximas 5 reservas de HOY (Canchas + Quinchos)
        reservas_hoy = services.listar_reservas_de_hoy()

        context = {
            'reservas_hoy': reservas_hoy
        }
    except Exception:
        logger.exception("Error al cargar dashboard recepcionista")

    return render(request, 'core/dashboards/recepcionista.html', context)


@role_required(['Cliente'])
@login_required_manual
def cliente_view(request):
    user_rut = request.session.get('user_rut')
    context = {}
    try:
        # Consultar la PRÓXIMA reserva (Cancha o Quincho) del usuario logueado
        proxima_reserva = services.obtener_proxima_reserva(user_rut)

        context = {
            'proxima_reserva': proxima_reserva
        }
    except Exception:
        logger.exception("Error al cargar dashboard cliente")

    return render(request, 'core/dashboards/cliente.html', context)
