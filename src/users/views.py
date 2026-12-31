import logging

from django.shortcuts import redirect, render
from django.urls import reverse
from django.contrib.auth.hashers import make_password, check_password
from authentication.decorators import login_required_manual, role_required
from users import services

logger = logging.getLogger(__name__)


@login_required_manual
@role_required(['Admin', 'Recepcionista'])
def user_list(request):
    context = {}

    try:
        users = services.listar_usuarios()

        context = {
            'usuarios': users
        }
        return render(request, 'users/home.html', context)
    except Exception:
        logger.exception("Error al cargar usuarios")
        context = {
            'sw_alert': {
                'type': 'error',
                'title': 'Error del Sistema',
                'message': 'No pudimos conectar con la base de datos. Intente mas tarde.',
            }
        }
        return render(request, 'users/home.html', context)


@login_required_manual
@role_required(['Admin'])
def user_create(request):
    dropdown_data = services.obtener_dropdowns()

    def get_dropdown_data():
        return dropdown_data

    if request.method == 'POST':
        rut = request.POST.get('rut')
        nombres = request.POST.get('nombres')
        apellido_p = request.POST.get('apellido_p')
        apellido_m = request.POST.get('apellido_m')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_hashed = make_password(password)  # generar hash
        sexo = request.POST.get('sexo')
        telefono = request.POST.get('telefono')
        estado_usuario_id = int(request.POST.get('estado_usuario_id'))
        rol_id = int(request.POST.get('rol_id'))
        membresia_raw = request.POST.get('membresia_id')

        # Validar el rol_id, para evitar asignar una membresia_id al 'admin' e 'invitado'
        if rol_id in [1, 4]:
            membresia_id = None
        else:
            # Si viene vacio, de forma default asignamos membresia 'Normal'
            membresia_id = int(membresia_raw) if membresia_raw else 1

        try:
            # Validar que no exista el 'rut' a ingresar
            if services.existe_rut(rut):
                context = {
                    'sw_alert': {
                        'type': 'error',
                        'title': 'Rut Existente',
                        'message': 'Ya existe un registro asociado a ese RUT.'
                    },
                    **get_dropdown_data()
                }
                return render(request, 'users/user_form.html', context)
            else:
                services.crear_usuario(
                    rut,
                    nombres,
                    apellido_p,
                    apellido_m,
                    email,
                    password_hashed,
                    sexo,
                    telefono,
                    estado_usuario_id,
                    rol_id,
                    membresia_id,
                )

                context = {
                    'sw_alert': {
                        'type': 'success',
                        'title': 'Registro Exitoso!',
                        'message': 'Felicidades, usuario registrado correctamente.',
                        'redirect': reverse('users:user_list')
                    }
                }
                return render(request, 'users/user_form.html', context)
        except Exception:
            logger.exception("Error al crear usuario")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error de Registro',
                    'message': 'No se pudo crear el usuario. Revise los datos.'
                },
                **get_dropdown_data()
            }
            return render(request, 'users/user_form.html', context)

    # Metodo GET
    return render(request, 'users/user_form.html', get_dropdown_data())


@login_required_manual
@role_required(['Admin'])
def user_delete(request, rut):
    try:
        # SOFT-DELETE: marcar como inactivo
        services.eliminar_usuario(rut)

        return redirect('users:user_list')
    except Exception:
        logger.exception("Error al eliminar usuario")


