# Documentación de la Base de Datos - Sistema de Arriendo

Este documento centraliza toda la información referente al diseño, reglas y estructura de la base de datos del sistema.

## 🧭 Propiedad del esquema (SQL manual vs migraciones Django)

- **Fuente única de verdad del dominio:** `src/database/sql/01_schema.sql`. Las tablas de dominio (`canchas`, `reservas_canchas`, `usuarios`, etc.) se crean y modifican solo con SQL manual; `docs/database/` las documenta.
- **Migraciones Django:** `python manage.py migrate` administra únicamente las tablas internas del framework (`django_migrations`, `auth_*`, `admin_*`, `django_content_type`, `django_session`). Las apps de dominio no usan modelos ORM ni migraciones propias: sus carpetas `migrations/` quedan vacías.
- **Regla de cambio:** cualquier cambio al esquema de dominio se edita primero en `src/database/sql/01_schema.sql` y, en el mismo commit, se sincronizan `docs/database/entidades_atributos.md` y `docs/database/diagram.dbml` (y estas reglas si cambia el negocio). No se ejecuta `makemigrations` para tablas de dominio.
- **Reseteo local:** `just db-reset` aplica `01_schema.sql`, `02_master_data.sql` y `03_dev_data.sql`, y luego corre `manage.py migrate` solo para las tablas internas de Django. Las migraciones Django nunca recrean ni alteran el esquema de dominio.

---

## 📊 Diagrama Relacional

![Diagrama de Base de Datos](./diagrama.png)

> **Nota:** Para editar este diagrama, utiliza el archivo fuente [diagram.dbml](./diagram.dbml) en [dbdiagram.io](https://dbdiagram.io).

---

## 📜 Reglas de Negocio

### Canchas
- Una cancha no puede ser reservada por más de un usuario en el mismo bloque horario.

### Reservas
- Las cancelaciones deben realizarse con un mínimo de **30 minutos** de anticipación.
- Cancelaciones fuera de plazo generan una **penalización** automática al usuario.

### Usuarios
- El sistema bloqueará la cuenta tras **3 intentos fallidos** de inicio de sesión.

---

## 🔄 Relaciones Principales

| Tabla A (1) | Tabla B (N) | Descripción |
| :--- | :--- | :--- |
| **tipo_canchas** | **canchas** | Un deporte puede tener múltiples canchas. |
| **usuarios** | **reservas_canchas** | Un usuario gestiona sus propios arriendos. |
| **torneos** | **partidos** | Un torneo agrupa múltiples encuentros deportivos. |
| **equipos** | **equipo_usuarios** | Relación N:M para conformar los planteles. |

---

## 🗂️ Entidades y Atributos

### Núcleo de Arriendo
- **canchas:** `nombre`, `valor_hora`, `tipo_superficie`, `tipo_recinto`.
- **reservas_canchas:** `fecha`, `hora`, `valor_pagado` (histórico), `estado_id`.
- **quinchos:** `nombre`, `valor_reserva`, `solo_vip` (Boolean).

### Usuarios y Roles
- **usuarios:** `rut` (PK), `nombres`, `email`, `password`, `membresia_id`.
- **membresias:** `nombre` (Normal, VIP, Socio), `porcentaje_descuento`.
- **penalizaciones:** `valor_multa`, `dias_bloqueo`.

### Torneos y Equipos
- **torneos:** `nombre`, `fecha_inicio`, `fecha_fin`.
- **partidos:** `equipo_1`, `equipo_2`, `resultado_1`, `resultado_2`.
- **equipos:** `nombre`, `capitan_id`.

---

## 🛠️ Instrucciones de Mantenimiento

1. **Modificación del esquema:** Editar `src/database/sql/01_schema.sql` como fuente única y, en el mismo commit, actualizar `diagram.dbml`, `entidades_atributos.md` y la imagen `arriendo_canchas_db.svg`.
2. **Nuevas Reglas:** Actualizar la sección correspondientes en este README.
3. **Integridad:** Se recomienda el uso de `PROTECT` en llaves foráneas para evitar borrados accidentales de configuración.
