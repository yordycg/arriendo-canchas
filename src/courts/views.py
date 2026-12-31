import logging

from django.shortcuts import render, redirect
from django.urls import reverse
from authentication.decorators import login_required_manual, role_required
from courts import services

logger = logging.getLogger(__name__)


@login_required_manual
def court_list(request):
    context = {}

    try:
        infraestructura = services.listar_infraestructura()
        context = {
            'canchas': infraestructura['canchas'],
            'quinchos': infraestructura['quinchos']
        }

    except Exception:
        logger.exception("Error al cargar canchas/quinchos")
        context = {
            'sw_alert': {
                'type': 'error',
                'title': 'Error del Sistema',
                'message': 'No pudimos conectar con la base de datos para cargar la infraestructura.',
            }
        }

    return render(request, 'courts/court_list.html', context)


@login_required_manual
@role_required(['Admin'])
def court_create(request):
    context = {}

    tipos_canchas = services.listar_tipos_canchas()
    superficies = ['Pasto Sintetico', 'Pasto Natural',
                   'Arcilla', 'Cemento', 'Parquet', 'Baldosa']
    recintos = ['Abierto', 'Semi-techado', 'Cerrado']

    def get_dropdown_data():
        return {
            'tipos_canchas': tipos_canchas,
            'superficies': superficies,
            'recintos': recintos
        }

    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        valor_hora = request.POST.get('valor_hora')
        tipo_superficie = request.POST.get('tipo_superficie')
        tipo_recinto = request.POST.get('tipo_recinto')
        tipo_cancha_id = request.POST.get('tipo_cancha_id')

        try:
            services.crear_cancha(
                nombre,
                valor_hora,
                tipo_superficie,
                tipo_recinto,
                tipo_cancha_id,
            )

            context = {
                'sw_alert': {
                    'type': 'success',
                    'title': '¡Cancha Creada!',
                    'message': f'La cancha "{nombre}" ha sido registrada exitosamente.',
                    'redirect': reverse('courts:court_list')
                }
            }
            return render(request, 'courts/court_form.html', context)

        except Exception:
            logger.exception("Error al crear cancha")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error de Registro',
                    'message': 'No se pudo crear la cancha. Verifique los datos.'
                },
                **get_dropdown_data()
            }
            return render(request, 'courts/court_form.html', context)

    return render(request, 'courts/court_form.html', get_dropdown_data())


@login_required_manual
@role_required(['Admin'])
def pavilion_create(request):
    context = {}

    estados = services.listar_estados_quinchos()

    def get_dropdown_data():
        return {'estados': estados}

    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        valor_reserva = request.POST.get('valor_reserva')
        solo_vip = 1 if request.POST.get('solo_vip') == 'on' else 0
        estado_quincho_id = request.POST.get('estado_quincho_id')

        try:
            services.crear_quincho(nombre, valor_reserva, solo_vip, estado_quincho_id)

            context = {
                'sw_alert': {
                    'type': 'success',
                    'title': '¡Quincho Creado!',
                    'message': f'El quincho "{nombre}" ha sido registrado exitosamente.',
                    'redirect': reverse('courts:court_list') + '?tab=pavilions'
                }
            }
            return render(request, 'courts/pavilion_form.html', context)

        except Exception:
            logger.exception("Error al crear quincho")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error de Registro',
                    'message': 'No se pudo crear el quincho. Verifique los datos.'
                },
                **get_dropdown_data()
            }
            return render(request, 'courts/pavilion_form.html', context)

    return render(request, 'courts/pavilion_form.html', get_dropdown_data())


