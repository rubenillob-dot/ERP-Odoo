# ERP-Odoo

Repositorio de prácticas de **UT03 — Instalación y Configuración de Sistemas ERP-CRM (Odoo 17)** sobre Ubuntu Server 24 LTS y cliente Windows 10.

## Estructura del repositorio

```text
ERP-Odoo/
├── README.md
├── practica1/                              # Práctica 1: Instalación y configuración de Odoo 17
│   ├── Practica1_Odoo17.md                 # Informe técnico unificado
│   ├── documentos/                         # Guía paso a paso e informes parciales
│   ├── evidencias/                         # Logs SSH y PDF de prueba (wkhtmltopdf)
│   ├── scripts/                            # Automatización con Python + Playwright
│   └── imagenes/
│       ├── ubuntu/                         # Capturas del servidor Ubuntu (10 PNG)
│       ├── windows/                        # Capturas del cliente Windows (5 PNG)
│       └── guia/                           # Capturas de la guía paso a paso (21 PNG)
├── practica2/                              # Práctica 2: Implantación de Odoo 17 (La Taberna de Moe)
│   ├── Practica2_TabernaDeMoe.md           # Informe técnico unificado
│   ├── UT03_Practica2_Ruben_Barrado.pdf    # Memoria final entregable en PDF
│   ├── documentos/                         # Informes parciales (Ubuntu y Windows)
│   ├── backups/                            # Volcado SQL y configuración/filestore
│   └── imagenes/                           # Capturas de la implantación y backup (25 PNG)
└── practica3/                              # Práctica 3: Entorno de desarrollo y módulo Autoescuela
    ├── Practica3_Autoescuela.md            # Informe técnico unificado
    ├── UT03_Practica3_Ruben_Barrado.pdf    # Memoria final entregable en PDF
    ├── P3_Ubuntu.md                        # Informe parcial del servidor Ubuntu
    ├── P3_Windows.md                       # Informe parcial del cliente Windows
    └── imagenes_p3/                        # Capturas del entorno y módulo autoescuela (12 PNG)
```

---

## Práctica 1 — Instalación y configuración de Odoo 17

### Documentación principal
- [`practica1/Practica1_Odoo17.md`](practica1/Practica1_Odoo17.md): Informe técnico unificado de la Práctica 1 (instalación en Ubuntu Server 24 LTS, servicio `systemd` y acceso web, configuración remota de PostgreSQL 16 y pruebas desde Windows con SSH/PuTTY, Odoo PDF y pgAdmin 4).

### Documentos de apoyo e informes parciales
- [`practica1/documentos/Guia_Paso_a_Paso_Practica1.md`](practica1/documentos/Guia_Paso_a_Paso_Practica1.md): Guía paso a paso y plantilla de memoria de la Práctica 1.
- [`practica1/documentos/P1_Ubuntu.md`](practica1/documentos/P1_Ubuntu.md): Documentación detallada de la instalación y configuración en Ubuntu Server 24.04.5 LTS (`10.1.2.190`).
- [`practica1/documentos/P1_Windows.md`](practica1/documentos/P1_Windows.md): Documentación detallada de las pruebas y herramientas cliente en Windows 10 Enterprise LTSC 2019.

### Scripts, evidencias e imágenes
- [`practica1/scripts/odoo_automatizacion.py`](practica1/scripts/odoo_automatizacion.py): Script en Python + Playwright para la comprobación automatizada de Odoo 17 y generación de capturas.
- [`practica1/evidencias/evidencia_ssh_cmd.txt`](practica1/evidencias/evidencia_ssh_cmd.txt): Transcripción de la sesión SSH desde CMD de Windows al servidor Ubuntu.
- [`practica1/evidencias/presupuesto_demo.pdf`](practica1/evidencias/presupuesto_demo.pdf): Informe PDF del pedido de venta `S00007` generado por Odoo 17 mediante `wkhtmltopdf`.
- [`practica1/imagenes/ubuntu/`](practica1/imagenes/ubuntu/): Capturas verificadas del servidor Ubuntu Server (10 archivos PNG).
- [`practica1/imagenes/windows/`](practica1/imagenes/windows/): Capturas verificadas del cliente Windows 10 (5 archivos PNG).
- [`practica1/imagenes/guia/`](practica1/imagenes/guia/): Capturas de apoyo vinculadas a la guía paso a paso (`Captura01.png` a `Captura21.png`).

