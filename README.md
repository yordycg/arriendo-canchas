# Arriendo Canchas - Sistema de Gestión Deportiva

Sistema integral para la administración de recintos deportivos, gestión de socios con membresías dinámicas, motor de reservas con prevención de sobrecupo y control de penalizaciones automáticas.

## Stack Tecnológico

- **Backend:** Django 6.x (Function-Based Views & SQL Manual)
- **Base de Datos:** MySQL 8.4
- **Frontend:** Bootstrap 5, jQuery 4 & SweetAlert2
- **Infraestructura:** Docker & Docker Compose
- **Automatización:** Justfile (Opcional)

---

## Guía de Instalación Rápida

Elige el método que mejor se adapte a tu entorno. En todos los casos, el sistema corre en **http://localhost:8000**.

### Capa 1: Uso de Justfile (Recomendado)

Requiere tener [Just](https://github.com/casey/just) instalado.

```bash
# 1. Configurar entorno (.env)
just setup

# 2. Levantar contenedores
just up

# 3. Inicializar base de datos y datos de prueba
just db-reset
```

### Capa 2: Uso de Docker Puro

Si no tienes Just instalado, usa los comandos nativos de Docker Compose.

```bash
# 1. Crear archivo de variables de entorno
cp .env.example .env

# 2. Levantar la infraestructura
docker compose up -d --build

# 3. Restaurar Base de Datos (Esperar 10s a que el motor inicie)
docker compose exec -T db mysql -u admin -psecret arriendo_db -e "source /docker-entrypoint-initdb.d/01_schema.sql"
docker compose exec -T db mysql -u admin -psecret arriendo_db -e "source /docker-entrypoint-initdb.d/02_master_data.sql"
docker compose exec -T db mysql -u admin -psecret arriendo_db -e "source /docker-entrypoint-initdb.d/03_dev_data.sql"

# 4. Aplicar migraciones internas de Django
docker compose exec app python manage.py migrate
```

### Capa 3: Instalación Local (Python + XAMPP)

Si prefieres ejecutar el código directamente en tu máquina sin usar Docker:

```bash
# 1. Base de Datos (XAMPP / Laragon)
# - Crea una base de datos llamada 'arriendo_db' en tu gestor MySQL.
# - Ejecuta los 3 scripts SQL en orden:
#   1. src/database/sql/01_schema.sql
#   2. src/database/sql/02_master_data.sql
#   3. src/database/sql/03_dev_data.sql

# 2. Configurar Entorno
cp .env.example .env
# Ajusta DB_HOST=localhost y DB_PORT=3306 en tu .env

# 3. Instalar Dependencias
pip install -r requirements.txt       # runtime
pip install -r requirements-dev.txt   # runtime + herramientas (desarrollo)

# 4. Iniciar Servidor
python manage.py runserver
```

---

## Variables de Entorno

`.env` no se versiona (está en `.gitignore`). `just setup` lo crea a partir de `.env.example`; completa los valores locales sin commitearlos. El placeholder de `SECRET_KEY` es solo para desarrollo: genera una clave propia fuera de ese entorno.

| Variable                                              | Uso                                                                                |
| :---------------------------------------------------- | :--------------------------------------------------------------------------------- |
| `SECRET_KEY`                                          | Clave de Django; `settings.py` la lee del entorno y falla si falta.                |
| `DEBUG`                                               | Modo de depuración (`True`/`False`); por defecto `False` si no se define.          |
| `DB_NAME`, `DB_USER`, `DB_PASS`, `DB_HOST`, `DB_PORT` | Conexión MySQL de Django y del contenedor `db`.                                    |
| `DB_TYPE`                                             | Tipo de motor declarado en `.env.example` (no lo lee `settings.py`).               |
| `ALLOWED_HOSTS`                                       | Hosts previstos para `.env.example`; `settings.py` aún fija `["*"]` en desarrollo. |
| `COMPOSE_PROJECT_NAME`                                | Nombre de proyecto de Compose.                                                     |

---

## Herramientas de Desarrollo

La ejecución vive en el contenedor; el lint y los hooks viven en tu máquina. Las dependencias están separadas justamente para que la imagen no cargue herramientas de desarrollo.

| Archivo                | Contenido                                    | Dónde se instala      |
| :--------------------- | :------------------------------------------- | :-------------------- |
| `requirements.txt`     | Django, PyMySQL, python-dotenv y transitivas | Imagen (`Dockerfile`) |
| `requirements-dev.txt` | Todo lo anterior + `djlint` y `pre-commit`   | Host (`just setup`)   |

`just lint` y `just format` no necesitan el contenedor: usan `.venv/bin/djlint` y `npx prettier`. `just test` sí lo necesita, porque levanta MySQL.

`just` detecta el gestor de contenedores disponible (`podman` o `docker`). Para forzar uno:

```bash
COMPOSE=docker just up
```

`prettier` no es un paquete de Python: `just lint` lo invoca con `npx`, así que requiere Node.js instalado.

```bash
npx prettier --version   # confirma que prettier está disponible
pre-commit install       # activa los hooks de .pre-commit-config.yaml
```

---

## Credenciales de Acceso (Pruebas)

Todas las cuentas de prueba comparten la contraseña: `0000`

| Rol               | Usuario (RUT)  | Características                              |
| :---------------- | :------------- | :------------------------------------------- |
| **Administrador** | `11.111.111-1` | Gestión total de usuarios e infraestructura. |
| **Recepcionista** | `17.744.333-2` | Gestión de reservas y registro de No-show.   |
| **Cliente VIP**   | `22.222.222-2` | Aplica 15% de descuento en reservas.         |
| **Cliente Socio** | `33.333.333-3` | Aplica 30% de descuento en reservas.         |

---

## Documentación del Proyecto

El respaldo técnico detallado se encuentra en la carpeta `/docs`:

- **Arquitectura:** [Estructura de Apps y Estándares](./docs/arquitectura.md)
- **Base de Datos:** [Diagramas y Diccionario de Datos](./docs/database/README.md)
- **Negocio:** [Reglas y Requerimientos Funcionales](./docs/requerimientos.md)
- **Evaluación:** [Requerimientos de la Evaluación Sumativa](./docs/ev03_requirements.md)

---

Developed by IPVG Students - 2026
