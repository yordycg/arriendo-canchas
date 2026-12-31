import logging

from django.shortcuts import render, redirect
from django.urls import reverse
from authentication.decorators import login_required_manual, role_required
from penalties import services

logger = logging.getLogger(__name__)


def get_penalties_data():
    return services.listar_penalizaciones()


@login_required_manual
@role_required(['Admin', 'Recepcionista'])
def penalty_list(request):
    context = {}
    try:
        context = {
            'penalizaciones': get_penalties_data()
        }
    except Exception:
        logger.exception("Error al cargar penalizaciones")
        context = {
            'sw_alert': {
                'type': 'error',
                'title': 'Error',
                'message': 'No se pudo cargar el listado de penalizaciones.'
            }
        }
    return render(request, 'penalties/penalty_list.html', context)


@login_required_manual
@role_required(['Admin', 'Recepcionista'])
def penalty_create(request):
    context = {}

    if request.method == 'POST':
        usuario_rut = request.POST.get('usuario_rut')
        tipo_id = request.POST.get('tipo_penalizacion_id')
        fecha = request.POST.get('fecha')

        try:
            services.crear_penalizacion(usuario_rut, tipo_id, fecha)

            context = {
                'sw_alert': {
                    'type': 'success',
                    'title': 'Penalización Creada',
                    'message': 'La penalización ha sido registrada con el recargo correspondiente.',
                    'redirect': reverse('penalties:penalty_list')
                }
            }
            return render(request, 'penalties/penalty_form.html', context)
        except Exception:
            logger.exception("Error al crear penalización")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error',
                    'message': 'No se pudo crear la penalización.'
                }
            }

    try:
        context = services.obtener_datos_formulario()
    except Exception:
        logger.exception("Error al cargar datos del formulario de penalización")

    return render(request, 'penalties/penalty_form.html', context)


@login_required_manual
def penalty_pay(request, penalty_id):
    user_rut = request.session.get('user_rut')
    user_rol = request.session.get('user_rol')
    context = {}

    try:
        # Verificar permisos y propiedad
        penalty_info = services.obtener_penalizacion(penalty_id)
        if not penalty_info:
            return redirect('penalties:penalty_list' if user_rol in ['Admin', 'Recepcionista'] else 'penalties:my_penalties')

        if user_rol not in ['Admin', 'Recepcionista'] and penalty_info['usuario_rut'] != user_rut:
            # Si es cliente pero la multa no es suya
            return redirect('penalties:my_penalties')

        # Registrar el pago
        services.pagar_penalizacion(penalty_id)

        is_staff = user_rol in ['Admin', 'Recepcionista']
        redirect_url = reverse('penalties:penalty_list') if is_staff else reverse(
            'penalties:my_penalties')

        context = {
            'penalizaciones': get_penalties_data() if is_staff else services.listar_mis_penalizaciones(user_rut),
            'sw_alert': {
                'type': 'success',
                'title': 'Pago Registrado',
                'message': 'El pago de la multa se ha registrado correctamente.',
                'redirect': redirect_url
            }
        }

        template = 'penalties/penalty_list.html' if is_staff else 'penalties/my_penalties.html'
        return render(request, template, context)

    except Exception:
        logger.exception("Error al pagar penalización")
        is_staff = user_rol in ['Admin', 'Recepcionista']
        context = {
            'penalizaciones': get_penalties_data() if is_staff else services.listar_mis_penalizaciones(user_rut),
            'sw_alert': {
                'type': 'error',
                'title': 'Error',
                'message': 'No se pudo registrar el pago.'
            }
        }
        template = 'penalties/penalty_list.html' if is_staff else 'penalties/my_penalties.html'
        return render(request, template, context)


@login_required_manual
@role_required(['Admin'])
def penalty_delete(request, penalty_id):
    context = {}
    try:
        services.eliminar_penalizacion(penalty_id)

        context = {
            'penalizaciones': get_penalties_data(),
            'sw_alert': {
                'type': 'success',
                'title': 'Penalización Eliminada',
                'message': 'La penalización fue eliminada y se descontó una falta al usuario.',
                'redirect': reverse('penalties:penalty_list')
            }
        }
    except Exception:
        logger.exception("Error al eliminar penalización")
        context = {
            'penalizaciones': get_penalties_data(),
            'sw_alert': {
                'type': 'error',
                'title': 'Error',
                'message': 'No se pudo eliminar la penalización.'
            }
        }
    return render(request, 'penalties/penalty_list.html', context)


@login_required_manual
@role_required(['Cliente'])
def my_penalties(request):
    user_rut = request.session.get('user_rut')
    context = {}

    try:
        penalties = services.listar_mis_penalizaciones(user_rut)
        context = {
            'penalizaciones': penalties
        }
    except Exception:
        logger.exception("Error al cargar mis penalizaciones")

    return render(request, 'penalties/my_penalties.html', context)
