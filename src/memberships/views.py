import logging

from django.shortcuts import render, redirect
from django.urls import reverse
from authentication.decorators import login_required_manual, role_required
from memberships import services

logger = logging.getLogger(__name__)


@login_required_manual
def membership_list(request):
    context = {}

    try:
        memberships = services.listar_membresias()

        context = {
            'membresias': memberships
        }
    except Exception:
        logger.exception("Error al cargar membresías")
        context = {
            'sw_alert': {
                'type': 'error',
                'title': 'Error del Sistema',
                'message': 'No pudimos conectar con la base de datos para cargar los planes de membresía.',
            }
        }
    return render(request, 'memberships/membership_list.html', context)


@login_required_manual
@role_required(['Admin'])
def membership_create(request):
    context = {}

    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        porcentaje_descuento = int(request.POST.get('porcentaje_descuento', 0))
        costo_mensual = float(request.POST.get('costo_mensual', 0.0))

        try:
            services.crear_membresia(nombre, porcentaje_descuento, costo_mensual)

            context = {
                'sw_alert': {
                    'type': 'success',
                    'title': '¡Plan Registrado!',
                    'message': f'La membresía "{nombre}" ha sido creada exitosamente.',
                    'redirect': reverse('memberships:membership_list')
                }
            }
            return render(request, 'memberships/membership_form.html', context)
        except Exception:
            logger.exception("Error al crear membresía")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error de Registro',
                    'message': 'No se pudo crear el plan. Verifique que el nombre sea único.'
                }
            }
    return render(request, 'memberships/membership_form.html', context)


@login_required_manual
@role_required(['Admin'])
def membership_update(request, membresia_id):
    context = {}

    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        porcentaje_descuento = int(request.POST.get('porcentaje_descuento', 0))
        costo_mensual = float(request.POST.get('costo_mensual', 0.0))

        try:
            services.actualizar_membresia(
                membresia_id,
                nombre,
                porcentaje_descuento,
                costo_mensual,
            )

            context = {
                'sw_alert': {
                    'type': 'success',
                    'title': '¡Plan Actualizado!',
                    'message': f'Los beneficios de "{nombre}" han sido guardados.',
                    'redirect': reverse('memberships:membership_list')
                }
            }
            return render(request, 'memberships/membership_form.html', context)
        except Exception:
            logger.exception("Error al actualizar membresía")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error de Actualización',
                    'message': 'No se pudieron guardar los cambios.'
                },
                'membresia': {
                    'membresia_id': membresia_id, 'nombre': nombre,
                    'porcentaje_descuento': porcentaje_descuento,
                    'costo_mensual': costo_mensual
                }
            }
            return render(request, 'memberships/membership_form.html', context)

    # Metodo GET: Buscar datos actuales
    try:
        membresia = services.obtener_membresia(membresia_id)
        if not membresia:
            return redirect('memberships:membership_list')
    except Exception:
        logger.exception("Error al buscar membresía")
        return redirect('memberships:membership_list')

    context = {
        'membresia': membresia
    }
    return render(request, 'memberships/membership_form.html', context)


@login_required_manual
@role_required(['Admin'])
def membership_delete(request, membresia_id):
    try:
        # Soft-delete: marcar como inactivo
        services.eliminar_membresia(membresia_id)
    except Exception:
        logger.exception("Error al eliminar membresía")

    return redirect('memberships:membership_list')


@login_required_manual
@role_required(['Cliente'])
def my_benefits(request):
    rut = request.session.get('user_rut')
    context = {}

    try:
        # Buscamos al usuario y su membresía
        user_data = services.obtener_beneficios_usuario(rut)

        # Si por alguna razón no tiene membresía (ej. Admin), asignamos valores por defecto
        if not user_data or not user_data.get('plan_nombre'):
            user_data = {
                'nombres': request.session.get('user_nombres', 'Usuario'),
                'apellido_p': '',
                'apellido_m': '',
                'plan_nombre': 'Usuario Regular',
                'porcentaje_descuento': 0,
                'costo_mensual': 0
            }

        # Obtenemos todos los planes activos para mostrar la comparativa
        all_plans = services.listar_planes_activos()

        context = {
            'user_data': user_data,
            'all_plans': all_plans
        }
    except Exception:
        logger.exception("Error al cargar beneficios del usuario")
        context = {
            'sw_alert': {
                'type': 'error',
                'title': 'Error de Conexión',
                'message': 'No pudimos cargar tus beneficios. Intenta mas tarde.',
                'redirect': reverse('users:cliente_dash')
            }
        }

    return render(request, 'memberships/my_benefits.html', context)
