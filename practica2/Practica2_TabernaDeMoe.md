# UT03. Práctica 2. Implantación de Odoo 17 en la empresa — Caso Práctico: La Taberna de Moe

| Campo | Detalle |
| :--- | :--- |
| **Módulo profesional** | Sistemas de Gestión Empresarial (2º DAM) |
| **Centro educativo** | IES Alonso de Avellaneda |
| **Profesor** | Enrique Nogales |
| **Alumno** | Rubén Barrado *(entrega individual)* |
| **Fecha de entrega** | 1 de diciembre de 2026 |
| **Empresa implantada** | **La Taberna de Moe** (`Calle Falsa 123`, España) |
| **Servidor ERP** | Odoo 17 Community sobre `ubuntuserver24lts` (Ubuntu Server 24.04.5 LTS — `10.1.2.190:8069`) |
| **Base de datos** | `taberna_moe` (sin datos de demostración, idioma `es_ES`, país `España`) |
| **Credenciales de administrador** | `taverna@demoe.es` / `admin` |

---

## Índice de contenidos

1. [Introducción y planteamiento del caso práctico](#1-introducción-y-planteamiento-del-caso-práctico)
   - 1.1. [Situación inicial y objetivos de la implantación en «La Taberna de Moe»](#11-situación-inicial-y-objetivos-de-la-implantación-en-la-taberna-de-moe)
   - 1.2. [Ficha técnica del entorno y preparación previa](#12-ficha-técnica-del-entorno-y-preparación-previa)
2. [Fase 1: Creación de la base de datos y módulo Facturación (`account`)](#2-fase-1-creación-de-la-base-de-datos-y-módulo-facturación-account)
   - 2.1. [Justificación empresarial](#21-justificación-empresarial)
   - 2.2. [Creación de la base de datos `taberna_moe` e inicio de sesión](#22-creación-de-la-base-de-datos-taberna_moe-e-inicio-de-sesión)
   - 2.3. [Instalación del módulo Facturación y resolución de dependencias](#23-instalación-del-módulo-facturación-y-resolución-de-dependencias)
   - 2.4. [Configuración de la identidad corporativa](#24-configuración-de-la-identidad-corporativa)
   - 2.5. [Localización fiscal española (`España - PyMEs (2008)`) e impuestos](#25-localización-fiscal-española-españa---pymes-2008-e-impuestos)
   - 2.6. [Alta de contactos, producto estrella y primeras facturas](#26-alta-de-contactos-producto-estrella-y-primeras-facturas)
3. [Fase 2: Gestión de recursos humanos con el módulo Empleados (`hr`)](#3-fase-2-gestión-de-recursos-humanos-con-el-módulo-empleados-hr)
   - 3.1. [Justificación empresarial](#31-justificación-empresarial)
   - 3.2. [Instalación del módulo Empleados](#32-instalación-del-módulo-empleados)
   - 3.3. [Estructura departamental: Administración y Ventas](#33-estructura-departamental-administración-y-ventas)
   - 3.4. [Alta de empleados, avatares y usuario interno para Waylon Smithers](#34-alta-de-empleados-avatares-y-usuario-interno-para-waylon-smithers)
4. [Fase 3: Aprovisionamiento formal con el módulo Compra (`purchase`)](#4-fase-3-aprovisionamiento-formal-con-el-módulo-compra-purchase)
   - 4.1. [Justificación empresarial](#41-justificación-empresarial)
   - 4.2. [Instalación del módulo Compra](#42-instalación-del-módulo-compra)
   - 4.3. [Alta de «Cerveza Duff 0.0» y Solicitud de presupuesto `P00001`](#43-alta-de-cerveza-duff-00-y-solicitud-de-presupuesto-p00001)
   - 4.4. [Confirmación del Pedido de compra `P00001`](#44-confirmación-del-pedido-de-compra-p00001)
5. [Fase 4: Ciclo comercial con el módulo Ventas (`sale_management`)](#5-fase-4-ciclo-comercial-con-el-módulo-ventas-sale_management)
   - 5.1. [Justificación empresarial](#51-justificación-empresarial)
   - 5.2. [Instalación del módulo Ventas](#52-instalación-del-módulo-ventas)
   - 5.3. [Presupuesto `S00001` con condición de pago a 30 días](#53-presupuesto-s00001-con-condición-de-pago-a-30-días)
   - 5.4. [Confirmación del pedido y facturación integrada (`INV/2026/00002`)](#54-confirmación-del-pedido-y-facturación-integrada-inv202600002)
6. [Fase 5: Servicio en barra con el módulo Punto de Venta (`point_of_sale`)](#6-fase-5-servicio-en-barra-con-el-módulo-punto-de-venta-point_of_sale)
   - 6.1. [Justificación empresarial](#61-justificación-empresarial)
   - 6.2. [Instalación del módulo Punto de Venta](#62-instalación-del-módulo-punto-de-venta)
   - 6.3. [Habilitación de productos, imágenes y PVP con IVA incluido](#63-habilitación-de-productos-imágenes-y-pvp-con-iva-incluido)
   - 6.4. [Apertura de sesión `POS/00001` y registro de ronda en barra](#64-apertura-de-sesión-pos00001-y-registro-de-ronda-en-barra)
   - 6.5. [Validación de cobro en efectivo, ticket corporativo y cierre de caja](#65-validación-de-cobro-en-efectivo-ticket-corporativo-y-cierre-de-caja)
7. [Fase 6: Ampliación del ERP con nuevos módulos de negocio](#7-fase-6-ampliación-del-erp-con-nuevos-módulos-de-negocio)
   - 7.1. [Módulo Mantenimiento (`maintenance`): gestión preventiva y correctiva de activos](#71-módulo-mantenimiento-maintenance-gestión-preventiva-y-correctiva-de-activos)
   - 7.2. [Módulo Eventos (`event`): conciertos en directo y control de aforo](#72-módulo-eventos-event-conciertos-en-directo-y-control-de-aforo)
8. [Copia de seguridad y restauración de Odoo 17 por consola en Ubuntu Server](#8-copia-de-seguridad-y-restauración-de-odoo-17-por-consola-en-ubuntu-server)
   - 8.1. [Componentes esenciales de una copia de seguridad o migración](#81-componentes-esenciales-de-una-copia-de-seguridad-o-migración)
   - 8.2. [Comprobación previa de servicios y bases de datos en PostgreSQL](#82-comprobación-previa-de-servicios-y-bases-de-datos-en-postgresql)
   - 8.3. [Justificación técnica: por qué no debe detenerse PostgreSQL durante `pg_dump`](#83-justificación-técnica-por-qué-no-debe-detenerse-postgresql-durante-pg_dump)
   - 8.4. [Ejecución de la copia de seguridad completa (`pg_dump` y `tar`)](#84-ejecución-de-la-copia-de-seguridad-completa-pg_dump-y-tar)
   - 8.5. [Verificación de integridad de los ficheros generados](#85-verificación-de-integridad-de-los-ficheros-generados)
   - 8.6. [Procedimiento completo de restauración mediante `psql`](#86-procedimiento-completo-de-restauración-mediante-psql)
9. [Conclusiones y matriz de verificación final](#9-conclusiones-y-matriz-de-verificación-final)

---

## 1. Introducción y planteamiento del caso práctico

### 1.1. Situación inicial y objetivos de la implantación en «La Taberna de Moe»

**La Taberna de Moe** es una pequeña empresa hostelera tradicional que durante años ha operado de forma íntegramente manual: las cuentas fiadas de sus parroquianos se anotaban en servilletas —con especial mención a la abultada deuda acumulada por su cliente más asiduo, **Barney Gumble**—, los albaranes de suministro de **Cervezas Duff S.A.** se apilaban en carpetas sin trazabilidad y el cobro en barra dependía de una caja registradora aislada sin vinculación contable.

Con el propósito de profesionalizar su gestión, sanear las cuentas, estructurar la plantilla y preparar el negocio para nuevas líneas de actividad, se plantea una **implantación progresiva y modular de Odoo 17 Community** desde cero sobre una base de datos limpia (`taberna_moe`). En lugar de saturar el sistema desde el primer día con funcionalidades innecesarias, cada módulo se activa únicamente en el momento en que surge una necesidad operativa concreta:

1. **Control económico y fiscal** mediante **Facturación** (`account`) adaptado al Plan General Contable español para PyMEs.
2. **Organización del personal** mediante **Empleados** (`hr`), diferenciando áreas funcionales y otorgando acceso administrativo al contable.
3. **Aprovisionamiento formal** mediante **Compra** (`purchase`), introduciendo solicitudes de presupuesto y pedidos confirmados para nuevas referencias.
4. **Gestión comercial a crédito** mediante **Ventas** (`sale_management`), aplicando condiciones de pago aplazado y facturación directa desde pedido.
5. **Agilidad en barra** mediante **Punto de Venta** (`point_of_sale`), con interfaz táctil, cálculo automático de PVP con IVA incluido, recibos corporativos y cierre de caja integrado.
6. **Evolución y diversificación del negocio** mediante dos módulos de ampliación de la UT03: **Mantenimiento** (`maintenance`) para asegurar la continuidad del equipamiento crítico y **Eventos** (`event`) para organizar conciertos en directo con control estricto de aforo.
7. **Continuidad del servicio** mediante un procedimiento completo de **copia de seguridad y restauración por consola** en Ubuntu Server 24.04 LTS.

### 1.2. Ficha técnica del entorno y preparación previa

La práctica se ha ejecutado en una arquitectura cliente-servidor real, combinando administración del servidor Ubuntu 24.04 LTS por consola y operación funcional del ERP desde cliente Windows 10:

| Componente | Especificación verificada |
| :--- | :--- |
| **Servidor Odoo 17** | `ubuntuserver24lts` — Ubuntu Server 24.04.5 LTS (`http://10.1.2.190:8069`) |
| **Motor de base de datos** | PostgreSQL 16.15 (socket local Unix y puerto `5432`, propietario `odoo`) |
| **Acceso SSH de administración** | `alumno@10.1.2.190` (`SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk`) |
| **Equipo cliente** | Microsoft Windows 10 Enterprise LTSC (10.0.17763, 64 bits) |
| **Evidencias gráficas** | 25 capturas reales en `imagenes_p2/` (`01_crear_bd_taberna_moe.png` a `25_backup_consola.png`) |

#### Comprobación previa de la Master Password en el servidor

Antes de crear la nueva instancia desde el gestor de bases de datos (`/web/database/manager`), se inspeccionó el fichero de configuración `/home/odoo/conf/odoo-server.conf` mediante SSH desde el equipo cliente y se verificó el listado de bases de datos existentes (`/web/database/list`, donde inicialmente solo existía `test`):

```powershell
& "$env:LOCALAPPDATA\Programs\PuTTY\plink.exe" -batch `
  -hostkey "SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk" `
  -pw alumno alumno@10.1.2.190 "echo alumno | sudo -S cat /home/odoo/conf/odoo-server.conf"
```

Contenido verificado de `/home/odoo/conf/odoo-server.conf`:

```ini
[options]
addons_path = /home/odoo/odoo/odoo/addons,/home/odoo/odoo/addons
db_host = 127.0.0.1
db_port = 5432
db_user = odoo
db_password = odoo
admin_passwd = $pbkdf2-sha512$600000$J4QQYoxxznlvLQXAmFMKYQ$Sq4h9FwbxMefId4SBqu1uL.qPuKeigUkEC6snNh5wWQH9vHHOEQ62Q8xkEwRBl9i9F6z7XmZHmlj2wc40GtKLA
```

Contrastando el hash PBKDF2-SHA512 (`600.000` iteraciones) se confirmó que la *Master Password* activa del servidor es `admin`.

#### Preparación de activos gráficos corporativos

Con el fin de reproducir un despliegue profesional y coherente en todos los documentos del ERP (facturas PDF, fichas de catálogo, directorio de personal y tickets del TPV), se prepararon cinco activos gráficos corporativos en formato PNG mediante **Python + Pillow**:

| Archivo de recurso | Aplicación en Odoo 17 |
| :--- | :--- |
| `assets/logo_taberna_moe.png` | Logotipo oficial de **La taberna de Moe** (ficha de empresa, facturas y cabecera del recibo TPV). |
| `assets/producto_cerveza_duff.png` | Fotografía del producto **Cerveza Duff** (lata clásica 33 cl). |
| `assets/producto_cerveza_duff_00.png` | Fotografía del producto **Cerveza Duff 0.0** (lata sin alcohol 33 cl). |
| `assets/avatar_lurleen.png` | Fotografía del empleado **Lurleen Lumpkin** (`Camarera`). |
| `assets/avatar_smithers.png` | Fotografía y avatar de usuario de **Waylon Smithers** (`Contable`). |

---

## 2. Fase 1: Creación de la base de datos y módulo Facturación (`account`)

### 2.1. Justificación empresarial

El primer problema crítico al que se enfrenta Moe es el **descontrol financiero**: desconoce con exactitud cuánto dinero le debe Barney Gumble y carece de un registro contable ordenado de las facturas abonadas a su proveedor principal, *Cervezas Duff S.A.*. Por ello, el primer paso lógico en la implantación consiste en desplegar una base de datos corporativa limpia e instalar el módulo **Facturación** (`account`), núcleo financiero de Odoo Community que permite configurar el Plan General Contable español, emitir facturas de cliente con seguimiento de deuda y registrar facturas de proveedor conciliadas al instante.

### 2.2. Creación de la base de datos `taberna_moe` e inicio de sesión

Accediendo al gestor `http://10.1.2.190:8069/web/database/manager`, se utilizó el asistente **Create Database** para crear la base de datos `taberna_moe` **sin datos de demostración** (`Demo Data` desmarcado), garantizando así un entorno limpio apto para producción:

| Parámetro del asistente | Valor configurado | Finalidad técnica |
| :--- | :--- | :--- |
| **Master Password** | `admin` | Autorización administrativa sobre la instancia Odoo. |
| **Database Name** | `taberna_moe` | Identificador de la nueva base de datos en PostgreSQL 16. |
| **Email** | `taverna@demoe.es` | Cuenta de superadministrador (`uid = 2`). |
| **Password** | `admin` | Credencial inicial de acceso. |
| **Language** | `Spanish / Español` (`es_ES`) | Carga completa de la interfaz y documentos en castellano. |
| **Country** | `Spain` (`es`) | Selección automática de divisa `EUR`, zona horaria `Europe/Madrid` y localización fiscal española. |
| **Demo Data** | Desmarcado | Evita cargar contactos, productos o asientos ficticios. |

![Figura 1. Creación de la base de datos taberna_moe sin datos de demostración en el gestor de Odoo 17.](imagenes_p2/01_crear_bd_taberna_moe.png)

*Figura 1. Creación de la base de datos `taberna_moe` sin datos de demostración en el gestor de Odoo 17.*

Concluida la inicialización, se accedió a `http://10.1.2.190:8069/web/login?db=taberna_moe` iniciando sesión con el usuario administrador `taverna@demoe.es`.

### 2.3. Instalación del módulo Facturación y resolución de dependencias

En el menú **Aplicaciones** se localizó e instaló el módulo oficial **Facturación** (`account`), habilitando la gestión completa de facturas de clientes, facturas de proveedores, impuestos, diarios y registro de pagos.

![Figura 2. Búsqueda y activación del módulo Facturación (account) en el catálogo de Aplicaciones.](imagenes_p2/02_instalar_facturacion.png)

*Figura 2. Búsqueda y activación del módulo Facturación (`account`) en el catálogo de Aplicaciones.*

Una vez finalizada la instalación, al filtrar el catálogo de aplicaciones por el estado **Instalado**, se evidencia la arquitectura modular de resolución automática de dependencias de Odoo: junto a **Facturación** (`account`) se ha activado automáticamente **Conversaciones** (`mail`, que dota a cada registro del ERP de historial de auditoría o *chatter* y mensajería interna), así como el paquete de localización fiscal española (`l10n_es`).

![Figura 3. Verificación de aplicaciones instaladas tras activar Facturación: Facturación y Conversaciones.](imagenes_p2/03_modulos_instalados_facturacion.png)

*Figura 3. Verificación de aplicaciones instaladas tras activar Facturación: Facturación (`account`) y Conversaciones (`mail`).*

### 2.4. Configuración de la identidad corporativa

En **Ajustes > Opciones generales > Empresas > Actualizar información** (`res.company`, id `1`) se sustituyó la entidad genérica predeterminada (`My Company`) por los datos oficiales del establecimiento y su logotipo corporativo:

- **Nombre de la empresa:** `La taberna de Moe`
- **Dirección postal:** `Calle Falsa 123`
- **País:** `España`
- **Correo electrónico:** `taverna@demoe.es`
- **Divisa principal:** `EUR`
- **Logotipo corporativo:** `assets/logo_taberna_moe.png`

Esta parametrización transversal asegura que todas las facturas, presupuestos y recibos del TPV generados posteriormente incorporen automáticamente la identidad visual y fiscal de la empresa.

![Figura 4. Ficha de identidad corporativa de La taberna de Moe con logotipo y datos fiscales.](imagenes_p2/04_datos_empresa.png)

*Figura 4. Ficha de identidad corporativa de «La taberna de Moe» con logotipo y datos fiscales.*

### 2.5. Localización fiscal española (`España - PyMEs (2008)`) e impuestos

En **Ajustes > Facturación / Contabilidad** se validó el paquete contable cargado automáticamente para España y los impuestos por defecto aplicables a las operaciones habituales de compra y venta de bebidas:

- **Paquete de localización fiscal:** `España - PyMEs (2008)` (`chart_template = es_pymes`, Plan General Contable de Pequeñas y Medianas Empresas).
- **País fiscal:** `España` | **Moneda principal:** `EUR` | **Método de redondeo:** `Redondear por línea`.
- **Impuesto de venta por defecto:** `21% G (Bienes)` — *IVA 21% (Bienes)* (`account.tax` id `1`, no incluido en precio).
- **Impuesto de compra por defecto:** `21% G (Bienes)` — *21% IVA (bienes corrientes)* (`account.tax` id `3`, no incluido en precio).

> **Nota técnica sobre la nomenclatura fiscal (`l10n_es` en Odoo 17):** En la localización oficial española `España - PyMEs (2008)` de Odoo 17, el impuesto de IVA soportado en compras de bienes corrientes (identificador interno `P_IVA21_BC`, equivalente al antiguo `21% G INC (Bienes)` de versiones anteriores) aparece etiquetado como `21% G (Bienes)` con descripción `21% IVA (bienes corrientes)`, aplicando igualmente un 21 % sobre la base imponible.

![Figura 5. Configuración de la localización fiscal España - PyMEs (2008) e impuestos por defecto al 21 %.](imagenes_p2/05_localizacion_fiscal.png)

*Figura 5. Configuración de la localización fiscal `España - PyMEs (2008)` e impuestos por defecto al 21 %.*

### 2.6. Alta de contactos, producto estrella y primeras facturas

Con la contabilidad lista, se registraron en **Facturación** los tres registros maestros iniciales de la taberna:

1. **Cliente:** `Barney Gumble` (contacto individual, España, `customer_rank = 1`).
2. **Proveedor:** `Cervezas Duff S.A.` (compañía, España, `supplier_rank = 1`, notas internas: `Industrias Duff`).
3. **Producto estrella:** `Cerveza Duff` (consumible, imagen `producto_cerveza_duff.png`, impuesto de venta `21% G (Bienes)`, impuesto de compra `21% G (Bienes)`).

#### Factura de cliente `INV/2026/00001` a Barney Gumble (publicada, pendiente de cobro)

Reflejando la situación real de la cuenta pendiente de Barney, se emitió y publicó (`action_post`) la factura **`INV/2026/00001`** sin registrar cobro alguno, dejando constancia formal del saldo deudor exigible:

| Concepto | Cantidad | Precio unitario | Impuesto | Base imponible | IVA (21 %) | Total | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Cerveza Duff` | `1.000,00` | `0,50 €` | `21% G (Bienes)` | `500,00 €` | `105,00 €` | **`605,00 €`** | `Publicado` (Adeudado: `605,00 €`) |

![Figura 6. Factura de cliente INV/2026/00001 emitida a Barney Gumble por 605,00 € en estado publicado y pendiente de pago.](imagenes_p2/06_factura_cliente_barney.png)

*Figura 6. Factura de cliente `INV/2026/00001` emitida a Barney Gumble por `605,00 €` en estado publicado y pendiente de pago.*

#### Factura de proveedor `FACTU/2026/12/0001` de Cervezas Duff S.A. (publicada y pagada)

Para garantizar el abastecimiento de cerveza sin interrupciones, Moe liquida al contado la factura de su proveedor principal. Se registró, publicó y pagó la factura de proveedor **`FACTU/2026/12/0001`**:

| Concepto | Cantidad | Precio unitario | Impuesto | Base imponible | IVA (21 %) | Total | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Cerveza Duff` | `1.000,00` | `0,30 €` | `21% G (Bienes)` | `300,00 €` | `63,00 €` | **`363,00 €`** | **`PAGADA`** (Adeudado: `0,00 €`) |

> **Nota técnica sobre el estado `PAGADA` en Odoo 17:** Por defecto, los diarios contables en Odoo 17 emplean una cuenta puente de pagos pendientes que deja las facturas en estado `EN PROCESO DE PAGO` hasta su conciliación bancaria. Al asignar la cuenta `570001 Efectivo` directamente al método de pago saliente del diario `Efectivo` y ejecutar el asistente **Registrar pago**, el asiento se concilia en el acto y la factura exhibe la cinta verde **`PAGADA`**.

![Figura 7. Factura de proveedor FACTU/2026/12/0001 de Cervezas Duff S.A. conciliada con cinta verde PAGADA.](imagenes_p2/07_factura_proveedor_pagada.png)

*Figura 7. Factura de proveedor `FACTU/2026/12/0001` de Cervezas Duff S.A. por `363,00 €`, conciliada con cinta verde `PAGADA`.*

---

## 3. Fase 2: Gestión de recursos humanos con el módulo Empleados (`hr`)

### 3.1. Justificación empresarial

A medida que el volumen de clientes crece, Moe ya no puede atender en solitario la barra y la contabilidad simultáneamente. Decide profesionalizar la estructura interna dividiendo la taberna en dos áreas funcionales (**Administración** y **Ventas**) e incorporando a dos trabajadores clave: **Lurleen Lumpkin** como camarera y **Waylon Smithers** como contable. Además, Waylon necesita acceso propio al ERP para operar sobre la gestión administrativa sin compartir la cuenta de superadministrador. El módulo **Empleados** (`hr`) resuelve esta necesidad proporcionando directorio de personal, organigrama departamental y vinculación directa con usuarios internos de Odoo.

### 3.2. Instalación del módulo Empleados

Desde el catálogo **Aplicaciones** se buscó y activó el módulo oficial **Empleados** (`hr`).

![Figura 8. Búsqueda e instalación del módulo Empleados (hr) desde Aplicaciones.](imagenes_p2/08_instalar_empleados.png)

*Figura 8. Búsqueda e instalación del módulo Empleados (`hr`) desde el catálogo de Aplicaciones.*

### 3.3. Estructura departamental: Administración y Ventas

En **Empleados > Departamentos** (`hr.department`) se crearon los dos departamentos sobre los que se articula el funcionamiento diario del negocio:

- **Administración:** responsable del control contable, fiscal y financiero (agrupa al Administrador y a Waylon Smithers).
- **Ventas:** responsable de la atención en barra y relación con los clientes (donde se integra Lurleen Lumpkin).

![Figura 9. Vista Kanban de los departamentos Administración y Ventas en el módulo Empleados.](imagenes_p2/09_departamentos.png)

*Figura 9. Vista Kanban de los departamentos `Administración` y `Ventas` configurados en el módulo Empleados.*

### 3.4. Alta de empleados, avatares y usuario interno para Waylon Smithers

Se definieron los puestos de trabajo (`Camarera` y `Contable` en `hr.job`) y se registraron las fichas completas de ambos trabajadores en `hr.employee` con sus respectivas fotografías corporativas. Asimismo, se creó una cuenta de usuario interno de Odoo para el contable (**`smithers@demoe.es`**, en idioma `es_ES` y zona horaria `Europe/Madrid`) y se enlazó al campo `user_id` de **Waylon Smithers**, lo que permite delegar tareas contables y operativas con trazabilidad individual:

| Empleado | Puesto (`hr.job`) | Departamento | Correo laboral | Usuario Odoo (`res.users`) | Avatar |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lurleen Lumpkin** | `Camarera` | `Ventas` | `lurleen@demoe.es` | Sin acceso ERP | `avatar_lurleen.png` |
| **Waylon Smithers** | `Contable` | `Administración` | `smithers@demoe.es` | `smithers@demoe.es` | `avatar_smithers.png` |

![Figura 10. Directorio de empleados con Lurleen Lumpkin y Waylon Smithers (con icono de usuario interno vinculado).](imagenes_p2/10_empleados_creados.png)

*Figura 10. Directorio de empleados con Lurleen Lumpkin y Waylon Smithers, incluyendo el indicador de usuario interno vinculado.*

---

## 4. Fase 3: Aprovisionamiento formal con el módulo Compra (`purchase`)

### 4.1. Justificación empresarial

Ante la creciente demanda de bebidas sin alcohol, Moe decide ampliar su carta incorporando **Cerveza Duff 0.0**. Para evitar errores en precios o cantidades al realizar pedidos telefónicos a *Cervezas Duff S.A.*, Waylon Smithers propone implantar un circuito formal de compras mediante el módulo **Compra** (`purchase`). Este módulo permite emitir primero una **Solicitud de presupuesto (SdP)**, validar las condiciones acordadas con el proveedor y confirmarla posteriormente como **Pedido de compra** firme, enlazando el flujo directamente con la futura facturación del proveedor.

### 4.2. Instalación del módulo Compra

Desde **Aplicaciones** se localizó y activó el módulo **Compra** (`purchase`).

![Figura 11. Búsqueda e instalación del módulo Compra (purchase) en Odoo 17.](imagenes_p2/11_instalar_compra.png)

*Figura 11. Búsqueda e instalación del módulo Compra (`purchase`) en el catálogo de Aplicaciones.*

### 4.3. Alta de «Cerveza Duff 0.0» y Solicitud de presupuesto `P00001`

Se dio de alta la nueva referencia **`Cerveza Duff 0.0`** (con imagen `producto_cerveza_duff_00.png`, precio de coste `0,35 €`, habilitada para compra y venta e impuestos al 21 % configurados por defecto) y se generó la Solicitud de presupuesto **`P00001`** dirigida a **`Cervezas Duff S.A.`**:

| Documento | Proveedor | Producto | Cantidad | Precio unitario | Impuesto | Base imponible | IVA (21 %) | Total |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`P00001`** (`SdP`) | `Cervezas Duff S.A.` | `Cerveza Duff 0.0` | `50,00` | `0,35 €` | `21% G (Bienes)` | `17,50 €` | `3,68 €` | **`21,18 €`** |

![Figura 12. Solicitud de presupuesto P00001 de 50 unidades de Cerveza Duff 0.0 en estado SdP.](imagenes_p2/12_sdp_compra.png)

*Figura 12. Solicitud de presupuesto `P00001` a Cervezas Duff S.A. por 50 unidades de «Cerveza Duff 0.0» en estado `SdP`.*

### 4.4. Confirmación del Pedido de compra `P00001`

Una vez verificadas las condiciones económicas y de suministro con el proveedor, se ejecutó **Confirmar pedido** (`button_confirm`). Odoo promovió automáticamente **`P00001`** al estado **`Pedido de compra`**, selló la fecha de confirmación, registró el cambio de estado en el *chatter* (`SdP → Pedido de compra`) y habilitó la acción **Crear factura** para cerrar el ciclo contable cuando llegue la factura del proveedor.

![Figura 13. Pedido de compra P00001 confirmado con trazabilidad en el chatter y opción Crear factura habilitada.](imagenes_p2/13_pedido_compra_confirmado.png)

*Figura 13. Pedido de compra `P00001` confirmado, mostrando la transición en el *chatter* y el botón **Crear factura**.*

---

## 5. Fase 4: Ciclo comercial con el módulo Ventas (`sale_management`)

### 5.1. Justificación empresarial

Cuando clientes habituales realizan pedidos de volumen por cajas o solicitan pago aplazado —como las compras a 30 días de Barney Gumble—, generar facturas directamente desde contabilidad impide negociar y validar presupuestos previos o controlar el estado del pedido. La activación del módulo **Ventas** (`sale_management`) formaliza el proceso comercial completo: elaboración del presupuesto, aplicación de plazos de pago negociados, confirmación en pedido de venta y emisión automatizada de la factura vinculada.

### 5.2. Instalación del módulo Ventas

Desde **Aplicaciones** se buscó y activó el módulo **Ventas** (`sale_management`).

![Figura 14. Búsqueda e instalación del módulo Ventas (sale_management) en Odoo 17.](imagenes_p2/14_instalar_ventas.png)

*Figura 14. Búsqueda e instalación del módulo Ventas (`sale_management`) en el catálogo de Aplicaciones.*

### 5.3. Presupuesto `S00001` con condición de pago a 30 días

En **Ventas > Pedidos > Presupuestos** se elaboró el presupuesto **`S00001`** a nombre de **`Barney Gumble`**, estableciendo el plazo de pago **`30 días`** (`account.payment.term`) y fijando la nueva tarifa de venta de `Cerveza Duff` en `1,00 €` (sin IVA):

| Documento | Cliente | Condición de pago | Producto | Cantidad | Precio unitario | Impuesto | Base | IVA (21 %) | Total |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`S00001`** | `Barney Gumble` | `30 días` | `Cerveza Duff` | `22,00` | `1,00 €` | `21% G (Bienes)` | `22,00 €` | `4,62 €` | **`26,62 €`** |

![Figura 15. Presupuesto de venta S00001 para Barney Gumble por 22 unidades de Cerveza Duff con pago a 30 días.](imagenes_p2/15_presupuesto_venta_barney.png)

*Figura 15. Presupuesto de venta `S00001` dirigido a Barney Gumble por 22 unidades de «Cerveza Duff» con plazo de pago a `30 días`.*

### 5.4. Confirmación del pedido y facturación integrada (`INV/2026/00002`)

Aceptada la oferta por el cliente, se ejecutó el flujo comercial integrado hasta su contabilización definitiva:

1. **Confirmación comercial** (`action_confirm`), convirtiendo `S00001` en **Pedido de venta**.
2. **Emisión de factura desde el pedido** mediante el asistente `sale.advance.payment.inv` (factura regular).
3. **Publicación contable** (`action_post`), generando la factura **`INV/2026/00002`** por un importe total de **`26,62 €`** con vencimiento a `30 días`, botón inteligente `Pedidos de venta: 1` y referencia auditada en el historial (`Este asiento contable ha sido creado de: S00001`).

![Figura 16. Factura de cliente INV/2026/00002 generada y publicada directamente desde el pedido de venta S00001.](imagenes_p2/16_factura_venta_barney.png)

*Figura 16. Factura de cliente `INV/2026/00002` por `26,62 €`, generada y publicada directamente desde el pedido `S00001`.*

---

## 6. Fase 5: Servicio en barra con el módulo Punto de Venta (`point_of_sale`)

### 6.1. Justificación empresarial

Durante las horas punta en la barra resulta inviable redactar presupuestos o facturas ordinarias para cada consumición. Lurleen Lumpkin requiere un **Terminal Punto de Venta (TPV)** ágil y táctil que muestre fotografías claras de las bebidas con su precio final (IVA incluido), permita cobrar en efectivo en segundos, imprima tickets simplificados con el logotipo de **La taberna de Moe** y vuelque automáticamente el arqueo de caja en la contabilidad al cerrar el turno. El módulo **Punto de Venta** (`point_of_sale`) cubre íntegramente esta operativa de mostrador.

### 6.2. Instalación del módulo Punto de Venta

Desde **Aplicaciones** se localizó e instaló **Punto de venta** (`point_of_sale`), que incorpora automáticamente como dependencia técnica el núcleo de **Inventario** (`stock`) para gestionar la disponibilidad de artículos en tienda.

![Figura 17. Búsqueda e instalación del módulo Punto de venta (point_of_sale).](imagenes_p2/17_instalar_tpv.png)

*Figura 17. Búsqueda e instalación del módulo Punto de venta (`point_of_sale`) desde Aplicaciones.*

### 6.3. Habilitación de productos, imágenes y PVP con IVA incluido

En **Punto de venta > Productos** se marcó la propiedad **`Disponible en TPV`** (`available_in_pos = True`) en las dos bebidas de la carta, revisando sus fotografías corporativas, sus precios base y el IVA aplicable (`21% G (Bienes)`). Al operar el terminal `Shop` en modalidad de precios **impuestos incluidos** (`iface_tax_included = 'total'`), Odoo calcula y exhibe automáticamente el PVP final de barra:

| Producto | Disponible en TPV | Precio base (sin IVA) | Impuesto aplicado | PVP en pantalla TPV (IVA incl.) |
| :--- | :---: | :---: | :---: | :---: |
| **Cerveza Duff** | Sí | `1,00 €` | `21% G (Bienes)` | **`1,21 €`** |
| **Cerveza Duff 0.0** | Sí | `1,50 €` | `21% G (Bienes)` | **`1,82 €`** *(exacto `1,815 €`)* |

![Figura 18. Catálogo de productos habilitados para la venta en el terminal Punto de venta.](imagenes_p2/18_productos_tpv.png)

*Figura 18. Catálogo de bebidas habilitadas y configuradas para el terminal de Punto de venta.*

### 6.4. Apertura de sesión `POS/00001` y registro de ronda en barra

Desde el tablero principal de **Punto de venta** se abrió una **Nueva sesión** (`POS/00001`) en el terminal `Shop`, se validó el control de efectivo inicial y se registró una ronda real en barra compuesta por **`5` unidades de `Cerveza Duff`** y **`3` unidades de `Cerveza Duff 0.0`**:

- `5,00 × Cerveza Duff`: base `5,00 €` + IVA 21 % `1,05 €` = **`6,05 €`**
- `3,00 × Cerveza Duff 0.0`: base `4,50 €` + IVA 21 % `0,95 €` *(redondeo de `0,945 €`)* = **`5,45 €`**
- **Importe total del ticket:** **`11,50 €`** (**Base imponible:** `9,50 €` | **Impuestos:** **`2,00 €`**)

![Figura 19. Interfaz táctil del TPV con una ronda de 5 Cerveza Duff y 3 Cerveza Duff 0.0 por un total de 11,50 €.](imagenes_p2/19_sesion_tpv_pedido.png)

*Figura 19. Interfaz táctil del TPV con el pedido de 5 «Cerveza Duff» y 3 «Cerveza Duff 0.0» totalizando `11,50 €`.*

### 6.5. Validación de cobro en efectivo, ticket corporativo y cierre de caja

A continuación se pulsó **Pago**, se eligió el método **Efectivo** y se validó la transacción. Odoo emitió el pedido **`00001-001-0001`** mostrando la confirmación **`Pago exitoso`** junto al recibo simplificado personalizado con el logotipo de **La taberna de Moe**, el correo de contacto (`taverna@demoe.es`), el desglose detallado de unidades, el cambio (`0,00 €`) y el cuadro de impuestos (`21% | Importe 2,00 | Base 9,50 | Total 11,50`).

![Figura 20. Pantalla Pago exitoso y recibo simplificado con el logotipo corporativo de La taberna de Moe.](imagenes_p2/20_recibo_tpv.png)

*Figura 20. Confirmación de pago exitoso y ticket simplificado corporativo de «La taberna de Moe».*

Finalmente, se cerró de manera ordenada la sesión **`POS/00001`** declarando el efectivo contado en caja (`11,50 €`) y ejecutando el control de cierre (`action_pos_session_closing_control`), verificando el estado final **`closed`** y la generación automática del asiento contable sin descuadre de caja.

---

## 7. Fase 6: Ampliación del ERP con nuevos módulos de negocio

Una vez consolidado el núcleo económico, administrativo y de ventas en barra, **La Taberna de Moe** entra en una etapa de madurez y expansión. Dos retos reales surgen del propio éxito del establecimiento: por un lado, el uso intensivo del equipamiento técnico ha puesto en evidencia el riesgo de averías inesperadas en plena noche de servicio; por otro, el talento musical de Lurleen Lumpkin ofrece una oportunidad única para atraer nuevos clientes mediante conciertos en directo.

Para resolver ambos escenarios dentro del mismo ERP —aprovechando la lista de *«Otros módulos interesantes»* de la UT03— se implantan los módulos oficiales **Mantenimiento** (`maintenance`) y **Eventos** (`event`).

### 7.1. Módulo Mantenimiento (`maintenance`): gestión preventiva y correctiva de activos

#### Planteamiento de la nueva necesidad

Un viernes por la noche con la taberna abarrotada, el tirador principal de cerveza Duff sufrió una fuga súbita de CO₂ que interrumpió el servicio durante casi una hora. Este incidente alarmó a Moe, consciente de que una avería sin control en la cámara frigorífica podría estropear decenas de barriles o de que la icónica máquina Jukebox podría quedar fuera de servicio. Para evitar paradas imprevistas, decide implantar el módulo **Mantenimiento** (`maintenance`), centralizando el inventario de equipos críticos, sus responsables y la gestión diferenciada de incidencias urgentes (**mantenimiento correctivo**) y revisiones periódicas (**mantenimiento preventivo**).

#### Instalación del módulo Mantenimiento

Desde el catálogo **Aplicaciones** se buscó y activó **Mantenimiento** (`maintenance`).

![Figura 21. Búsqueda e instalación del módulo Mantenimiento (maintenance) en Aplicaciones.](imagenes_p2/21_instalar_mantenimiento.png)

*Figura 21. Búsqueda e instalación del módulo Mantenimiento (`maintenance`) desde el catálogo de Aplicaciones.*

#### Inventario de activos críticos y registro de peticiones

Se dieron de alta los tres equipos esenciales del local en `maintenance.equipment`, asignándolos al equipo de *Mantenimiento interno* junto a su responsable técnico y al empleado que los opera habitualmente:

| Equipo | Modelo | N.º de serie | Ubicación | Técnico / Responsable | Empleado asignado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tirador de Cerveza Duff** | `DuffMaster Pro 3000` | `DUFF-TIR-001` | Barra principal | Administrator | Lurleen Lumpkin |
| **Máquina de Discos Jukebox** | `Wurlitzer Springfield Classic` | `JUKE-SPF-089` | Salón clientes | Waylon Smithers | Lurleen Lumpkin |
| **Cámara Frigorífica de Barriles** | `FrigoBar Industrial 4C` | `FRIG-BAR-012` | Almacén trasero | Administrator | Waylon Smithers |

Sobre estos activos se registraron dos peticiones en el tablero Kanban (`maintenance.request`) que cubren ambos enfoques de mantenimiento:

1. **Petición correctiva (en curso):**
   - **Título:** `Fuga de CO2 en tirador de Cerveza Duff`
   - **Equipo:** `Tirador de Cerveza Duff / DUFF-TIR-001`
   - **Tipo:** Correctivo (`corrective`) | **Prioridad:** Máxima (3 estrellas) | **Estado:** **`En proceso`**
   - **Solicitante / Responsable:** `Lurleen Lumpkin` / `Administrator` | **Duración estimada:** `2,0 h`
2. **Petición preventiva (planificada):**
   - **Título:** `Revisión trimestral de temperatura de cámara frigorífica`
   - **Equipo:** `Cámara Frigorífica de Barriles / FRIG-BAR-012`
   - **Tipo:** Preventivo (`preventive`) | **Prioridad:** Media (2 estrellas) | **Estado:** **`Nueva solicitud`**
   - **Responsable:** `Waylon Smithers` | **Fecha programada:** a 7 días vista (`08/12/2026 11:00:00`) | **Duración estimada:** `1,5 h`

![Figura 22. Tablero Kanban del módulo Mantenimiento con las peticiones correctiva y preventiva de la taberna.](imagenes_p2/22_mantenimiento_taberna.png)

*Figura 22. Tablero Kanban de **Mantenimiento** mostrando la incidencia correctiva urgente (`En proceso`) y la revisión preventiva planificada (`Nueva solicitud`).*

---

### 7.2. Módulo Eventos (`event`): conciertos en directo y control de aforo

#### Planteamiento de la nueva necesidad

Con el local estabilizado, Moe decide capitalizar la fama local de su camarera **Lurleen Lumpkin**, reconocida cantante de música country en Springfield, organizando conciertos acústicos nocturnos para fidelizar a los habituales y captar nueva clientela. No obstante, la licencia de actividad limita estrictamente el aforo del establecimiento a **40 personas**. Para gestionar modalidades de entrada diferenciadas, descontar automáticamente las plazas disponibles en tiempo real y llevar un registro nominal de los asistentes confirmados, se implanta el módulo **Eventos** (`event`).

#### Instalación del módulo Eventos

Desde **Aplicaciones** se buscó e instaló el módulo oficial **Eventos** (`event`).

![Figura 23. Búsqueda e instalación del módulo Eventos (event) en Aplicaciones.](imagenes_p2/23_instalar_eventos.png)

*Figura 23. Búsqueda e instalación del módulo Eventos (`event`) desde el catálogo de Aplicaciones.*

#### Planificación del concierto, modalidades de entrada e inscritos

En **Eventos** se configuró el espectáculo **`Noche de Música Country con Lurleen Lumpkin`** (`event.event`) en zona horaria `Europe/Madrid`, activando el **aforo limitado a `40` asistentes** (`seats_limited = True`, `seats_max = 40`) y definiendo dos tipos de entrada (`event.event.ticket`):

| Modalidad de entrada | Cupo máximo | Inscritos | Plazas restantes |
| :--- | :---: | :---: | :---: |
| **Entrada General (incluye 1ª Cerveza Duff)** | `30` | `1` | `29` |
| **Entrada VIP Primera Fila** | `10` | `1` | `9` |
| **Total del evento** | **`40`** | **`2`** | **`38`** |

A continuación se registraron y confirmaron (`state = open`, etiqueta **`Inscrito`**) los dos primeros asistentes en `event.registration`:

- **Barney Gumble** (`barney.gumble@springfield.es`) — `Entrada General (incluye 1ª Cerveza Duff)`.
- **Homer Simpson** (`homer.simpson@springfield.es`, `+34 600 742 742`) — `Entrada VIP Primera Fila`.

En la vista de asistentes del evento se comprueba la ruta jerárquica (`Eventos / Noche de Música Country con Lurleen Lumpkin / Asistentes`), la confirmación nominal de ambos clientes y el descuento automático sobre el cupo disponible.

![Figura 24. Listado de asistentes inscritos en el evento Noche de Música Country con Lurleen Lumpkin.](imagenes_p2/24_eventos_taberna.png)

*Figura 24. Listado de asistentes confirmados en el evento «Noche de Música Country con Lurleen Lumpkin» con control de aforo.*

---

## 8. Copia de seguridad y restauración de Odoo 17 por consola en Ubuntu Server

Concluida la implantación funcional de todos los módulos sobre `taberna_moe`, es imprescindible establecer una política de respaldo fiable desde la línea de comandos del servidor **Ubuntu Server 24.04 LTS** (`ubuntuserver24lts`, IP `10.1.2.190`, usuario `alumno`, directorio destino `~/practica2/backups`), siguiendo las directrices de la Sección 8 de la teoría.

### 8.1. Componentes esenciales de una copia de seguridad o migración

Para garantizar una copia de seguridad íntegra —o una migración completa hacia otro servidor— sin pérdida de datos ni recursos adjuntos, deben respaldarse conjuntamente los siguientes elementos:

1. **Base de datos PostgreSQL (`taberna_moe`):** almacena toda la estructura relacional, registros de negocio (contactos, productos, facturas, pedidos, empleados, equipos, eventos, usuarios) y estado de los módulos instalados. Se exporta como volcado lógico SQL mediante `pg_dump`.
2. **Almacén de archivos adjuntos (*filestore*):** ubicado en `/home/odoo/.local/share/Odoo/filestore/taberna_moe`. Contiene todos los ficheros binarios (logotipo, imágenes de productos, avatares, documentos PDF y adjuntos `ir.attachment`) referenciados por hash desde la base de datos. Sin el *filestore*, las imágenes y adjuntos quedarían rotos tras una restauración.
3. **Directorio de sesiones:** ubicado en `/home/odoo/.local/share/Odoo/sessions`, donde persisten las sesiones de usuario activas.
4. **Fichero de configuración de Odoo:** `/home/odoo/conf/odoo-server.conf`, que define `addons_path`, las credenciales de acceso a PostgreSQL (`db_host`, `db_port`, `db_user`, `db_password`) y el hash de la contraseña maestra (`admin_passwd`).
5. **Módulos personalizados (*custom addons*):** tras verificar `addons_path = /home/odoo/odoo/odoo/addons,/home/odoo/odoo/addons` y `/home/odoo/.local/share/Odoo/addons` (que únicamente contiene el subdirectorio vacío `17.0` sin módulos de terceros adicionales), se incluye igualmente `/home/odoo/.local/share/Odoo/addons` en el archivado para conservar la estructura íntegra del directorio de datos.
6. *(Opcional en migración completa de servidor)* La unidad `systemd` (`/etc/systemd/system/odoo.service`) para replicar exactamente los parámetros de arranque del demonio.

### 8.2. Comprobación previa de servicios y bases de datos en PostgreSQL

Antes de lanzar el respaldo, se comprueba que los servicios `postgresql` y `odoo` estén activos y que la base de datos `taberna_moe` figure correctamente en el clúster:

```bash
sudo systemctl status postgresql --no-pager -l
sudo systemctl status odoo --no-pager -l
sudo -u postgres psql -l
```

Estado verificado del servicio `postgresql`:

```text
● postgresql.service - PostgreSQL RDBMS
     Loaded: loaded (/usr/lib/systemd/system/postgresql.service; enabled; preset: enabled)
     Active: active (exited) since Tue 2026-12-01 18:35:52 UTC; 36min ago
   Main PID: 881 (code=exited, status=0/SUCCESS)
        CPU: 538us

dic 01 18:35:52 ubuntuserver24lts systemd[1]: Starting postgresql.service - PostgreSQL RDBMS...
dic 01 18:35:52 ubuntuserver24lts systemd[1]: Finished postgresql.service - PostgreSQL RDBMS.
```

Estado verificado del servicio `odoo`:

```text
● odoo.service - Odoo 17
     Loaded: loaded (/etc/systemd/system/odoo.service; enabled; preset: enabled)
     Active: active (running) since Tue 2026-12-01 18:35:52 UTC; 36min ago
       Docs: http://www.odoo.com
   Main PID: 883 (python3)
      Tasks: 5 (limit: 7106)
     Memory: 516.1M (peak: 548.3M)
        CPU: 59.813s
     CGroup: /system.slice/odoo.service
             └─883 /usr/bin/python3 /home/odoo/odoo/odoo-bin -c /home/odoo/conf/odoo-server.conf --logfile /home/odoo/odoo.log --dev=all
```

Listado de bases de datos devuelto por `sudo -u postgres psql -l`:

```text
                                                        List of databases
    Name     |  Owner   | Encoding | Locale Provider |   Collate   |    Ctype    | ICU Locale | ICU Rules |   Access privileges
-------------+----------+----------+-----------------+-------------+-------------+------------+-----------+-----------------------
 postgres    | postgres | UTF8     | libc            | es_ES.UTF-8 | es_ES.UTF-8 |            |           |
 taberna_moe | odoo     | UTF8     | libc            | C           | es_ES.UTF-8 |            |           |
 template0   | postgres | UTF8     | libc            | es_ES.UTF-8 | es_ES.UTF-8 |            |           | =c/postgres          +
             |          |          |                 |             |             |            |           | postgres=CTc/postgres
 template1   | postgres | UTF8     | libc            | es_ES.UTF-8 | es_ES.UTF-8 |            |           | =c/postgres          +
             |          |          |                 |             |             |            |           | postgres=CTc/postgres
 test        | odoo     | UTF8     | libc            | C           | es_ES.UTF-8 |            |           |
(5 rows)
```

Se confirma que `taberna_moe` existe, emplea codificación `UTF8` y pertenece al rol `odoo`.

### 8.3. Justificación técnica: por qué no debe detenerse PostgreSQL durante `pg_dump`

La herramienta `pg_dump` efectúa una **copia de seguridad lógica** actuando como un **cliente SQL** conectado al motor PostgreSQL (mediante socket local Unix o TCP/IP). En consecuencia:

1. **Requiere el servicio levantado:** si `postgresql` se encuentra detenido, `pg_dump` no puede establecer conexión con el demonio ni leer el catálogo del sistema, fallando de inmediato (`could not connect to server`).
2. **Garantiza consistencia en caliente (MVCC):** aprovechando el control de concurrencia multiversión (MVCC) de PostgreSQL, `pg_dump` abre una única transacción en nivel de aislamiento `REPEATABLE READ` (instantánea consistente), exportando todas las tablas en un punto temporal coherente sin bloquear la actividad concurrente de otros usuarios.
3. **Diferencia frente a las copias físicas:** únicamente sería obligatorio detener `postgresql` si se realizara una copia en frío de los ficheros binarios de datos (`/var/lib/postgresql/...`) a nivel de sistema de ficheros, ya que copiarlos en caliente sin protocolos WAL/PITR provocaría corrupción. Con `pg_dump`, en cambio, el servicio `postgresql` debe permanecer siempre **activo**.

> **Buena práctica en producción:** aunque `postgresql` debe continuar en ejecución, en entornos con elevada escritura concurrente puede detenerse brevemente el servicio `odoo` durante el respaldo para evitar cualquier desfase puntual entre la base de datos y los archivos recién subidos al `filestore`.

### 8.4. Ejecución de la copia de seguridad completa (`pg_dump` y `tar`)

#### Volcado lógico de la base de datos `taberna_moe`

```bash
mkdir -p ~/practica2/backups
sudo -u odoo pg_dump -U odoo taberna_moe > ~/practica2/backups/taberna_moe_backup.sql
```

El comando finalizó con código de salida `0` sin errores. Funcionó directamente con el usuario `odoo` gracias a que `/etc/postgresql/16/main/pg_hba.conf` habilita la autenticación `local all all peer` por socket Unix y `odoo` es propietario de `taberna_moe`. *(Si en otro servidor existiesen restricciones de autenticación `peer`/`ident`, podría ejecutarse como superusuario mediante `sudo -u postgres pg_dump taberna_moe > ~/practica2/backups/taberna_moe_backup.sql`.)*

#### Empaquetado comprimido de configuración y datos de Odoo

```bash
sudo tar -czf ~/practica2/backups/odoo_config_y_datos.tar.gz \
  /home/odoo/conf/odoo-server.conf \
  /home/odoo/.local/share/Odoo/filestore/taberna_moe \
  /home/odoo/.local/share/Odoo/sessions \
  /home/odoo/.local/share/Odoo/addons

sudo chown alumno:alumno ~/practica2/backups/odoo_config_y_datos.tar.gz
```

Salida informativa devuelta por `tar`:

```text
tar: Removing leading `/' from member names
tar: Removing leading `/' from hard link targets
```

Este aviso es completamente normal y seguro: `tar` suprime la barra raíz inicial `/` para almacenar rutas relativas y prevenir sobrescrituras accidentales al extraer en una ruta de prueba.

### 8.5. Verificación de integridad de los ficheros generados

Para validar que el respaldo es utilizable y no quedó truncado, se inspeccionaron el tamaño, los permisos, la cabecera y el cierre del volcado SQL, así como el contenido del archivo comprimido:

```bash
ls -lh ~/practica2/backups/
head -n 20 ~/practica2/backups/taberna_moe_backup.sql
tail -n 10 ~/practica2/backups/taberna_moe_backup.sql
```

Listado y tamaños verificados (`ls -lh ~/practica2/backups/`):

```text
total 26M
-rw-r--r-- 1 alumno alumno 3,6M dic  1 19:12 odoo_config_y_datos.tar.gz
-rw-rw-r-- 1 alumno alumno  22M dic  1 19:12 taberna_moe_backup.sql
```

Cabecera del volcado SQL (`head -n 20`):

```sql
--
-- PostgreSQL database dump
--

\restrict l1gvyzstT8hWDLx7LQFgFeZgi2o14Ojd8gd3kyZPHcSi2QmPIqRLc1Yde7x4GM6

-- Dumped from database version 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;
```

Cierre del volcado SQL (`tail -n 10`):

```sql
REVOKE USAGE ON SCHEMA public FROM PUBLIC;
GRANT ALL ON SCHEMA public TO PUBLIC;


--
-- PostgreSQL database dump complete
--

\unrestrict l1gvyzstT8hWDLx7LQFgFeZgi2o14Ojd8gd3kyZPHcSi2QmPIqRLc1Yde7x4GM6
```

Resumen de comprobaciones adicionales verificadas:

- **Extensión del volcado `taberna_moe_backup.sql`:** `144.024` líneas totales (`22 MB`), finalizando limpiamente con `-- PostgreSQL database dump complete`.
- **Contenido de `odoo_config_y_datos.tar.gz` (`tar -tzf`):** `916` elementos (`3,6 MB`), incluyendo `home/odoo/conf/odoo-server.conf`, todo `filestore/taberna_moe/`, `sessions/` y `addons/`.
- **Continuidad de servicios (`systemctl is-active postgresql odoo`):** ambos servicios permanecieron en estado `active` durante y después del proceso.

![Figura 25. Evidencia de consola en Ubuntu Server 24.04 LTS mostrando la ejecución y verificación completa de la copia de seguridad de taberna_moe.](imagenes_p2/25_backup_consola.png)

*Figura 25. Evidencia de consola en Ubuntu Server 24.04 LTS mostrando el volcado `pg_dump`, el empaquetado `tar.gz` y la verificación de integridad.*

### 8.6. Procedimiento completo de restauración mediante `psql`

Para restaurar la copia de seguridad ante un fallo en el mismo servidor o al migrar a un equipo nuevo (con `postgresql` en ejecución), se debe aplicar la siguiente secuencia ordenada:

#### Paso 1. Detener el servicio Odoo

Detener el servidor de aplicaciones libera todas las conexiones activas sobre la base de datos:

```bash
sudo systemctl stop odoo
```

#### Paso 2. Recrear la base de datos vacía perteneciente a `odoo`

Se elimina la instancia anterior (si existe) y se crea una nueva base de datos limpia con codificación `UTF8`:

```bash
sudo -u postgres dropdb --if-exists taberna_moe
sudo -u postgres createdb -O odoo -E UTF8 -T template0 --lc-collate=C --lc-ctype=es_ES.UTF-8 taberna_moe
```

*(En un servidor nuevo donde aún no exista el rol `odoo`, debe crearse previamente mediante `sudo -u postgres createuser -s odoo` o con los permisos correspondientes.)*

#### Paso 3. Importar el volcado SQL mediante `psql`

```bash
sudo -u odoo psql -U odoo -d taberna_moe < ~/practica2/backups/taberna_moe_backup.sql
```

*(Alternativamente, como superusuario `postgres` si hubiera restricciones de extensiones o permisos: `sudo -u postgres psql -d taberna_moe -f ~/practica2/backups/taberna_moe_backup.sql`.)*

#### Paso 4. Restaurar la configuración y los datos de Odoo (`filestore`, `sessions`, `addons`)

```bash
sudo tar -xzf ~/practica2/backups/odoo_config_y_datos.tar.gz -C /
sudo chown -R odoo:odoo /home/odoo/conf /home/odoo/.local/share/Odoo
```

#### Paso 5. Arrancar nuevamente el servicio Odoo y verificar su estado

```bash
sudo systemctl start odoo
sudo systemctl status odoo --no-pager
```

---

## 9. Conclusiones y matriz de verificación final

La implantación escalonada de **Odoo 17 Community** sobre la base de datos limpia `taberna_moe` pone de manifiesto el valor práctico de una arquitectura ERP modular para la transformación digital de una pyme. Partiendo de una gestión completamente manual, **La Taberna de Moe** ha integrado progresivamente bajo un único modelo de datos relacional la contabilidad conforme al PGC español, los recursos humanos, el aprovisionamiento a proveedores, la venta a crédito, el punto de venta táctil en barra, el mantenimiento de equipamiento crítico, la organización de eventos con control de aforo y una estrategia verificada de copias de seguridad por consola.

| Fase / Bloque | Módulos / Herramientas | Registros y hitos verificados en `taberna_moe` | Evidencias |
| :--- | :--- | :--- | :---: |
| **Fase 1** | `account`, `mail`, `l10n_es` | BD `taberna_moe` limpia, empresa `La taberna de Moe`, `España - PyMEs (2008)`, `INV/2026/00001` (`605,00 €`, pendiente), `FACTU/2026/12/0001` (`363,00 €`, `PAGADA`). | Figuras 1–7 |
| **Fase 2** | `hr` | Departamentos `Administración` y `Ventas`; empleados `Lurleen Lumpkin` (`Camarera`) y `Waylon Smithers` (`Contable`, usuario interno `smithers@demoe.es`). | Figuras 8–10 |
| **Fase 3** | `purchase` | Alta de `Cerveza Duff 0.0`; SdP `P00001` (`50 × 0,35 €`, base `17,50 €` / total `21,18 €`) confirmada en Pedido de compra. | Figuras 11–13 |
| **Fase 4** | `sale_management` | Presupuesto y Pedido `S00001` (`30 días`, `22 × 1,00 €`, base `22,00 €` / total `26,62 €`); factura publicada `INV/2026/00002`. | Figuras 14–16 |
| **Fase 5** | `point_of_sale` (`stock`) | Productos en TPV (`1,21 €` y `1,82 €` PVP); sesión `POS/00001` (`5× Duff` + `3× Duff 0.0` = `11,50 €`, IVA `2,00 €`), ticket corporativo y cierre contable (`closed`). | Figuras 17–20 |
| **Fase 6** | `maintenance`, `event` | 3 activos + 2 peticiones de mantenimiento (correctiva `En proceso` y preventiva `Nueva solicitud`); concierto con aforo `40`, 2 tarifas y 2 inscritos (`Barney Gumble`, `Homer Simpson`). | Figuras 21–24 |
| **Backup** | `pg_dump`, `tar`, `psql` | Volcado `taberna_moe_backup.sql` (`22 MB`, `144.024` líneas) y `odoo_config_y_datos.tar.gz` (`3,6 MB`, `916` entradas) verificados en `ubuntuserver24lts` + guía de restauración. | Figura 25 |