@login_required_manual
@role_required(['Admin'])
def court_update(request, cancha_id):
    context = {}

    # Datos para selects
    tipos_canchas = services.listar_tipos_canchas()
    superficies = ['Pasto Sintético', 'Pasto Natural',
                   'Arcilla', 'Cemento', 'Parquet', 'Baldosa']
    recintos = ['Abierto', 'Semi-techado', 'Cerrado']

    def get_dropdown_data():
        return {
            'tipos_canchas': tipos_canchas,
            'superficies': superficies,
            'recintos': recintos
        }

    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        valor_hora = request.POST.get('valor_hora')
        tipo_superficie = request.POST.get('tipo_superficie')
        tipo_recinto = request.POST.get('tipo_recinto')
        tipo_cancha_id = request.POST.get('tipo_cancha_id')

        try:
            services.actualizar_cancha(
                cancha_id,
                nombre,
                valor_hora,
                tipo_superficie,
                tipo_recinto,
                tipo_cancha_id,
            )

            context = {
                'sw_alert': {
                    'type': 'success',
                    'title': '¡Cancha Actualizada!',
                    'message': f'Los datos de la cancha "{nombre}" han sido guardados.',
                    'redirect': reverse('courts:court_list')
                }
            }
            return render(request, 'courts/court_form.html', context)

        except Exception:
            logger.exception("Error al actualizar cancha")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error de Actualización',
                    'message': 'No se pudieron guardar los cambios.'
                },
                'cancha': {
                    'cancha_id': cancha_id, 'nombre': nombre, 'valor_hora': valor_hora,
                    'tipo_superficie': tipo_superficie, 'tipo_recinto': tipo_recinto,
                    'tipo_cancha_id': int(tipo_cancha_id)
                },
                **get_dropdown_data()
            }
            return render(request, 'courts/court_form.html', context)

    # Metodo GET: Buscar datos actuales
    try:
        cancha = services.obtener_cancha(cancha_id)
        if not cancha:
            return redirect('courts:court_list')
    except Exception:
        logger.exception("Error al buscar cancha")
        return redirect('courts:court_list')

    context = {
        'cancha': cancha,
        **get_dropdown_data()
    }
    return render(request, 'courts/court_form.html', context)


@login_required_manual
@role_required(['Admin'])
def pavilion_update(request, quincho_id):
    context = {}

    estados = services.listar_estados_quinchos()

    def get_dropdown_data():
        return {'estados': estados}

    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        valor_reserva = request.POST.get('valor_reserva')
        solo_vip = 1 if request.POST.get('solo_vip') == 'on' else 0
        estado_quincho_id = request.POST.get('estado_quincho_id')

        try:
            services.actualizar_quincho(
                quincho_id,
                nombre,
                valor_reserva,
                solo_vip,
                estado_quincho_id,
            )

            context = {
                'sw_alert': {
                    'type': 'success',
                    'title': '¡Quincho Actualizado!',
                    'message': f'Los datos del quincho "{nombre}" han sido guardados.',
                    'redirect': reverse('courts:court_list') + '?tab=pavilions'
                }
            }
            return render(request, 'courts/pavilion_form.html', context)

        except Exception:
            logger.exception("Error al actualizar quincho")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error de Actualización',
                    'message': 'No se pudieron guardar los cambios.'
                },
                'quincho': {
                    'quincho_id': quincho_id, 'nombre': nombre,
                    'valor_reserva': valor_reserva, 'solo_vip': solo_vip,
                    'estado_quincho_id': int(estado_quincho_id)
                },
                **get_dropdown_data()
            }
            return render(request, 'courts/pavilion_form.html', context)

    # Metodo GET: Buscar datos actuales
    try:
        quincho = services.obtener_quincho(quincho_id)
        if not quincho:
            return redirect('courts:court_list')
    except Exception:
        logger.exception("Error al buscar quincho")
        return redirect('courts:court_list')

    context = {
        'quincho': quincho,
        **get_dropdown_data()
    }
    return render(request, 'courts/pavilion_form.html', context)


@login_required_manual
@role_required(['Admin'])
def court_delete(request, cancha_id):
    try:
        # Soft-delete: marcar como inactivo
        services.eliminar_cancha(cancha_id)
    except Exception:
        logger.exception("Error al eliminar cancha")

    return redirect('courts:court_list')


@login_required_manual
@role_required(['Admin'])
def pavilion_delete(request, quincho_id):
    try:
        # Soft-delete: marcar como inactivo
        services.eliminar_quincho(quincho_id)
    except Exception:
        logger.exception("Error al eliminar quincho")

    return redirect(reverse('courts:court_list') + '?tab=pavilions')
