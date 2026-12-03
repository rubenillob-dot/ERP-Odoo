# Práctica 3 (Windows 10) — Desarrollo, Despliegue y Pruebas del Módulo `autoescuela` en Odoo 17

## 1. Entorno de trabajo y arquitectura

El desarrollo, despliegue y verificación automatizada se han ejecutado desde un equipo cliente **Windows 10** hacia un servidor **Ubuntu Server 24 LTS** con **Odoo 17** en ejecución, sin utilizar Git ni GitHub en ningún paso.

| Componente | Detalle |
|---|---|
| Equipo cliente | Windows 10 (`C:\Users\alumno\practica3`), Python `3.12.10`, Playwright `1.65.2`, Pillow `13.0.0`, Paramiko |
| Servidor destino | Ubuntu Server (`172.16.5.201`), servicio `odoo.service` (`active`), Odoo `17.0` en `http://172.16.5.201:8069` |
| Accesos SSH | `alumno@172.16.5.201` (administración del servicio y permisos) y `odoo@172.16.5.201` (propietario de `/home/odoo/odoo/addons/autoescuela`) |
| Base de datos Odoo | `test` (idioma `es_ES`, empresa principal `IES Alonso de Avellaneda`, divisa `EUR` activada) |
| Motor de informes PDF | `wkhtmltopdf` (`/usr/local/bin/wkhtmltopdf`) |

---

## 2. Visual Studio Code, extensiones y configuración Remote-SSH

Se instaló **Visual Studio Code 1.149.0 (x64)** en modo usuario en Windows y se añadieron las extensiones disponibles para el desarrollo Python/Odoo y la edición remota sobre Ubuntu Server:

- `ms-python.python` (`2026.10.0`, incluyendo `ms-python.vscode-pylance`, `ms-python.debugpy` y `ms-python.vscode-python-envs`)
- `ms-vscode-remote.remote-ssh` (`0.128.0`, incluyendo `ms-vscode-remote.remote-ssh-edit` y `ms-vscode.remote-explorer`)
- `mechatroner.rainbow-csv` (`3.24.1`)
- `ms-vscode.vscode-typescript-next` (`6.0.20260416`; `donjayamanne.gitlens` no existe en el marketplace y se omitió sin error)

Para evitar prompts interactivos y permitir la conexión directa desde Remote-SSH, se generó una clave SSH `ed25519` en `C:\Users\alumno\.ssh\id_ed25519`, se autorizó en `~/.ssh/authorized_keys` de los usuarios `odoo` y `alumno` en `172.16.5.201` y se configuró `C:\Users\alumno\.ssh\config` con los alias `172.16.5.201`, `odoo-server` y `ubuntu-alumno`.

![Visual Studio Code conectado por Remote-SSH a 172.16.5.201 sobre el módulo autoescuela](imagenes_p3/04_vscode_ssh.png)

---

## 3. Perfil de empresa en Odoo 17

Se configuró la empresa principal (`res.company`, id `1`) en la base de datos `test` con los datos del centro educativo, de forma que la cabecera externa (`web.external_layout`) de todos los informes QWeb muestre los datos oficiales:

- **Nombre de la empresa:** `IES Alonso de Avellaneda`
- **Dirección:** `C. de Vitoria, 3`
- **Código postal y ciudad:** `28804 Alcalá de Henares`
- **Provincia y país:** `Madrid (ES)`, `España`
- **Teléfono / Correo / Web:** `+34 918 89 47 11` / `ies.alonsodeavellan.alcala@educa.madrid.org` / `https://site.educa.madrid.org/ies.alonsodeavellan.alcala/`
- **Divisa EUR:** activada (`res.currency` id `126`) para su asignación por defecto en los exámenes.

Tras actualizar el módulo y la empresa, se reinició `odoo.service` por SSH comprobando su arranque limpio en `/home/odoo/odoo.log`.

![Perfil de empresa IES Alonso de Avellaneda en Odoo 17](imagenes_p3/05_perfil_empresa.png)

---

## 4. Estructura del módulo `autoescuela`, icono y secuencia

Todos los ficheros del módulo se desplegaron limpiamente en `/home/odoo/odoo/addons/autoescuela` con propietario `odoo:odoo` (eliminando los restos de scaffold no utilizados como `views/views.xml`, `views/templates.xml`, `controllers/` y `demo/`):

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
│       └── icon.png          (140x140 PNG generado con Python + Pillow)
└── views/
    ├── autoescuela_alumno_view.xml
    ├── autoescuela_autoescuela_view.xml
    ├── autoescuela_examen_view.xml
    ├── autoescuela_menus.xml
    └── autoescuela_profesor_view.xml
