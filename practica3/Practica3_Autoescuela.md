# UT03. Práctica 3. Entorno de desarrollo y primer módulo Odoo — Aplicación: Autoescuela

| Campo | Detalle |
| :--- | :--- |
| **Módulo profesional** | Sistemas de Gestión Empresarial (2º DAM) |
| **Instituto** | IES Alonso de Avellaneda |
| **Profesor** | Enrique Nogales |
| **Alumno** | Rubén Barrado *(entrega individual)* |
| **Fecha de entrega** | 3 de diciembre de 2026 |
| **Servidor Odoo 17** | `ubuntuserver24lts` — Ubuntu Server 24.04 LTS (`172.16.5.201:8069`) |
| **Base de datos** | `test` (idioma `es_ES`, empresa `IES Alonso de Avellaneda`, divisa `EUR`) |
| **Módulo desarrollado** | `autoescuela` (`17.0.1.0.0`, ruta `/home/odoo/odoo/addons/autoescuela`) |

---

## Índice de contenidos

1. [Introducción y arquitectura del entorno de desarrollo](#1-introducción-y-arquitectura-del-entorno-de-desarrollo)
   - 1.1. [Objetivos de la práctica](#11-objetivos-de-la-práctica)
   - 1.2. [Ficha técnica del servidor Ubuntu y del equipo cliente Windows](#12-ficha-técnica-del-servidor-ubuntu-y-del-equipo-cliente-windows)
2. [Preparación del servidor Ubuntu, `openpyxl` y esqueleto del módulo](#2-preparación-del-servidor-ubuntu-openpyxl-y-esqueleto-del-módulo)
   - 2.1. [Auditoría de servicios, Python 3 y `addons_path`](#21-auditoría-de-servicios-python-3-y-addons_path)
   - 2.2. [Verificación de `python3-openpyxl` y reinicio de `odoo.service`](#22-verificación-de-python3-openpyxl-y-reinicio-de-odoo-service)
   - 2.3. [Generación y preparación de la estructura `scaffold` y permisos](#23-generación-y-preparación-de-la-estructura-scaffold-y-permisos)
3. [Flujo de desarrollo remoto con Visual Studio Code y SSH](#3-flujo-de-desarrollo-remoto-con-visual-studio-code-y-ssh)
   - 3.1. [Instalación de Visual Studio Code y extensiones](#31-instalación-de-visual-studio-code-y-extensiones)
   - 3.2. [Autenticación por clave SSH `ed25519` y conexión Remote-SSH](#32-autenticación-por-clave-ssh-ed25519-y-conexión-remote-ssh)
4. [Configuración de la empresa principal en Odoo 17](#4-configuración-de-la-empresa-principal-en-odoo-17)
   - 4.1. [Datos corporativos de IES Alonso de Avellaneda y divisa EUR](#41-datos-corporativos-de-ies-alonso-de-avellaneda-y-divisa-eur)
5. [Estructura final, manifiesto, icono e instalación de `autoescuela`](#5-estructura-final-manifiesto-icono-e-instalación-de-autoescuela)
   - 5.1. [Árbol de ficheros del módulo desplegado](#51-árbol-de-ficheros-del-módulo-desplegado)
   - 5.2. [Manifiesto (`__manifest__.py`) e icono corporativo (`140×140 px`)](#52-manifiesto-__manifest__py-e-icono-corporativo-140140-px)
   - 5.3. [Instalación en modo desarrollador y modo superusuario](#53-instalación-en-modo-desarrollador-y-modo-superusuario)
6. [Modelo entidad-relación y secuencia automática `SGE`](#6-modelo-entidad-relación-y-secuencia-automática-sge)
   - 6.1. [Diseño relacional de `Autoescuela`, `Profesor`, `Alumno` y `Examen`](#61-diseño-relacional-de-autoescuela-profesor-alumno-y-examen)
   - 6.2. [Especificación técnica de los modelos ORM (`models/models.py`)](#62-especificación-técnica-de-los-modelos-orm-modelsmodelspy)
   - 6.3. [Secuencia automática `SGE` (`data/autoescuela_sequence.xml`)](#63-secuencia-automática-sge-dataautoescuela_sequencexml)
7. [Seguridad, perfiles jerárquicos y control de acceso](#7-seguridad-perfiles-jerárquicos-y-control-de-acceso)
   - 7.1. [Categoría de seguridad y herencia `Gestor` → `Director`](#71-categoría-de-seguridad-y-herencia-gestor--director)
   - 7.2. [Matriz de permisos ACL (`security/ir.model.access.csv`)](#72-matriz-de-permisos-acl-securityirmodelaccesscsv)
8. [Datos de prueba, menús y vistas (`form`, `tree`, `calendar` y `many2many_tags`)](#8-datos-de-prueba-menús-y-vistas-form-tree-calendar-y-many2many_tags)
   - 8.1. [Juego de datos de verificación](#81-juego-de-datos-de-verificación)
   - 8.2. [Menús de navegación y vistas `form` / `tree` con `many2many_tags`](#82-menús-de-navegación-y-vistas-form--tree-con-many2many_tags)
   - 8.3. [Vista `calendar` y filtro/agrupación por defecto por `carnet`](#83-vista-calendar-y-filtroagrupación-por-defecto-por-carnet)
9. [Informes QWeb en HTML y PDF](#9-informes-qweb-en-html-y-pdf)
   - 9.1. [Plantillas corporativas vinculadas al menú Imprimir](#91-plantillas-corporativas-vinculadas-al-menú-imprimir)
   - 9.2. [Verificación de renderizado HTML y PDF (`wkhtmltopdf`)](#92-verificación-de-renderizado-html-y-pdf-wkhtmltopdf)
10. [Restricciones SQL y verificación en Odoo y PostgreSQL](#10-restricciones-sql-y-verificación-en-odoo-y-postgresql)
    - 10.1. [Validación de restricciones `UNIQUE` en la interfaz de Odoo](#101-validación-de-restricciones-unique-en-la-interfaz-de-odoo)
    - 10.2. [Auditoría de tablas, modelos y restricciones en PostgreSQL (`psql`)](#102-auditoría-de-tablas-modelos-y-restricciones-en-postgresql-psql)
11. [Automatización de pruebas y conclusiones finales](#11-automatización-de-pruebas-y-conclusiones-finales)
    - 11.1. [Scripts auxiliares de despliegue y validación](#111-scripts-auxiliares-de-despliegue-y-validación)
    - 11.2. [Matriz de verificación y conclusiones](#112-matriz-de-verificación-y-conclusiones)

---

## 1. Introducción y arquitectura del entorno de desarrollo

### 1.1. Objetivos de la práctica

La **Práctica 3 de la UT03** tiene como objetivo preparar un entorno de desarrollo profesional para **Odoo 17 Community** y construir desde cero un primer módulo funcional completo denominado **`autoescuela`**. El desarrollo abarca todo el ciclo de vida de un módulo personalizado en Odoo:

1. **Preparación y auditoría del servidor Linux** (Ubuntu Server 24.04 LTS), verificación de servicios (`postgresql` y `odoo.service`), comprobación de `addons_path`, instalación de la librería `python3-openpyxl` y creación del esqueleto base mediante `odoo-bin scaffold`.
2. **Flujo de trabajo remoto cliente-servidor** desde Windows 10 hacia Ubuntu Server utilizando **Visual Studio Code** y **Remote-SSH** autenticado mediante clave criptográfica `ed25519`.
3. **Configuración corporativa** de la empresa principal (`IES Alonso de Avellaneda`) y activación de la divisa euro (`EUR`) para su integración en vistas monetarias e informes.
4. **Diseño e implementación del modelo entidad-relación** (`Autoescuela`, `Profesor`, `Alumno` y `Examen`), incorporando relaciones `One2many`, `Many2one` y `Many2many`, cálculo automático de antigüedad con `relativedelta`, secuencia correlativa `SGE`, formateo de nombre mostrado (`_compute_display_name`) y restricciones SQL `UNIQUE`.
5. **Seguridad basada en roles** con herencia de grupos (`Gestor` y `Director`) y matriz de control de acceso (`ir.model.access.csv`).
6. **Diseño de interfaz y experiencia de usuario**: menús, vistas `tree`, `form`, `calendar`, filtros/agrupaciones por defecto mediante `context` y etiquetas interactivas `widget="many2many_tags"`.
7. **Generación de informes QWeb** exportables tanto en HTML como en PDF con `wkhtmltopdf`, más la verificación integral tanto desde la interfaz web de Odoo como directamente sobre el catálogo de **PostgreSQL**.

### 1.2. Ficha técnica del servidor Ubuntu y del equipo cliente Windows

La práctica se ha ejecutado en una arquitectura real de dos equipos conectados en red local: un servidor Linux dedicado a ejecutar Odoo 17 y PostgreSQL, y una estación de trabajo Windows 10 desde la que se ha realizado la edición remota, el despliegue y las pruebas funcionales.

| Componente | Especificación verificada |
| :--- | :--- |
| **Servidor destino** | `ubuntuserver24lts` — Ubuntu Server 24.04 LTS |
| **Dirección IP del servidor** | `172.16.5.201/16` (interfaz `enp0s8`) |
| **Servicio web ERP** | `odoo.service` — Odoo 17 Community en `http://172.16.5.201:8069` (`0.0.0.0:8069`, `--dev=all`) |
| **Base de datos** | `postgresql.service` en `127.0.0.1:5432` — base de datos `test` (idioma `es_ES`) |
| **Versión de Python (servidor)** | `Python 3.12.3` con `python3-openpyxl` (`3.1.2+dfsg-6`) |
| **Configuración de Odoo** | `/home/odoo/conf/odoo-server.conf` |
| **Ruta del módulo personalizado** | `/home/odoo/odoo/addons/autoescuela` (propietario `odoo:odoo`) |
| **Accesos SSH** | `alumno@172.16.5.201` (administración con `sudo`) y `odoo@172.16.5.201` (servicio y código) |
| **Equipo cliente** | Windows 10 (`C:\Users\alumno\practica3`), Visual Studio Code `1.149.0 (x64)`, Python `3.12.10`, Playwright `1.65.2`, Pillow `13.0.0`, Paramiko |
| **Motor de informes PDF** | `wkhtmltopdf` (`/usr/local/bin/wkhtmltopdf`) |

---

## 2. Preparación del servidor Ubuntu, `openpyxl` y esqueleto del módulo

### 2.1. Auditoría de servicios, Python 3 y `addons_path`

Antes de iniciar la codificación del módulo se realizó una auditoría completa del servidor `ubuntuserver24lts` para verificar el estado de los demonios, la versión del intérprete de Python y la correcta declaración de rutas de módulos personalizados en el archivo de configuración de Odoo:

**1. Comprobación de servicios activos (`postgresql` y `odoo`) y puerto de escucha:**

```bash
hostname && ip -brief addr show enp0s8
systemctl is-active postgresql odoo
ss -tlnp | grep 8069
```

Ambos servicios respondieron `active`. Asimismo, se confirmó que la unidad `/etc/systemd/system/odoo.service` se ejecuta bajo el usuario del sistema `odoo` con la opción `--dev=all`, escuchando en todas las interfaces por el puerto TCP `8069` (`0.0.0.0:8069`).

**2. Versión del intérprete de Python:**

```bash
python3 --version
```

El sistema dispone de `Python 3.12.3`, plenamente compatible con Odoo 17.

**3. Revisión de `/home/odoo/conf/odoo-server.conf`:**

```bash
sudo cat /home/odoo/conf/odoo-server.conf
```

Se verificaron los parámetros críticos dentro de la sección `[options]`:

- `addons_path = /home/odoo/odoo/odoo/addons,/home/odoo/odoo/addons` — queda confirmada la inclusión del directorio de módulos personalizados `/home/odoo/odoo/addons`.
- `db_host = 127.0.0.1`, `db_port = 5432`, `db_user = odoo` y `db_password = odoo`.

![Figura 1. Auditoría inicial del servidor Ubuntu Server 24.04 LTS: servicios postgresql y odoo activos, Python 3.12.3, addons_path y puerto 8069.](imagenes_p3/01_estado_servidor_addons.png)

*Figura 1. Auditoría inicial del servidor Ubuntu Server 24.04 LTS: servicios `postgresql` y `odoo` activos, `Python 3.12.3`, verificación de `addons_path` en `odoo-server.conf` y escucha en el puerto `8069`.*

### 2.2. Verificación de `python3-openpyxl` y reinicio de `odoo.service`

Para habilitar el soporte de lectura y generación de hojas de cálculo en formato Excel (`.xlsx`) desde módulos de Odoo 17, se comprobó la disponibilidad del paquete del sistema `python3-openpyxl` y su importación directa en el intérprete:

```bash
if dpkg -s python3-openpyxl >/dev/null 2>&1; then
  dpkg-query -W -f='Package: ${Package}\nStatus: ${Status}\nVersion: ${Version}\n' python3-openpyxl
else
  sudo apt-get update && sudo apt-get install -y python3-openpyxl
fi
python3 -c "import openpyxl; print('openpyxl import OK -> version', openpyxl.__version__)"
```

El resultado confirmó que el paquete **`python3-openpyxl`** se encontraba correctamente instalado (`install ok installed`, versión `3.1.2+dfsg-6`) y que la importación en Python devolvía `openpyxl import OK -> version 3.1.2`.

Seguidamente se reinició el servicio `odoo.service` y se verificó su estado tras el arranque:

```bash
sudo systemctl restart odoo.service
systemctl is-active odoo.service
systemctl status odoo.service --no-pager -n 3
ss -tlnp | grep 8069
```

El servicio retomó el estado `active (running)` de manera inmediata, manteniendo la escucha en `0.0.0.0:8069` sin errores en el registro de arranque.

![Figura 2. Comprobación del paquete python3-openpyxl, importación en Python 3.12.3 y reinicio limpio de odoo.service.](imagenes_p3/02_instalar_openpyxl_reinicio.png)

*Figura 2. Comprobación del paquete `python3-openpyxl` (`3.1.2`), prueba de importación en Python 3 y reinicio verificado de `odoo.service`.*

### 2.3. Generación y preparación de la estructura `scaffold` y permisos

Para disponer de la estructura estándar exigida por el cargador de módulos de Odoo, se comprobó el directorio `/home/odoo/odoo/addons/autoescuela` creado mediante la utilidad oficial `odoo-bin scaffold`:

```bash
MOD_DIR="/home/odoo/odoo/addons/autoescuela"
if sudo test -d "$MOD_DIR"; then
  echo "EXISTE -> conservando estructura"
else
  sudo -u odoo python3 /home/odoo/odoo/odoo-bin scaffold autoescuela /home/odoo/odoo/addons
fi
```

Sobre el esqueleto inicial (`__init__.py`, `__manifest__.py`, `controllers/`, `demo/`, `models/`, `security/ir.model.access.csv` y `views/`), se crearon los subdirectorios adicionales necesarios para las secuencias, los informes QWeb y el icono de la aplicación, y se normalizaron la propiedad y los permisos para el usuario de servicio `odoo`:

```bash
sudo -u odoo mkdir -p \
  /home/odoo/odoo/addons/autoescuela/data \
  /home/odoo/odoo/addons/autoescuela/reports \
  /home/odoo/odoo/addons/autoescuela/static/description

sudo chown -R odoo:odoo /home/odoo/odoo/addons/autoescuela
sudo chmod -R u+rwX,g+rwX,o+rX /home/odoo/odoo/addons/autoescuela
```

La comprobación final confirmó que el 100 % de carpetas y archivos pertenece a `odoo:odoo` (`0` elementos fuera de propietario), con permisos `drwxrwxr-x` en directorios y `-rw-rw-r--` en ficheros.

![Figura 3. Estructura scaffold del módulo autoescuela con carpetas data, reports y static/description y verificación de propiedad odoo:odoo.](imagenes_p3/03_scaffold_autoescuela.png)

*Figura 3. Estructura `scaffold` del módulo `autoescuela`, creación de subdirectorios adicionales (`data`, `reports`, `static/description`) y verificación de propiedad `odoo:odoo`.*

---

## 3. Flujo de desarrollo remoto con Visual Studio Code y SSH

### 3.1. Instalación de Visual Studio Code y extensiones

Con el servidor preparado, el desarrollo del código Python y XML se configuró desde el equipo cliente Windows 10 mediante **Visual Studio Code 1.149.0 (x64)** instalado en modo usuario. Se incorporaron las siguientes extensiones para dotar al editor de autocompletado, análisis estático, lectura de ficheros CSV de seguridad y edición remota sobre el servidor Ubuntu:

| Extensión | Versión | Finalidad en el desarrollo Odoo |
| :--- | :---: | :--- |
| `ms-python.python` | `2026.10.0` | Soporte Python con `vscode-pylance`, `debugpy` y gestión de entornos |
| `ms-vscode-remote.remote-ssh` | `0.128.0` | Edición remota directa sobre Ubuntu Server (`remote-ssh-edit` y `remote-explorer`) |
| `mechatroner.rainbow-csv` | `3.24.1` | Coloreado por columnas para auditar `security/ir.model.access.csv` sin errores de coma |
| `ms-vscode.vscode-typescript-next` | `6.0.20260416` | Soporte avanzado para recursos web y plantillas auxiliares |

### 3.2. Autenticación por clave SSH `ed25519` y conexión Remote-SSH

Para trabajar de forma ágil y segura sin introducir contraseñas en cada apertura de ventana o transferencia SFTP, se configuró autenticación mediante par de claves asimétricas `ed25519`:

1. Se generó la clave en el cliente Windows en `C:\Users\alumno\.ssh\id_ed25519` y `id_ed25519.pub`.
2. Se autorizó la clave pública en `~/.ssh/authorized_keys` tanto para el usuario `odoo` (propietario del código fuente en `/home/odoo/odoo/addons/autoescuela`) como para el usuario `alumno` (administración del servicio `odoo.service`).
3. Se configuró `C:\Users\alumno\.ssh\config` definiendo los alias `172.16.5.201`, `odoo-server` y `ubuntu-alumno`, permitiendo abrir la carpeta remota del módulo directamente en el explorador de VS Code.

![Figura 4. Visual Studio Code conectado mediante Remote-SSH al servidor 172.16.5.201 mostrando el árbol del módulo autoescuela y el archivo __manifest__.py.](imagenes_p3/04_vscode_ssh.png)

*Figura 4. Entorno Visual Studio Code conectado por Remote-SSH (`SSH: 172.16.5.201`) editando directamente el archivo `__manifest__.py` dentro de `/home/odoo/odoo/addons/autoescuela`.*

---

## 4. Configuración de la empresa principal en Odoo 17

### 4.1. Datos corporativos de IES Alonso de Avellaneda y divisa EUR

Antes de generar los informes del módulo se personalizó la compañía principal (`res.company`, id `1`) dentro de la base de datos `test` (idioma `es_ES`). De este modo, el diseño estándar de cabecera externa (`web.external_layout`) utilizado por todos los informes QWeb incorpora automáticamente los datos oficiales del centro educativo:

| Campo de empresa (`res.company`) | Valor configurado |
| :--- | :--- |
| **Nombre de la empresa** | `IES Alonso de Avellaneda` |
| **Dirección** | `C. de Vitoria, 3` |
| **Código postal y ciudad** | `28804 Alcalá de Henares` |
| **Provincia y país** | `Madrid (ES)`, `España` |
| **Teléfono** | `+34 918 89 47 11` |
| **Correo electrónico** | `ies.alonsodeavellan.alcala@educa.madrid.org` |
| **Sitio web** | `https://site.educa.madrid.org/ies.alonsodeavellan.alcala/` |
| **Divisa activada para exámenes** | `EUR` (`res.currency`, id `126`, asignada por defecto al campo `moneda_id`) |

Tras guardar la ficha de empresa y activar la divisa euro (`EUR`), se reinició `odoo.service` por SSH comprobando un arranque limpio sin incidencias en `/home/odoo/odoo.log`.

![Figura 5. Perfil de la empresa principal IES Alonso de Avellaneda configurado en Odoo 17.](imagenes_p3/05_perfil_empresa.png)

*Figura 5. Configuración del perfil de la empresa principal `IES Alonso de Avellaneda` en la base de datos `test` de Odoo 17.*

---

## 5. Estructura final, manifiesto, icono e instalación de `autoescuela`

### 5.1. Árbol de ficheros del módulo desplegado

Para mantener el módulo limpio y libre de ficheros plantilla no utilizados, se retiraron los archivos residuales del `scaffold` inicial (`controllers/`, `demo/`, `views/views.xml` y `views/templates.xml`) y se desplegó la estructura definitiva en `/home/odoo/odoo/addons/autoescuela` con propiedad `odoo:odoo`:

```text
/home/odoo/odoo/addons/autoescuela/
├── __init__.py
├── __manifest__.py
├── data/
│   └── autoescuela_sequence.xml
├── models/
│   ├── __init__.py
│   └── models.py
├── reports/
│   ├── autoescuela_alumno_report.xml
│   ├── autoescuela_autoescuela_report.xml
│   ├── autoescuela_examen_report.xml
│   └── autoescuela_profesor_report.xml
├── security/
│   ├── autoescuela_security.xml
│   └── ir.model.access.csv
├── static/
│   └── description/
│       └── icon.png                (140x140 px PNG generado con Python + Pillow)
└── views/
    ├── autoescuela_alumno_view.xml
    ├── autoescuela_autoescuela_view.xml
    ├── autoescuela_examen_view.xml
    ├── autoescuela_menus.xml
    └── autoescuela_profesor_view.xml
```

### 5.2. Manifiesto (`__manifest__.py`) e icono corporativo (`140×140 px`)

- **Icono personalizado (`static/description/icon.png`)**: generado programáticamente en Python con la librería **Pillow** (`140×140` píxeles, PNG), compuesto por un fondo azul corporativo con esquinas redondeadas, un volante estilizado, la placa verde reglamentaria **`L`** de conductor novel y la banda inferior **`AUTOESCUELA`**.
- **Manifiesto (`__manifest__.py`)**: declara el módulo como aplicación independiente (`'application': True`, `'installable': True`), en categoría `'Services'`, versión `'17.0.1.0.0'`, licencia LGPL-3 y dependencias `'depends': ['base', 'web']`. El listado `'data'` respeta estrictamente el orden de dependencias de Odoo:

| Orden | Fichero en `'data'` | Rol en la carga del módulo |
| :---: | :--- | :--- |
| 1 | `security/autoescuela_security.xml` | Crea la categoría `Autoescuela` y los grupos `Gestor` y `Director` |
| 2 | `security/ir.model.access.csv` | Asigna los permisos CRUD de cada modelo a los grupos recién creados |
| 3 | `data/autoescuela_sequence.xml` | Registra la secuencia `SGE` con `noupdate="1"` |
| 4 | `views/autoescuela_autoescuela_view.xml` | Vistas y acción de ventana para `autoescuela.autoescuela` |
| 5 | `views/autoescuela_profesor_view.xml` | Vistas y acción de ventana para `autoescuela.profesor` |
| 6 | `views/autoescuela_alumno_view.xml` | Vistas y acción de ventana para `autoescuela.alumno` |
| 7 | `views/autoescuela_examen_view.xml` | Vistas `tree`, `form`, `calendar`, búsqueda y acción para `autoescuela.examen` |
| 8 | `views/autoescuela_menus.xml` | Menú raíz y submenús referenciando las acciones anteriores |
| 9–12 | `reports/autoescuela_*_report.xml` | Acciones de informe y plantillas QWeb de las cuatro entidades |

### 5.3. Instalación en modo desarrollador y modo superusuario

Desde la interfaz web de Odoo (`http://172.16.5.201:8069`) se activaron el **modo desarrollador** (`?debug=1`) y el **modo superusuario** (`/web/become`, identificable por la banda rayada amarilla y negra en la esquina superior derecha). A continuación se ejecutó **Actualizar lista de aplicaciones**, se localizó la aplicación **`Autoescuela`** (`ir.module.module` id `636`) y se completó su instalación verificando su estado `Instalado`, versión `17.0.1.0.0` e icono corporativo.

![Figura 6. Ficha de la aplicación Autoescuela instalada en Odoo 17 en modo desarrollador y superusuario con icono personalizado.](imagenes_p3/06_aplicacion_autoescuela.png)

*Figura 6. Ficha técnica del módulo `Autoescuela` (`17.0.1.0.0`) instalado en la base de datos `test`, mostrando el icono personalizado `140×140 px`, el modo desarrollador y el modo superusuario activos.*

---

## 6. Modelo entidad-relación y secuencia automática `SGE`

### 6.1. Diseño relacional de `Autoescuela`, `Profesor`, `Alumno` y `Examen`

La lógica de negocio de la aplicación se articula alrededor de cuatro entidades persistentes gestionadas por el ORM de Odoo sobre PostgreSQL:

- Una **Autoescuela** (`autoescuela.autoescuela`) imparte clases mediante varios **Profesores** (`1:N`), matricula a múltiples **Alumnos** (`1:N`) y participa en múltiples **Exámenes** (`N:M`).
- Un **Profesor** (`autoescuela.profesor`) pertenece a una **Autoescuela** (`N:1`), tutoriza a varios **Alumnos** (`1:N`), garantiza un **DNI único** a nivel SQL y calcula automáticamente su **antigüedad** en años completos a partir de su fecha de incorporación.
- Un **Alumno** (`autoescuela.alumno`) pertenece a una **Autoescuela** (`N:1`), tiene asignado un **Profesor** (`N:1`), realiza múltiples **Exámenes** (`1:N`) y garantiza una **matrícula única** a nivel SQL.
- Un **Examen** (`autoescuela.examen`) corresponde a un **Alumno** obligatorio (`N:1`), puede estar vinculado a una o varias **Autoescuelas** (`N:M` mediante la tabla intermedia `autoescuela_autoescuela_examen_rel`), obtiene un código correlativo automático con prefijo **`SGE`**, gestiona importe y divisa (`Monetary` + `res.currency`) y presenta un nombre calculado en formato `Código Examen: SGE00001 - Carnet: B`.

| Entidad origen | Cardinalidad | Entidad destino | Campo ORM / Tabla intermedia |
| :--- | :---: | :--- | :--- |
| `autoescuela.autoescuela` | `1 : N` | `autoescuela.profesor` | `profesor_ids` (`One2many`) ↔ `autoescuela_id` (`Many2one`) |
| `autoescuela.autoescuela` | `1 : N` | `autoescuela.alumno` | `alumno_ids` (`One2many`) ↔ `autoescuela_id` (`Many2one`) |
| `autoescuela.profesor` | `1 : N` | `autoescuela.alumno` | `alumno_ids` (`One2many`) ↔ `profesor_id` (`Many2one`) |
| `autoescuela.alumno` | `1 : N` | `autoescuela.examen` | `examen_ids` (`One2many`) ↔ `alumno_id` (`Many2one`, obligatorio) |
| `autoescuela.autoescuela` | `N : M` | `autoescuela.examen` | `examen_ids` ↔ `autoescuela_ids` (`autoescuela_autoescuela_examen_rel`) |

### 6.2. Especificación técnica de los modelos ORM (`models/models.py`)

El fichero `models/models.py` define los cuatro modelos con sus atributos, métodos computados y restricciones de integridad:

1. **`autoescuela.autoescuela`** *(Autoescuela)*:
   - Campos básicos: `name` (`Char`, `required=True`), `domicilio` (`Char`), `localidad` (`Char`), `provincia` (`Char`), `contacto` (`Char`).
   - Relaciones: `examen_ids` (`Many2many` hacia `autoescuela.examen` compartiendo la tabla `autoescuela_autoescuela_examen_rel`), `profesor_ids` (`One2many` hacia `autoescuela.profesor`) y `alumno_ids` (`One2many` hacia `autoescuela.alumno`).

2. **`autoescuela.profesor`** *(Profesor de Autoescuela)*:
   - Campos: `name` (`Char`, `required=True`), `dni` (`Char`, `required=True`), `coche` (`Char`), `matricula` (`Char`), `autoescuela_id` (`Many2one` → `autoescuela.autoescuela`), `incorporacion` (`Date`), `alumno_ids` (`One2many` → `autoescuela.alumno`).
   - Campo calculado y almacenado: `antiguedad` (`Integer`, `compute='_compute_antiguedad'`, `store=True`), que emplea `dateutil.relativedelta.relativedelta(date.today(), record.incorporacion).years` para obtener los años exactos de servicio.
   - Restricción SQL (`_sql_constraints`): `('dni_unique', 'UNIQUE(dni)', 'El DNI del profesor debe ser único.')`.

3. **`autoescuela.alumno`** *(Alumno de Autoescuela)*:
   - Campos: `name` (`Char`, `required=True`), `dni` (`Char`, `required=True`), `domicilio` (`Char`), `matricula` (`Char`), `autoescuela_id` (`Many2one` → `autoescuela.autoescuela`), `profesor_id` (`Many2one` → `autoescuela.profesor`), `examen_ids` (`One2many` → `autoescuela.examen`).
   - Restricción SQL (`_sql_constraints`): `('matricula_unique', 'UNIQUE(matricula)', 'La matrícula del alumno debe ser única.')`.

4. **`autoescuela.examen`** *(Examen de Autoescuela)*:
   - Campos: `name` (`Char`, `readonly=True`, `copy=False`, `default='Autogenerado'`), `fecha` (`Date`), `autoescuela_ids` (`Many2many` → `autoescuela.autoescuela`), `alumno_id` (`Many2one` → `autoescuela.alumno`, `required=True`), `moneda_id` (`Many2one` → `res.currency`, por defecto `EUR`), `precio` (`Monetary`, `currency_field='moneda_id'`), `clases` (`Integer`), `carnet` (`Char`, `required=True`, con texto `help` explicando los permisos `AM`, `A1`, `A2`, `A` y `B`) y `aprobado` (`Boolean`).
   - Generación de código en creación: sobreescritura de `@api.model_create_multi def create(self, vals_list)` invocando `self.env['ir.sequence'].next_by_code('autoescuela.examen')`.
   - Nombre mostrado adaptado a Odoo 17 (`_compute_display_name`): asigna a cada registro la cadena `'Código Examen: {código} - Carnet: {carnet}'`, que se propaga automáticamente a migas de pan, etiquetas `many2many_tags` y eventos del calendario.

### 6.3. Secuencia automática `SGE` (`data/autoescuela_sequence.xml`)

La numeración correlativa de los exámenes se definió en `data/autoescuela_sequence.xml` dentro de un bloque `<data noupdate="1">` para que futuras actualizaciones del módulo no reinicien el contador:

| Parámetro de `ir.sequence` | Valor configurado |
| :--- | :--- |
| **ID externo XML** | `ir_sequence_autoescuela_examen` |
| **Código (`code`)** | `autoescuela.examen` |
| **Prefijo (`prefix`)** | `SGE` |
| **Relleno numérico (`padding`)** | `5` dígitos |
| **Siguiente número (`number_next`)** | `1` |
| **Incremento (`number_increment`)** | `1` |
| **Ámbito de compañía (`company_id`)** | `False` (global para el entorno) |

Al crear cada registro de `autoescuela.examen`, la secuencia emite automáticamente los identificadores `SGE00001`, `SGE00002`, `SGE00003`, `SGE00004`, etc., evitando duplicidades y errores manuales.

---

## 7. Seguridad, perfiles jerárquicos y control de acceso

### 7.1. Categoría de seguridad y herencia `Gestor` → `Director`

En `security/autoescuela_security.xml` se creó la categoría de aplicación **`Autoescuela`** (`module_category_autoescuela`) y dos grupos de usuarios organizados jerárquicamente:

- **`Autoescuela / Gestor`** (`group_autoescuela_gestor`): hereda del grupo base de usuarios internos (`base.group_user`). Puede consultar las autoescuelas registradas y operar con control completo (lectura, escritura, creación y borrado) sobre profesores, alumnos y exámenes.
- **`Autoescuela / Director`** (`group_autoescuela_director`): hereda directamente de `group_autoescuela_gestor` mediante `implied_ids`. Gracias a esta herencia, cualquier usuario perteneciente al grupo `Director` adquiere automáticamente todos los permisos del `Gestor` y añade el control total sobre las fichas de `autoescuela.autoescuela`.

### 7.2. Matriz de permisos ACL (`security/ir.model.access.csv`)

El control de acceso a nivel de modelo se formalizó en `security/ir.model.access.csv` siguiendo la matriz verificada en Odoo:

| Modelo técnico | Grupo `Gestor` (L, E, C, B) | Grupo `Director` (L, E, C, B) | Permiso efectivo `Director` |
| :--- | :---: | :---: | :--- |
| `autoescuela.autoescuela` | `1, 0, 0, 0` *(solo lectura)* | `1, 1, 1, 1` *(control total)* | Control total (lectura, escritura, creación, borrado) |
| `autoescuela.profesor` | `1, 1, 1, 1` *(control total)* | *(heredado vía `implied_ids`)* | Control total |
| `autoescuela.alumno` | `1, 1, 1, 1` *(control total)* | *(heredado vía `implied_ids`)* | Control total |
| `autoescuela.examen` | `1, 1, 1, 1` *(control total)* | *(heredado vía `implied_ids`)* | Control total |

![Figura 7. Registro de los cuatro modelos autoescuela.* en ir.model, herencia del grupo Director sobre Gestor y permisos ACL en Odoo 17.](imagenes_p3/07_modelos_y_seguridad.png)

*Figura 7. Comprobación en Ajustes Técnicos de Odoo 17: (1) los cuatro modelos `autoescuela.*` registrados en `ir.model`, (2) herencia `implied_ids` de `Director` sobre `Gestor`, (3) permisos ACL de `Gestor` y (4) permisos ACL ampliados de `Director`.*

---

## 8. Datos de prueba, menús y vistas (`form`, `tree`, `calendar` y `many2many_tags`)

### 8.1. Juego de datos de verificación

Con el fin de validar de forma exhaustiva las relaciones entre modelos, la secuencia `SGE`, el cálculo automático de antigüedad, los filtros por permiso y los informes QWeb, se cargó un conjunto coherente de registros de prueba en la base de datos `test`:

- **Autoescuelas (2)**:
  - `Autoescuela Cervantes` (`C. Mayor, 42`, Alcalá de Henares, Madrid, `918 88 12 34 - info@cervantes-vial.es`).
  - `Autoescuela Complutum` (`Av. de Guadalajara, 18`, Alcalá de Henares, Madrid, `918 82 56 78 - contacto@complutum-vial.es`).
- **Profesores (2)**:
  - `Carlos Martínez López` — DNI `12345678A`, vehículo `Seat Ibiza 1.0 TSI` (`4521KLM`), `Autoescuela Cervantes`, incorporación `15/05/2018` → **Antigüedad calculada: `8` años**.
  - `Laura Gómez Ruiz` — DNI `87654321B`, vehículo `Volkswagen Golf 1.5` (`7834MNP`), `Autoescuela Complutum`, incorporación `01/09/2021` → **Antigüedad calculada: `5` años**.
- **Alumnos (3)**:
  - `Javier Fernández Pérez` (`MAT-2026-001`), `Marta Sánchez Torres` (`MAT-2026-002`) y `Diego Navarro Gil` (`MAT-2026-003`).
- **Exámenes (4)**:

| Código (`SGE`) | Fecha | Alumno | Carnet | Clases | Precio | Aprobado | Nombre mostrado (`_compute_display_name`) |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| `SGE00001` | `03/12/2026` | Javier Fernández Pérez | `B` | `15` | `180,00 €` | Sí | `Código Examen: SGE00001 - Carnet: B` |
| `SGE00002` | `04/12/2026` | Marta Sánchez Torres | `A2` | `22` | `240,00 €` | No | `Código Examen: SGE00002 - Carnet: A2` |
| `SGE00003` | `05/12/2026` | Diego Navarro Gil | `A1` | `10` | `150,00 €` | Sí | `Código Examen: SGE00003 - Carnet: A1` |
| `SGE00004` | `09/12/2026` | Marta Sánchez Torres | `B` | `18` | `210,00 €` | Sí | `Código Examen: SGE00004 - Carnet: B` |

### 8.2. Menús de navegación y vistas `form` / `tree` con `many2many_tags`

El archivo `views/autoescuela_menus.xml` construye la navegación principal de la aplicación:

- **Menú raíz `Autoescuela`**: configurado con `web_icon="autoescuela,static/description/icon.png"` para mostrarse en el lanzador de aplicaciones de Odoo 17.
- **Cuatro submenús operativos**: **Autoescuelas**, **Profesores**, **Alumnos** y **Exámenes por Alumno**, enlazados a sus respectivas acciones `ir.actions.act_window`.

En las vistas de formulario (`form`) y lista (`tree`), las relaciones muchos a muchos (`autoescuela_ids` en Exámenes y `examen_ids` en Autoescuelas) incorporan **`widget="many2many_tags"`**, presentando etiquetas visuales compactas que muestran los nombres de las autoescuelas asociadas o los códigos formateados de cada examen. En la tabla de profesores se muestra la columna `Antigüedad (años)` calculada en tiempo real (`8` y `5` años).

![Figura 8. Menús de Autoescuela, vista formulario de Examen con secuencia SGE00001 y widget many2many_tags, y vistas tree de Autoescuelas y Profesores.](imagenes_p3/08_vistas_menus_y_tags.png)

*Figura 8. Menú raíz y submenús de `Autoescuela`, vista formulario de `SGE00001` con divisa `EUR` y `widget="many2many_tags"`, junto a las vistas lista (`tree`) de Autoescuelas y Profesores con antigüedad calculada.*

### 8.3. Vista `calendar` y filtro/agrupación por defecto por `carnet`

En `views/autoescuela_examen_view.xml`, la acción `action_autoescuela_examen` habilita los modos `view_mode="tree,form,calendar"` e incluye el contexto:

```xml
<field name="context">{'search_default_group_by_carnet': 1}</field>
```

Esta configuración produce dos comportamientos verificados en la interfaz:

1. **Agrupación/filtro por `Carnet` activa al abrir la vista**: la barra de búsqueda aplica automáticamente la etiqueta de agrupación por `Carnet`, desglosando la lista en los bloques **`A1 (1)`**, **`A2 (1)`** y **`B (2)`** con subtotales automáticos de clases e importes.
2. **Vista calendario (`<calendar date_start="fecha" color="carnet">`)**: representa los exámenes sobre la cuadrícula semanal/mensual coloreados por tipo de permiso (`B`, `A2`, `A1`) e identificados por su `_compute_display_name` completo (`Código Examen: SGE00001 - Carnet: B`, `Código Examen: SGE00002 - Carnet: A2`, `Código Examen: SGE00003 - Carnet: A1`).

![Figura 9. Vista calendario de exámenes coloreada por permiso y vista lista agrupada por defecto por Carnet mediante context.](imagenes_p3/09_calendario_y_filtro_carnet.png)

*Figura 9. Parte superior: vista `calendar` de exámenes con nombre formateado y codificación de color por permiso. Parte inferior: vista `tree` con la agrupación por defecto por `Carnet` activa (`A1`, `A2`, `B`).*

---

## 9. Informes QWeb en HTML y PDF

### 9.1. Plantillas corporativas vinculadas al menú Imprimir

En el directorio `reports/` se definieron cuatro acciones de informe (`ir.actions.report`) vinculadas mediante `binding_model_id` al menú **Imprimir** de cada modelo del módulo (`Autoescuela`, `Profesor`, `Alumno` y `Examen`). Todas las plantillas QWeb heredan la estructura estándar de Odoo mediante `web.html_container` y `web.external_layout`, lo que garantiza que la cabecera corporativa configurada para **`IES Alonso de Avellaneda`** (`C. de Vitoria, 3 · 28804 Alcalá de Henares · Madrid · España`) y la numeración de páginas aparezcan de forma homogénea en todos los documentos.

### 9.2. Verificación de renderizado HTML y PDF (`wkhtmltopdf`)

Se comprobó el renderizado completo de los cuatro informes tanto en formato web (`/report/html/...`) como en documento PDF generado por el motor `wkhtmltopdf` (`/report/pdf/...`), confirmando en todos los casos código de respuesta `HTTP 200` y cabecera binaria `%PDF-` válida:

| Informe | Plantilla QWeb | Verificación HTML | Verificación PDF (`wkhtmltopdf`) |
| :--- | :--- | :---: | :---: |
| **Ficha de Autoescuela** | `autoescuela.report_autoescuela_template` | `HTTP 200` (`29 580 B`) | `HTTP 200` (`30 964 B`, `%PDF-` válido) |
| **Ficha de Profesor** | `autoescuela.report_profesor_template` | `HTTP 200` (`25 952 B`) | `HTTP 200` (`27 786 B`, `%PDF-` válido) |
| **Ficha de Alumno** | `autoescuela.report_alumno_template` | `HTTP 200` (`25 826 B`) | `HTTP 200` (`28 018 B`, `%PDF-` válido) |
| **Ficha de Examen** | `autoescuela.report_examen_template` | `HTTP 200` (`26 388 B`) | `HTTP 200` (`28 595 B`, `%PDF-` válido) |

![Figura 10. Comparativa de informe QWeb en HTML (Ficha de Autoescuela) y PDF renderizado por wkhtmltopdf (Ficha de Examen) con cabecera de IES Alonso de Avellaneda.](imagenes_p3/10_informes_html_pdf.png)

*Figura 10. Comparativa de salida QWeb: izquierda, informe HTML de Ficha de Autoescuela (`Autoescuela Cervantes` con tablas de profesores, alumnos y exámenes); derecha, informe PDF renderizado por `wkhtmltopdf` para el examen `SGE00001`.*

---

## 10. Restricciones SQL y verificación en Odoo y PostgreSQL

### 10.1. Validación de restricciones `UNIQUE` en la interfaz de Odoo

Las restricciones `_sql_constraints` declaradas en `models/models.py` se traducen directamente en restricciones nativas de integridad en PostgreSQL (`pg_constraint` en la base de datos `test`):

- **`autoescuela_alumno_matricula_unique`** → `UNIQUE (matricula)` en la tabla `autoescuela_alumno`.
- **`autoescuela_profesor_dni_unique`** → `UNIQUE (dni)` en la tabla `autoescuela_profesor`.

Para comprobar su funcionamiento efectivo desde la experiencia del usuario final, se realizaron dos intentos controlados de inserción duplicada en la interfaz web de Odoo 17:

1. **Intento de alta de alumno con matrícula duplicada (`MAT-2026-001`)**: Odoo interceptó la violación de unicidad de PostgreSQL y bloqueó el guardado mostrando el diálogo: **«No se puede completar la operación: La matrícula del alumno debe ser única.»**
2. **Intento de alta de profesor con DNI duplicado (`12345678A`)**: Odoo bloqueó igualmente la operación mostrando el diálogo: **«No se puede completar la operación: El DNI del profesor debe ser único.»**

![Figura 11. Bloqueo en la interfaz de Odoo 17 ante el intento de duplicar la matrícula de un alumno y el DNI de un profesor por restricciones SQL UNIQUE.](imagenes_p3/11_restricciones_sql.png)

*Figura 11. Verificación en interfaz de las restricciones SQL `UNIQUE`: bloqueo inmediato al guardar un alumno con matrícula repetida `MAT-2026-001` (izquierda) y un profesor con DNI repetido `12345678A` (derecha).*

### 10.2. Auditoría de tablas, modelos y restricciones en PostgreSQL (`psql`)

Adicionalmente a la verificación en la interfaz web, se documenta y ejecuta la batería completa de consultas `psql` sobre el motor PostgreSQL (`127.0.0.1:5432`, usuario `odoo`, base de datos `test`) para auditar el estado real del esquema creado por el ORM:

**1. Listar bases de datos disponibles y confirmar la instalación de `autoescuela`:**

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d postgres -c "\l"
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test -c \
  "SELECT name, state, latest_version FROM ir_module_module WHERE name = 'autoescuela';"
```

**2. Listar todas las tablas `autoescuela_*` generadas por el ORM** (incluyendo la tabla relacional `autoescuela_autoescuela_examen_rel`):

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test -c "\dt autoescuela_*"
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test -c \
  "SELECT table_schema, table_name FROM information_schema.tables \
   WHERE table_schema = 'public' AND table_name LIKE 'autoescuela_%' ORDER BY table_name;"
```

**3. Consultar modelos registrados en `ir_model` y restricciones `UNIQUE` en `pg_constraint`:**

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test -c \
  "SELECT id, model, name FROM ir_model WHERE model LIKE 'autoescuela.%' ORDER BY model;"
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test -c \
  "SELECT conname, conrelid::regclass AS tabla, pg_get_constraintdef(oid) AS definicion \
   FROM pg_constraint WHERE conname LIKE 'autoescuela_%' ORDER BY conname;"
```

**4. Inspeccionar estructura de columnas, tipos y conteo de filas por tabla:**

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test -c "\d+ autoescuela_examen"
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test -c \
  "SELECT table_name, column_name, data_type, is_nullable FROM information_schema.columns \
   WHERE table_schema = 'public' AND table_name LIKE 'autoescuela_%' \
   ORDER BY table_name, ordinal_position;"
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test -c \
  "SELECT relname AS tabla, n_live_tup AS filas_estimadas FROM pg_stat_user_tables \
   WHERE relname LIKE 'autoescuela_%' ORDER BY relname;"
```

**5. Sesión interactiva de inspección directa en `psql`:**

```bash
PGPASSWORD=odoo psql -h 127.0.0.1 -p 5432 -U odoo -d test
```

Comandos rápidos útiles dentro de la consola interactiva: `\dt autoescuela_*` (tablas del módulo), `\d+ autoescuela_<tabla>` (columnas, índices y claves), `\x` (vista expandida) y `\q` (salir).

---

## 11. Automatización de pruebas y conclusiones finales

### 11.1. Scripts auxiliares de despliegue y validación

Para asegurar reproducibilidad y precisión en cada fase del despliegue desde el cliente Windows 10 (`C:\Users\alumno\practica3\`), se apoyó el flujo de trabajo con scripts Python reutilizables:

- **`generar_icono.py`**: genera el icono `140×140 px` en formato PNG (`static/description/icon.png`) con Pillow.
- **`desplegar_autoescuela.py`**: sincroniza el módulo mediante SFTP hacia `/home/odoo/odoo/addons/autoescuela`, valida la sintaxis Python y XML y restablece permisos `odoo:odoo`.
- **`capturar_vscode_ssh.py`** y **`capturar_perfil_empresa.py`**: documentan la sesión Remote-SSH en Visual Studio Code y la configuración corporativa en Odoo 17.
- **`pruebas_y_capturas_p3.py`**: ejecuta pruebas funcionales automatizadas con Playwright cubriendo modo desarrollador, superusuario, modelos, grupos y ACL, vistas, menús, `many2many_tags`, calendario, agrupación por `carnet`, informes HTML/PDF y bloqueos de restricciones SQL `UNIQUE`.

### 11.2. Matriz de verificación y conclusiones

| Requisito de la práctica | Evidencia verificada | Estado |
| :--- | :--- | :---: |
| Servidor Ubuntu 24.04 LTS, `addons_path` y `python3-openpyxl` (`3.1.2`) | Figuras 1 y 2 (`odoo.service` activo en `:8069`) | Superado |
| Esqueleto `scaffold`, carpetas auxiliares y permisos `odoo:odoo` | Figura 3 (`0` ficheros fuera de `odoo:odoo`) | Superado |
| Desarrollo remoto con VS Code + Remote-SSH (`ed25519`) | Figura 4 (`SSH: 172.16.5.201`) | Superado |
| Configuración corporativa `IES Alonso de Avellaneda` y divisa `EUR` | Figura 5 (`res.company` id `1`, `res.currency` id `126`) | Superado |
| Manifiesto `17.0.1.0.0`, icono `140×140` e instalación en modo superusuario | Figura 6 (`ir.module.module` id `636`) | Superado |
| Modelo E-R completo, antigüedad `relativedelta` y secuencia `SGE` | Figuras 7 y 8 (`SGE00001`–`SGE00004`, `8` y `5` años) | Superado |
| Perfiles jerárquicos `Gestor` y `Director` (`implied_ids` + ACL) | Figura 7 (`1,0,0,0` vs `1,1,1,1` en Autoescuela) | Superado |
| Menús, `form`, `tree`, `many2many_tags`, `calendar` y agrupación por `carnet` | Figuras 8 y 9 (`search_default_group_by_carnet`) | Superado |
| Informes QWeb HTML y PDF (`wkhtmltopdf`) con cabecera del centro | Figura 10 (4/4 informes `HTTP 200` y `%PDF-`) | Superado |
| Restricciones SQL `UNIQUE` verificadas en Odoo y PostgreSQL | Figura 11 (`dni_unique` y `matricula_unique`) | Superado |

El desarrollo e implantación del módulo **`autoescuela`** demuestra la potencia y cohesión de la arquitectura MVC/ORM de **Odoo 17**: a partir de una estructura modular bien ordenada, un único paquete Python/XML integra persistencia relacional en PostgreSQL, reglas de integridad SQL, automatización mediante secuencias y campos computados, control de acceso basado en roles jerárquicos, vistas interactivas adaptadas a cada caso de uso e informes corporativos listos para impresión en PDF.