---

## Práctica 2 — Implantación de Odoo 17: «La Taberna de Moe»

### Documentación principal y entrega
- [`practica2/Practica2_TabernaDeMoe.md`](practica2/Practica2_TabernaDeMoe.md): Memoria técnica unificada del caso práctico *La Taberna de Moe* (Facturación, Empleados, Compra, Ventas, Punto de Venta, Mantenimiento, Eventos y copia de seguridad por consola).
- [`practica2/UT03_Practica2_Ruben_Barrado.pdf`](practica2/UT03_Practica2_Ruben_Barrado.pdf): Documento final entregable en formato PDF.

### Informes parciales
- [`practica2/documentos/P2_Windows.md`](practica2/documentos/P2_Windows.md): Registro de implantación funcional de módulos desde el cliente Windows 10.
- [`practica2/documentos/P2_Ubuntu.md`](practica2/documentos/P2_Ubuntu.md): Procedimiento de copia de seguridad y restauración por consola en Ubuntu Server 24 LTS.

### Copias de seguridad e imágenes
- [`practica2/backups/taberna_moe_backup.sql`](practica2/backups/taberna_moe_backup.sql): Volcado lógico SQL de la base de datos `taberna_moe` generado con `pg_dump`.
- [`practica2/backups/odoo_config_y_datos.tar.gz`](practica2/backups/odoo_config_y_datos.tar.gz): Archivo comprimido con la configuración (`/home/odoo/conf/odoo-server.conf`), *filestore*, sesiones y directorio de *addons*.
- [`practica2/imagenes/`](practica2/imagenes/): Capturas verificadas de toda la práctica (`01_crear_bd_taberna_moe.png` a `25_backup_consola.png`).

---

## Práctica 3 — Entorno de desarrollo y primer módulo Odoo: «Autoescuela»

### Documentación principal y entrega
- [`practica3/Practica3_Autoescuela.md`](practica3/Practica3_Autoescuela.md): Memoria técnica unificada del entorno de desarrollo y del módulo personalizado `autoescuela` (preparación de Ubuntu Server y `python3-openpyxl`, conexión Remote-SSH con Visual Studio Code, modelos `Autoescuela`, `Profesor`, `Alumno` y `Examen`, secuencia automática `SGE`, seguridad jerárquica `Gestor`/`Director`, vistas `form`/`tree`/`calendar` con `many2many_tags`, informes QWeb HTML/PDF y restricciones SQL `UNIQUE`).
- [`practica3/UT03_Practica3_Ruben_Barrado.pdf`](practica3/UT03_Practica3_Ruben_Barrado.pdf): Documento final entregable en formato PDF.

### Informes parciales
- [`practica3/P3_Ubuntu.md`](practica3/P3_Ubuntu.md): Auditoría de servicios, verificación de `python3-openpyxl`, creación del esqueleto `scaffold` y comprobación de tablas y modelos en PostgreSQL sobre Ubuntu Server 24 LTS (`172.16.5.201`).
- [`practica3/P3_Windows.md`](practica3/P3_Windows.md): Configuración de Visual Studio Code con Remote-SSH, despliegue del módulo `autoescuela`, perfil de empresa, vistas, informes QWeb y pruebas funcionales desde el cliente Windows 10.

### Imágenes
- [`practica3/imagenes_p3/`](practica3/imagenes_p3/): Capturas verificadas del entorno de desarrollo y del módulo `autoescuela` (12 archivos PNG, de `01_estado_servidor_addons.png` a `11_restricciones_sql.png`).
