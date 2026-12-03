# UT03. Práctica 3. Entorno de desarrollo y primer módulo Odoo (`autoescuela`)

Documentación técnica de la auditoría, verificación y preparación del servidor Linux Ubuntu Server 24 LTS para el desarrollo del módulo personalizado `autoescuela` en Odoo 17.

---

## 1. Datos del servidor auditado

| Parámetro | Valor verificado |
|---|---|
| **Hostname** | `ubuntuserver24lts` |
| **Sistema operativo** | Ubuntu Server 24.04 LTS |
| **Dirección IP (interfaz `enp0s8`)** | `172.16.5.201/16` |
| **Usuario administrador** | `alumno` (con permisos `sudo`) |
| **Usuario de servicio Odoo** | `odoo` (grupo `odoo`) |
| **Versión de Python** | `Python 3.12.3` |
| **Servicio web Odoo** | `odoo.service` (Odoo 17, escuchando en `0.0.0.0:8069`) |
| **Base de datos** | `postgresql.service` (`127.0.0.1:5432`) |
| **Archivo de configuración Odoo** | `/home/odoo/conf/odoo-server.conf` |
| **Ruta del módulo personalizado** | `/home/odoo/odoo/addons/autoescuela` |

---

## 2. Auditoría inicial de servicios, Python y configuración de Odoo

Ante posibles cortes previos de conexión, se realizó una auditoría completa desde cero sin asumir ningún estado previo:

1. **Estado de los servicios `postgresql` y `odoo`**:
   ```bash
   systemctl is-active postgresql odoo
   ```
   Ambos servicios respondieron `active`. Asimismo, se comprobó que Odoo 17 está escuchando en el puerto TCP `8069` (`0.0.0.0:8069`) mediante `ss -tlnp | grep 8069`, y ejecutándose con la unidad `/etc/systemd/system/odoo.service` bajo el usuario `odoo` con `--dev=all`.

2. **Versión de Python del sistema**:
   ```bash
   python3 --version
   ```
   Resultado confirmado: `Python 3.12.3`.

3. **Revisión de `/home/odoo/conf/odoo-server.conf`**:
   ```bash
   echo alumno | sudo -S cat /home/odoo/conf/odoo-server.conf
   ```
   Se verificaron los parámetros clave del bloque `[options]`:
   - `addons_path = /home/odoo/odoo/odoo/addons,/home/odoo/odoo/addons` -> **confirmada la inclusión de `/home/odoo/odoo/addons`**.
   - `db_host = 127.0.0.1`
   - `db_port = 5432`
   - `db_user = odoo`
   - `db_password = odoo`

![Estado del servidor, Python y addons_path](imagenes_p3/01_estado_servidor_addons.png)

---

## 3. Verificación de `python3-openpyxl` y reinicio de `odoo.service`

Para asegurar el soporte de generación y lectura de hojas de cálculo Excel desde módulos Odoo, se comprobó el estado del paquete `python3-openpyxl`:

```bash
if dpkg -s python3-openpyxl >/dev/null 2>&1; then
  dpkg-query -W -f='${Package} | ${Status} | ${Version}\n' python3-openpyxl
else
  echo alumno | sudo -S apt-get update && echo alumno | sudo -S apt-get install -y python3-openpyxl
fi
python3 -c "import openpyxl; print('openpyxl import OK -> version', openpyxl.__version__)"
```

Resultado de la auditoría:
- El paquete **`python3-openpyxl`** ya se encontraba instalado en el sistema (`install ok installed`, versión `3.1.2+dfsg-6`).
- La importación directa desde Python 3 confirmó la disponibilidad de `openpyxl` en versión `3.1.2`.

A continuación se reinició el servicio de Odoo y se verificó su correcto arranque:

```bash
echo alumno | sudo -S systemctl restart odoo.service
systemctl is-active odoo.service
systemctl status odoo.service --no-pager -n 3
ss -tlnp | grep 8069
```

El servicio `odoo.service` volvió a estado `active (running)` y mantuvo la escucha activa en `0.0.0.0:8069`.

![Verificación de python3-openpyxl y reinicio de Odoo](imagenes_p3/02_instalar_openpyxl_reinicio.png)

---

## 4. Verificación y preparación del módulo scaffold `autoescuela`

Se comprobó previamente la existencia del directorio `/home/odoo/odoo/addons/autoescuela`:

```bash
MOD_DIR="/home/odoo/odoo/addons/autoescuela"
if echo alumno | sudo -S test -d "$MOD_DIR"; then
  echo "Módulo existente detectado -> conservando y verificando estructura"
else
  echo alumno | sudo -S -u odoo python3 /home/odoo/odoo/odoo-bin scaffold autoescuela /home/odoo/odoo/addons
fi
```

El directorio `/home/odoo/odoo/addons/autoescuela` ya existía con la plantilla base completa generada por `odoo-bin scaffold` (`__init__.py`, `__manifest__.py`, `controllers/`, `demo/`, `models/`, `security/ir.model.access.csv` y `views/`), por lo que se conservó íntegramente su contenido.