```

### 4.1 Manifiesto (`__manifest__.py`) e icono (`140x140`)

- **Icono:** generado con `generar_icono.py` usando Python + Pillow a `140x140` píxeles en formato PNG (`static/description/icon.png`), con fondo azul redondeado, volante estilizado, placa verde `L` y banda `AUTOESCUELA`.
- **Manifiesto:** `'name': 'Autoescuela'`, `'application': True`, `'installable': True`, `'version': '17.0.1.0.0'`, `'depends': ['base', 'web']`, cargando en `'data'` en orden estricto:
  1. `security/autoescuela_security.xml`
  2. `security/ir.model.access.csv`
  3. `data/autoescuela_sequence.xml`
  4. `views/autoescuela_autoescuela_view.xml`
  5. `views/autoescuela_profesor_view.xml`
  6. `views/autoescuela_alumno_view.xml`
  7. `views/autoescuela_examen_view.xml`
  8. `views/autoescuela_menus.xml`
  9. `reports/autoescuela_autoescuela_report.xml`
  10. `reports/autoescuela_profesor_report.xml`
  11. `reports/autoescuela_alumno_report.xml`
  12. `reports/autoescuela_examen_report.xml`

### 4.2 Secuencia automática (`data/autoescuela_sequence.xml`)

Definida bajo `<data noupdate="1">` con identificador `ir_sequence_autoescuela_examen`:
- `code`: `autoescuela.examen`
- `prefix`: `SGE`
- `padding`: `5`
- `number_next`: `1`
- `number_increment`: `1`
- `company_id`: `False`

Genera correlativamente los códigos `SGE00001`, `SGE00002`, `SGE00003`, `SGE00004`, etc. al crear registros de `autoescuela.examen`.

### 4.3 Instalación en modo desarrollador y superusuario

Se activaron el modo desarrollador (`?debug=1`) y el modo superusuario (`/web/become`), se actualizó la lista de aplicaciones y se instaló `Autoescuela` (`ir.module.module` id `636`) comprobando su estado `Instalado`, versión `17.0.1.0.0` e icono personalizado.

![Ficha de la aplicación Autoescuela instalada en modo desarrollador y superusuario](imagenes_p3/06_aplicacion_autoescuela.png)

---

## 5. Modelos de datos y seguridad

### 5.1 Modelos (`models/models.py`)

1. **`autoescuela.autoescuela`**
   - Campos: `name` (`Char`, `required=True`), `domicilio` (`Char`), `localidad` (`Char`), `provincia` (`Char`), `contacto` (`Char`).
   - Relaciones: `examen_ids` (`Many2many` compartida con `autoescuela.examen` mediante tabla `autoescuela_autoescuela_examen_rel`), `profesor_ids` (`One2many` hacia `autoescuela.profesor`), `alumno_ids` (`One2many` hacia `autoescuela.alumno`).
2. **`autoescuela.profesor`**
   - Campos: `name` (`Char`, `required=True`), `dni` (`Char`, `required=True`), `coche` (`Char`), `matricula` (`Char`), `autoescuela_id` (`Many2one` a `autoescuela.autoescuela`), `incorporacion` (`Date`), `antiguedad` (`Integer`, `compute='_compute_antiguedad'`, `store=True` calculada con `relativedelta(date.today(), record.incorporacion).years`), `alumno_ids` (`One2many` hacia `autoescuela.alumno`).
   - Restricción SQL: `('dni_unique', 'UNIQUE(dni)', 'El DNI del profesor debe ser único.')`.
3. **`autoescuela.alumno`**
   - Campos: `name` (`Char`, `required=True`), `dni` (`Char`, `required=True`), `autoescuela_id` (`Many2one` a `autoescuela.autoescuela`), `profesor_id` (`Many2one` a `autoescuela.profesor`), `examen_ids` (`One2many` hacia `autoescuela.examen`), `domicilio` (`Char`), `matricula` (`Char`).
   - Restricción SQL: `('matricula_unique', 'UNIQUE(matricula)', 'La matrícula del alumno debe ser única.')`.
4. **`autoescuela.examen`**
   - Campos: `name` (`Char`, `readonly=True`, `copy=False`, `default='Autogenerado'`, asignado automáticamente en `@api.model_create_multi` mediante `self.env['ir.sequence'].next_by_code('autoescuela.examen')`), `fecha` (`Date`), `autoescuela_ids` (`Many2many` a `autoescuela.autoescuela`), `alumno_id` (`Many2one` a `autoescuela.alumno`, `required=True`), `moneda_id` (`Many2one` a `res.currency`, por defecto `EUR`), `precio` (`Monetary`, `currency_field='moneda_id'`), `clases` (`Integer`), `carnet` (`Char`, `required=True`, con texto `help` detallando permisos `AM`, `A1`, `A2`, `A` y `B`) y `aprobado` (`Boolean`).
   - Nombre mostrado (`_compute_display_name`): formatea cada registro como `'Código Examen: {código} - Carnet: {carnet}'`.

### 5.2 Seguridad (`security/autoescuela_security.xml` e `ir.model.access.csv`)

Se creó la categoría `Autoescuela` (`module_category_autoescuela`) con dos grupos jerárquicos:

- **`Autoescuela / Gestor`** (`group_autoescuela_gestor`): hereda de `base.group_user`.
- **`Autoescuela / Director`** (`group_autoescuela_director`): hereda de `group_autoescuela_gestor` mediante `implied_ids`, recibiendo automáticamente todos los permisos del gestor y ampliando el control total sobre `autoescuela.autoescuela`.

| Modelo | Grupo `Gestor` (L, E, C, B) | Grupo `Director` (L, E, C, B) | Permiso efectivo `Director` |
|---|:---:|:---:|:---:|
| `autoescuela.autoescuela` | `1, 0, 0, 0` (solo lectura) | `1, 1, 1, 1` (control total) | Control total |
| `autoescuela.profesor` | `1, 1, 1, 1` | *(heredado de Gestor)* | Control total |
| `autoescuela.alumno` | `1, 1, 1, 1` | *(heredado de Gestor)* | Control total |
| `autoescuela.examen` | `1, 1, 1, 1` | *(heredado de Gestor)* | Control total |

![Modelos autoescuela.* y configuración de grupos Gestor y Director con herencia y permisos](imagenes_p3/07_modelos_y_seguridad.png)

---

## 6. Datos de prueba, vistas, menús, `many2many_tags` y calendario

### 6.1 Datos de prueba creados

Para validar todos los cálculos, secuencias y vistas se insertaron datos coherentes en la base de datos `test`:

- **Autoescuelas (2):** `Autoescuela Cervantes` (`C. Mayor, 42`, Alcalá de Henares) y `Autoescuela Complutum` (`Av. de Guadalajara, 18`, Alcalá de Henares).
- **Profesores (2):**
  - `Carlos Martínez López` (DNI `12345678A`, Seat Ibiza `4521KLM`, incorporación `15/05/2018`) → **Antigüedad calculada: `8` años**.
  - `Laura Gómez Ruiz` (DNI `87654321B`, Volkswagen Golf `7834MNP`, incorporación `01/09/2021`) → **Antigüedad calculada: `5` años**.
- **Alumnos (3):** `Javier Fernández Pérez` (`MAT-2026-001`), `Marta Sánchez Torres` (`MAT-2026-002`) y `Diego Navarro Gil` (`MAT-2026-003`).
- **Exámenes (4):**
  - `SGE00001` (`03/12/2026`, Carnet `B`, Javier Fernández Pérez, `15` clases, `180,00 €`, Aprobado: Sí) → `Código Examen: SGE00001 - Carnet: B`
  - `SGE00002` (`04/12/2026`, Carnet `A2`, Marta Sánchez Torres, `22` clases, `240,00 €`, Aprobado: No) → `Código Examen: SGE00002 - Carnet: A2`
  - `SGE00003` (`05/12/2026`, Carnet `A1`, Diego Navarro Gil, `10` clases, `150,00 €`, Aprobado: Sí) → `Código Examen: SGE00003 - Carnet: A1`
  - `SGE00004` (`09/12/2026`, Carnet `B`, Marta Sánchez Torres, `18` clases, `210,00 €`, Aprobado: Sí) → `Código Examen: SGE00004 - Carnet: B`

### 6.2 Menús y vistas `form`/`tree` con `widget="many2many_tags"`

El menú raíz **Autoescuela** (`web_icon="autoescuela,static/description/icon.png"`) despliega los cuatro submenús: **Autoescuelas**, **Profesores**, **Alumnos** y **Exámenes por Alumno**. En las relaciones Many2many (`autoescuela_ids` en Exámenes y `examen_ids` en Autoescuelas) se utiliza `widget="many2many_tags"`, mostrando etiquetas interactivas con los nombres formateados y la antigüedad computada en la tabla de profesores.

![Menús de Autoescuela, vista formulario con many2many_tags y tablas de Autoescuelas y Profesores](imagenes_p3/08_vistas_menus_y_tags.png)

### 6.3 Vista calendario y filtro/agrupación por `carnet` activo por defecto

En `views/autoescuela_examen_view.xml`, la acción `action_autoescuela_examen` define `view_mode="tree,form,calendar"` y `context="{'search_default_group_by_carnet': 1}"`, activando por defecto la agrupación/filtro por `carnet` en la barra de búsqueda (`A1`, `A2`, `B`). La vista `<calendar date_start="fecha" color="carnet">` muestra los exámenes coloreados por permiso con su `_compute_display_name` completo (`Código Examen: SGE00001 - Carnet: B`, `Código Examen: SGE00002 - Carnet: A2`, `Código Examen: SGE00003 - Carnet: A1`).

![Vista calendario de exámenes con nombre formateado y lista agrupada por Carnet por defecto](imagenes_p3/09_calendario_y_filtro_carnet.png)

---

## 7. Informes QWeb en HTML y PDF

Se crearon e instalaron los cuatro informes QWeb vinculados mediante `binding_model_id` al menú **Imprimir** de cada modelo, empleando `web.html_container` y `web.external_layout` (que incluye la cabecera configurada de `IES Alonso de Avellaneda`):

| Informe | Plantilla QWeb | Verificación HTML | Verificación PDF (`wkhtmltopdf`) |
|---|---|:---:|:---:|
| Ficha de Autoescuela | `autoescuela.report_autoescuela_template` | HTTP `200` (`29 580 B`) | HTTP `200` (`30 964 B`, `%PDF-` válido) |
| Ficha de Profesor | `autoescuela.report_profesor_template` | HTTP `200` (`25 952 B`) | HTTP `200` (`27 786 B`, `%PDF-` válido) |
| Ficha de Alumno | `autoescuela.report_alumno_template` | HTTP `200` (`25 826 B`) | HTTP `200` (`28 018 B`, `%PDF-` válido) |
| Ficha de Examen | `autoescuela.report_examen_template` | HTTP `200` (`26 388 B`) | HTTP `200` (`28 595 B`, `%PDF-` válido) |

![Comparativa de informe QWeb en HTML y PDF renderizado por wkhtmltopdf](imagenes_p3/10_informes_html_pdf.png)

---

## 8. Verificación de restricciones SQL (`UNIQUE`)

En PostgreSQL (`pg_constraint` sobre la base de datos `test`) se verificó la creación efectiva de las dos restricciones únicas:

- `autoescuela_alumno_matricula_unique` → `UNIQUE (matricula)` en la tabla `autoescuela_alumno`.
- `autoescuela_profesor_dni_unique` → `UNIQUE (dni)` en la tabla `autoescuela_profesor`.

Mediante Playwright se intentó crear y guardar desde la interfaz web:
1. Un nuevo alumno con la matrícula ya existente `MAT-2026-001` → Odoo bloqueó el guardado mostrando el diálogo: **«No se puede completar la operación: La matrícula del alumno debe ser única.»**
2. Un nuevo profesor con el DNI ya existente `12345678A` → Odoo bloqueó el guardado mostrando el diálogo: **«No se puede completar la operación: El DNI del profesor debe ser único.»**

![Bloqueo en interfaz de Odoo por restricciones SQL UNIQUE en matrícula de alumno y DNI de profesor](imagenes_p3/11_restricciones_sql.png)

---

## 9. Scripts de automatización utilizados (Windows 10)

Todos los scripts auxiliares y capturas (`1920x1080`) se conservan de forma limpia en `C:\Users\alumno\practica3\`:

- `generar_icono.py`: generación del icono `140x140` (`autoescuela/static/description/icon.png`) con Pillow.
- `desplegar_autoescuela.py`: subida SFTP limpia del módulo a `/home/odoo/odoo/addons/autoescuela`, validación Python/XML y ajuste de permisos `odoo:odoo`.
- `capturar_vscode_ssh.py`: apertura de VS Code por Remote-SSH hacia `172.16.5.201` y captura `imagenes_p3/04_vscode_ssh.png`.
- `capturar_perfil_empresa.py`: captura Playwright de `IES Alonso de Avellaneda` en `imagenes_p3/05_perfil_empresa.png`.
- `pruebas_y_capturas_p3.py`: verificación integral con Playwright (modo desarrollador, superusuario, modelos, grupos/permisos, vistas, menús, `many2many_tags`, calendario, filtro por `carnet`, informes HTML/PDF y restricciones SQL) y generación de las capturas `06` a `11`.