@login_required_manual
@role_required(['Admin'])
def user_update(request, rut):
    dropdown_data = services.obtener_dropdowns()

    def get_dropdown_data():
        return dropdown_data

    # Gestionar el guardado en la db
    if request.method == 'POST':
        nombres = request.POST.get('nombres')
        apellido_p = request.POST.get('apellido_p')
        apellido_m = request.POST.get('apellido_m')
        email = request.POST.get('email')
        # Capturamos la posible nueva password
        password = request.POST.get('password')
        sexo = request.POST.get('sexo')
        telefono = request.POST.get('telefono')
        estado_usuario_id = int(request.POST.get('estado_usuario_id'))
        rol_id = int(request.POST.get('rol_id'))
        membresia_raw = request.POST.get('membresia_id')

        # Validar el rol_id, para evitar asignar una membresia_id al 'admin' e 'invitado'
        if rol_id in [1, 4]:
            membresia_id = None
        else:
            # Si viene vacio, de forma default asignamos membresia 'Normal'
            membresia_id = int(membresia_raw) if membresia_raw else 1

        try:
            password_hashed = None
            if password and password.strip():
                # Si el admin escribió una nueva password, la hasheamos e incluimos
                password_hashed = make_password(password)

            services.actualizar_usuario(
                rut,
                nombres,
                apellido_p,
                apellido_m,
                email,
                sexo,
                telefono,
                estado_usuario_id,
                rol_id,
                membresia_id,
                password_hashed=password_hashed,
            )

            context = {
                'sw_alert': {
                    'type': 'success',
                    'title': 'Actualización Exitosa!',
                    'message': 'Los datos del usuario han sido actualizados correctamente.',
                    'redirect': reverse('users:user_list')
                }
            }
            return render(request, 'users/user_form.html', context)
        except Exception:
            logger.exception("Error al actualizar usuario")
            context = {
                'sw_alert': {
                    'type': 'error',
                    'title': 'Error de Actualización',
                    'message': 'No se pudieron guardar los cambios. Intente más tarde.'
                },
                'usuario': {
                    'rut': rut, 'nombres': nombres, 'apellido_p': apellido_p,
                    'apellido_m': apellido_m, 'email': email, 'sexo': sexo,
                    'telefono': telefono, 'estado_usuario_id': estado_usuario_id,
                    'rol_id': rol_id, 'membresia_id': membresia_id
                },
                **get_dropdown_data()
            }
            return render(request, 'users/user_form.html', context)

    # Gestionar para obtener los datos de la db, metodo GET
    try:
        user_found = services.obtener_usuario(rut)

        if not user_found:
            return redirect('users:user_list')
    except Exception:
        logger.exception("Error al buscar usuario")
        user_found = None

    context = {
        'usuario': user_found,
        **get_dropdown_data()
    }

    return render(request, 'users/user_form.html', context)


@login_required_manual
def profile(request):
    user_rut = request.session.get('user_rut')
    context = {}

    # Obtener datos actuales del usuario (para el GET y para validar pass en POST)
    try:
        user_found = services.obtener_perfil(user_rut)
        context = {
            'usuario': user_found
        }
    except Exception:
        logger.exception("Error al cargar perfil")
        user_found = None

    if request.method == 'POST':
        telefono = request.POST.get('telefono')
        email = request.POST.get('email')
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        # VALIDACIÓN 1: Email duplicado en otro usuario
        try:
            email_exists = services.email_en_uso(email, user_rut)
            if email_exists:
                context = {
                    'sw_alert': {
                        'type': 'error',
                        'title': 'Error',
                        'message': 'Ese correo electrónico ya está en uso por otra cuenta.'
                    },
                    'usuario': user_found
                }
                return render(request, 'users/profile.html', context)
        except Exception:
            logger.exception("Error al validar email de perfil")

        # VALIDACIÓN 2: Si intenta cambiar password, validar campos
        if current_password or new_password or confirm_password:
            if not current_password or not new_password or not confirm_password:
                context = {
                    'sw_alert': {
                        'type': 'warning',
                        'title': 'Atención',
                        'message': 'Debe completar todos los campos de contraseña para cambiarla.'
                    },
                    'usuario': user_found
                }
                return render(request, 'users/profile.html', context)

            if new_password != confirm_password:
                context = {
                    'sw_alert': {
                        'type': 'warning',
                        'title': 'Atención',
                        'message': 'Las nuevas contraseñas no coinciden.'
                    },
                    'usuario': user_found
                }
                return render(request, 'users/profile.html', context)

            if not check_password(current_password, user_found['password']):
                context = {
                    'sw_alert': {
                        'type': 'error',
                        'title': 'Error',
                        'message': 'La contraseña actual es incorrecta.'
                    },
                    'usuario': user_found
                }
                return render(request, 'users/profile.html', context)

            # Actualizar con Password
            try:
                hashed_password = make_password(new_password)
                services.actualizar_perfil(
                    telefono,
                    email,
                    user_rut,
                    password_hashed=hashed_password,
                )
            except Exception:
                logger.exception("Error al actualizar contraseña de perfil")
                context = {
                    'sw_alert': {
                        'type': 'error',
                        'title': 'Error',
                        'message': 'No se pudo actualizar la contraseña.'
                    }
                }
                return render(request, 'users/profile.html', context)
        else:
            # ACTUALIZACIÓN 3: Solo datos básicos (sin password)
            try:
                services.actualizar_perfil(telefono, email, user_rut)
            except Exception:
                logger.exception("Error al actualizar datos de perfil")
                context = {
                    'sw_alert': {
                        'type': 'error',
                        'title': 'Error',
                        'message': 'No se pudieron actualizar los datos.'
                    }
                }
                return render(request, 'users/profile.html', context)

        # Actualizar sesión y mostrar mensaje
        request.session['user_email'] = email
        context = {
            'sw_alert': {
                'type': 'success',
                'title': 'Perfil Actualizado',
                'message': 'Tus datos han sido actualizados correctamente.',
                'redirect': reverse('users:profile')
            }
        }
        return render(request, 'users/profile.html', context)

    return render(request, 'users/profile.html', context)