Posteriormente se aseguraron los directorios adicionales requeridos por la práctica, así como la propiedad y permisos de lectura/escritura para el usuario de servicio `odoo`:

```bash
echo alumno | sudo -S -u odoo mkdir -p \
  /home/odoo/odoo/addons/autoescuela/data \
  /home/odoo/odoo/addons/autoescuela/reports \
  /home/odoo/odoo/addons/autoescuela/static/description

echo alumno | sudo -S chown -R odoo:odoo /home/odoo/odoo/addons/autoescuela
echo alumno | sudo -S chmod -R u+rwX,g+rwX,o+rX /home/odoo/odoo/addons/autoescuela
```

### Estructura resultante verificada

- `/home/odoo/odoo/addons/autoescuela/__init__.py`
- `/home/odoo/odoo/addons/autoescuela/__manifest__.py`
- `/home/odoo/odoo/addons/autoescuela/controllers/` (`__init__.py`, `controllers.py`)
- `/home/odoo/odoo/addons/autoescuela/data/`
- `/home/odoo/odoo/addons/autoescuela/demo/` (`demo.xml`)
- `/home/odoo/odoo/addons/autoescuela/models/` (`__init__.py`, `models.py`)
- `/home/odoo/odoo/addons/autoescuela/reports/`
- `/home/odoo/odoo/addons/autoescuela/security/` (`ir.model.access.csv`)
- `/home/odoo/odoo/addons/autoescuela/static/description/`
- `/home/odoo/odoo/addons/autoescuela/views/` (`templates.xml`, `views.xml`)

Comprobación final de propiedad y permisos:
- `sudo find /home/odoo/odoo/addons/autoescuela \( ! -user odoo -o ! -group odoo \) | wc -l` -> **`0`** (el 100 % de carpetas y archivos pertenece a `odoo:odoo`).
- Todos los directorios tienen permisos `drwxrwxr-x` y los ficheros `-rw-rw-r--`, garantizando acceso de lectura y escritura para `odoo:odoo`.

![Estructura scaffold del módulo autoescuela y permisos](imagenes_p3/03_scaffold_autoescuela.png)

---

## 5. Comandos listos para consultar tablas `autoescuela_*` en `psql`

Una vez que el módulo `autoescuela` esté instalado en una base de datos de Odoo (actualmente en PostgreSQL existen las bases de datos de Odoo `taberna_moe` y `test`, además de cualquier nueva BD que se cree para la práctica), se pueden ejecutar los siguientes comandos para inspeccionar sus tablas, modelos y datos.

> Sustituye `NOMBRE_BD` por el nombre real de la base de datos donde hayas instalado el módulo (por ejemplo `test`, `taberna_moe` o `autoescuela`).

### 5.1. Listar las bases de datos disponibles en PostgreSQL

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d postgres -c "\l"
```

### 5.2. Comprobar que el módulo `autoescuela` figura como instalado

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD -c \
  "SELECT name, state, latest_version FROM ir_module_module WHERE name = 'autoescuela';"
```

### 5.3. Listar todas las tablas `autoescuela_*` creadas por el ORM de Odoo

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD -c "\dt autoescuela_*"
```

Alternativa estándar mediante `information_schema.tables`:

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD -c \
  "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE 'autoescuela_%' ORDER BY table_name;"
```

### 5.4. Consultar los modelos registrados en `ir_model`

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD -c \
  "SELECT id, model, name FROM ir_model WHERE model LIKE 'autoescuela.%' ORDER BY model;"
```

### 5.5. Inspeccionar la estructura (columnas, tipos y claves) de una tabla `autoescuela_*`

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD -c "\d+ autoescuela_NOMBRE_TABLA"
```

Para listar todas las columnas de todas las tablas `autoescuela_*` en una sola consulta:

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD -c \
  "SELECT table_name, column_name, data_type, is_nullable FROM information_schema.columns WHERE table_schema = 'public' AND table_name LIKE 'autoescuela_%' ORDER BY table_name, ordinal_position;"
```

### 5.6. Consultar registros y conteo de filas de las tablas `autoescuela_*`

Ver el contenido de una tabla concreta:

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD -c \
  "SELECT * FROM autoescuela_NOMBRE_TABLA ORDER BY id LIMIT 20;"
```

Contar rápidamente las filas almacenadas en todas las tablas `autoescuela_*` desde el catálogo de estadísticas de PostgreSQL:

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD -c \
  "SELECT relname AS tabla, n_live_tup AS filas_estimadas FROM pg_stat_user_tables WHERE relname LIKE 'autoescuela_%' ORDER BY relname;"
```

### 5.7. Abrir una sesión interactiva en `psql`

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d NOMBRE_BD
```

Dentro de la consola interactiva de `psql`:
- `\dt autoescuela_*` -> lista todas las tablas del módulo.
- `\d+ autoescuela_<tabla>` -> muestra columnas, restricciones e índices de una tabla.
- `\x` -> activa o desactiva la vista expandida para tablas con muchas columnas.
- `\q` -> sale de `psql`.
