# UT03. Práctica 2. Implantación de Odoo 17 en la empresa — Caso práctico: «La Taberna de Moe»

| Campo | Valor |
| :--- | :--- |
| **Módulo / Unidad** | Sistemas de Gestión Empresarial (SGE) — UT03. Práctica 2 |
| **Empresa implantada** | **La taberna de Moe** (`Calle Falsa 123`, España) |
| **Equipo cliente** | Microsoft Windows 10 Enterprise LTSC (10.0.17763, 64 bits) |
| **Servidor Odoo 17** | `http://10.1.2.190:8069` (`ubuntuserver24lts` — Ubuntu 24.04.5 LTS) |
| **Acceso SSH verificado** | `alumno@10.1.2.190` (`SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk`) |
| **Base de datos** | `taberna_moe` (sin datos de demostración, idioma `es_ES`, país `España`) |
| **Credenciales de administrador** | `taverna@demoe.es` / `admin` |
| **Herramientas cliente** | Python `3.12.10`, Playwright `1.65.2` (Chromium), Pillow `13.0.0`, PuTTY (`plink`) |
| **Evidencias gráficas (`1920×1080`)** | `imagenes_p2/` (`01_crear_bd_taberna_moe.png` a `24_eventos_taberna.png`) |

---

## Introducción y planteamiento del caso práctico

**La Taberna de Moe** es una pyme hostelera que durante años ha gestionado su actividad diaria de forma completamente manual: cuentas fiadas en servilletas (especialmente las de su cliente más habitual, Barney Gumble), albaranes en papel de su proveedor principal (*Cervezas Duff S.A.*) y una caja registradora tradicional sin trazabilidad contable.

Con el objetivo de profesionalizar el negocio, controlar cobros y pagos, incorporar personal, agilizar el servicio en barra y escalar hacia nuevas líneas de actividad, se aborda la **implantación progresiva y modular de Odoo 17 Community** desde cero sobre una base de datos limpia (`taberna_moe`), activando únicamente las aplicaciones que responden a cada necesidad real conforme evoluciona la empresa.

---

## 0. Preparación técnica previa del entorno

### 0.1. Comprobación de la Master Password en el servidor por SSH

Antes de acceder al gestor de bases de datos (`/web/database/manager`), se verificó la configuración del servidor Odoo 17 leyendo `/home/odoo/conf/odoo-server.conf` mediante SSH desde Windows 10 y se consultó el listado de bases de datos existentes (`/web/database/list`, donde únicamente estaba presente `test`):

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

Contrastando el hash PBKDF2-SHA512 (`600.000` iteraciones) con `hashlib.pbkdf2_hmac` en Python se confirmó que la *Master Password* configurada en el servidor es `admin` (distinta de la contraseña generada inicialmente `qp3x-9a6j-7ch6`).

### 0.2. Generación de activos gráficos corporativos con Python + Pillow

Para reproducir un entorno de producción realista y dotar de identidad visual a la empresa, los recibos del TPV, los productos y el directorio de personal, se creó el script `generar_imagenes.py` utilizando **Pillow `13.0.0`**, generando cinco imágenes PNG en `assets/`:

| Archivo local | Uso en Odoo 17 |
| :--- | :--- |
| `assets/logo_taberna_moe.png` | Logotipo corporativo de **La taberna de Moe** (ficha de empresa y cabecera del ticket TPV). |
| `assets/producto_cerveza_duff.png` | Fotografía de producto **Cerveza Duff** (lata 33 cl clásica roja/dorada). |
| `assets/producto_cerveza_duff_00.png` | Fotografía de producto **Cerveza Duff 0.0** (lata 33 cl sin alcohol azul/plata). |
| `assets/avatar_lurleen.png` | Avatar del empleado **Lurleen Lumpkin** (`Camarera`). |
| `assets/avatar_smithers.png` | Avatar y foto de usuario de **Waylon Smithers** (`Contable`). |

---

## FASE 1 — Base de datos y Módulo Facturación (`account`)

> **Necesidad empresarial:** El primer problema urgente de Moe es el descontrol financiero. No sabe cuánto dinero le debe exactamente Barney Gumble ni lleva un registro ordenado de las facturas pagadas a *Cervezas Duff S.A.*. Necesita poner en marcha un entorno ERP limpio, con identidad corporativa propia, adaptado al Plan General Contable español para PyMEs y capaz de emitir facturas de cliente y contabilizar pagos a proveedores.

### 1.1. Creación de la base de datos `taberna_moe` e inicio de sesión

Desde `http://10.1.2.190:8069/web/database/manager` se abrió el asistente **Create Database** y se creó la base de datos `taberna_moe` **sin datos de demostración** (`Demo Data` desmarcado) para garantizar un entorno empresarial limpio:

| Campo del formulario | Valor configurado | Finalidad técnica |
| :--- | :--- | :--- |
| **Master Password** | `admin` | Autorización administrativa sobre el servidor Odoo. |
| **Database Name** | `taberna_moe` | Identificador de la nueva BD en PostgreSQL 16. |
| **Email** | `taverna@demoe.es` | Login del superadministrador (`uid = 2`). |
| **Password** | `admin` | Contraseña inicial de acceso a la instancia. |
| **Language** | `Spanish / Español` (`es_ES`) | Carga automática de traducciones al castellano. |
| **Country** | `Spain` (`es`) | Preselección de divisa `EUR`, zona horaria `Europe/Madrid` y paquete fiscal español. |
| **Demo Data** | Desmarcado | Evita la inserción de registros ficticios de demostración. |

![Creación de la base de datos taberna_moe sin datos de demostración](imagenes_p2/01_crear_bd_taberna_moe.png)

Finalizada la inicialización, se inició sesión en `http://10.1.2.190:8069/web/login?db=taberna_moe` con `taverna@demoe.es` / `admin`.

---

### 1.2. Instalación del módulo Facturación (`account`) y resolución de dependencias

En el catálogo **Aplicaciones** se buscó **Facturación** (`account`) y se procedió a su activación. Este módulo constituye el núcleo financiero de Odoo Community y permite gestionar facturas de clientes, facturas de proveedores, impuestos, diarios y registro de pagos.

![Búsqueda e instalación del módulo Facturación](imagenes_p2/02_instalar_facturacion.png)

Una vez completada la instalación, al filtrar en **Aplicaciones** por **Instalado**, se comprueba que Odoo ha resuelto automáticamente la arquitectura modular de dependencias: además de **Facturación** (`account`), ha quedado instalada la aplicación **Conversaciones** (`mail`, que aporta el *chatter*, seguimiento de auditoría y mensajería en todos los documentos), junto con el paquete técnico de localización fiscal española (`l10n_es`).

![Módulos instalados tras activar Facturación: Facturación y Conversaciones](imagenes_p2/03_modulos_instalados_facturacion.png)

---

### 1.3. Configuración de la identidad corporativa de la empresa

En **Ajustes > Opciones generales > Empresas > Actualizar información** (`res.company`, id `1`) se sustituyó la ficha genérica inicial (`My Company`) por los datos reales de la taberna y se cargó el logotipo corporativo:

- **Nombre de la empresa:** `La taberna de Moe`
- **Dirección:** `Calle Falsa 123`
- **País:** `España`
- **Correo electrónico:** `taverna@demoe.es`
- **Moneda:** `EUR`
- **Logotipo:** `assets/logo_taberna_moe.png`

Esta configuración repercute de forma transversal en todo el ERP: cabeceras de facturas PDF, recibos simplificados del TPV y documentos comerciales de compra y venta.

![Configuración de datos corporativos de La taberna de Moe](imagenes_p2/04_datos_empresa.png)

---

### 1.4. Comprobación de localización fiscal e impuestos por defecto

En **Ajustes > Facturación / Contabilidad** se verificó el paquete contable y fiscal cargado automáticamente para España y se comprobaron los impuestos por defecto aplicables a operaciones locales de bienes:

- **Paquete de localización fiscal:** `España - PyMEs (2008)` (`chart_template = es_pymes`, Plan General Contable de Pequeñas y Medianas Empresas).
- **País fiscal:** `España` | **Moneda principal:** `EUR` | **Método de redondeo:** `Redondear por línea`.
- **Impuesto de venta por defecto:** `21% G (Bienes)` — *IVA 21% (Bienes)* (`account.tax` id `1`, no incluido en precio).
- **Impuesto de compra por defecto:** `21% G (Bienes)` — *21% IVA (bienes corrientes)* (`account.tax` id `3`, no incluido en precio).

> **Nota técnica sobre la nomenclatura fiscal (`l10n_es` en Odoo 17):** En la localización oficial española `España - PyMEs (2008)` de Odoo 17, el impuesto de IVA soportado en compras de bienes corrientes (identificador interno `P_IVA21_BC`, equivalente al clásico `21% G INC (Bienes)` de versiones anteriores) se etiqueta en interfaz como `21% G (Bienes)` con descripción `21% IVA (bienes corrientes)`, calculando igualmente el 21 % sobre la base imponible.

![Configuración de localización fiscal España - PyMEs (2008) e impuestos por defecto](imagenes_p2/05_localizacion_fiscal.png)

---

### 1.5. Alta de contactos, producto estrella y primeras facturas

Para inaugurar la contabilidad real de la taberna se registraron en **Facturación** los tres elementos maestros básicos:

1. **Cliente:** `Barney Gumble` (contacto individual, España, `customer_rank = 1`).
2. **Proveedor:** `Cervezas Duff S.A.` (compañía, España, `supplier_rank = 1`, notas internas: `Industrias Duff`).
3. **Producto:** `Cerveza Duff` (consumible, foto `producto_cerveza_duff.png`, impuesto de venta `21% G (Bienes)`, impuesto de compra `21% G (Bienes)`).

#### Factura de cliente a `Barney Gumble` (publicada, pendiente de cobro)

Barney vuelve a dejar su cuenta pendiente. Se emite y publica (`action_post`) la factura **`INV/2026/00001`** sin registrar pago para que refleje fielmente el saldo deudor:

| Concepto | Cantidad | Precio unitario | Impuesto | Base imponible | IVA (21 %) | Total | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Cerveza Duff` | `1.000,00` | `0,50 €` | `21% G (Bienes)` | `500,00 €` | `105,00 €` | **`605,00 €`** | `Publicado` (Adeudado: `605,00 €`) |

![Factura de cliente INV/2026/00001 a Barney Gumble pendiente de pago](imagenes_p2/06_factura_cliente_barney.png)

#### Factura de proveedor de `Cervezas Duff S.A.` (publicada y pagada)

Para garantizar el suministro continuo de cerveza, Moe abona al contado la factura de su proveedor principal. Se crea y publica la factura de proveedor **`FACTU/2026/12/0001`**:

| Concepto | Cantidad | Precio unitario | Impuesto | Base imponible | IVA (21 %) | Total | Estado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Cerveza Duff` | `1.000,00` | `0,30 €` | `21% G (Bienes)` | `300,00 €` | `63,00 €` | **`363,00 €`** | **`PAGADA`** (Adeudado: `0,00 €`) |

> **Nota técnica (estado `PAGADA` en Odoo 17):** Por defecto, los diarios en Odoo 17 utilizan una cuenta transitoria de pagos pendientes que deja la factura en estado `EN PROCESO DE PAGO` hasta conciliar un extracto. Al configurar la cuenta `570001 Efectivo` directamente en la línea del método de pago saliente del diario `Efectivo` y ejecutar el asistente **Registrar pago**, el asiento contable se concilia de forma inmediata y la factura muestra la cinta verde **`PAGADA`**.

![Factura de proveedor FACTU/2026/12/0001 pagada con cinta verde PAGADA](imagenes_p2/07_factura_proveedor_pagada.png)

---

## FASE 2 — Módulo Empleados (`hr`)

> **Necesidad empresarial:** El negocio empieza a despegar y Moe ya no puede encargarse en solitario de servir tras la barra y llevar las cuentas. Decide estructurar la taberna en dos áreas funcionales (`Administración` y `Ventas`) y contratar a dos profesionales clave: **Lurleen Lumpkin** como camarera y **Waylon Smithers** como contable, dotando además a este último de acceso propio a Odoo para gestionar la administración.

### 2.1. Instalación del módulo Empleados (`hr`)

Desde **Aplicaciones** se localizó y activó el módulo **Empleados** (`hr`), que habilita el directorio de personal, los puestos de trabajo y la estructura departamental:

![Búsqueda e instalación del módulo Empleados](imagenes_p2/08_instalar_empleados.png)

---

### 2.2. Creación de departamentos: `Administración` y `Ventas`

En **Empleados > Departamentos** (`hr.department`) se definieron los dos departamentos que vertebran la organización de la taberna:

- **Administración:** encargado de la gestión contable, fiscal y financiera (agrupa al Administrador y a Waylon Smithers).
- **Ventas:** encargado de la atención al público y servicio en barra (donde se integra Lurleen Lumpkin).

![Vista Kanban de departamentos Administración y Ventas](imagenes_p2/09_departamentos.png)

---

### 2.3. Alta de empleados con avatares y usuario interno para Waylon Smithers

Se dieron de alta los puestos de trabajo (`Camarera` y `Contable`) y las fichas de ambos empleados en `hr.employee` con sus respectivos avatares PNG. Además, para reflejar la delegación administrativa real, se creó la cuenta de usuario interno de Odoo **`smithers@demoe.es`** (`res.users`) en idioma `es_ES` y zona horaria `Europe/Madrid`, vinculándola al campo `user_id` de **Waylon Smithers** (visible en su tarjeta del directorio mediante el icono de usuario asociado):

| Empleado | Puesto (`hr.job`) | Departamento | Correo laboral | Cuenta Odoo (`res.users`) | Avatar |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lurleen Lumpkin** | `Camarera` | `Ventas` | `lurleen@demoe.es` | Sin acceso ERP | `avatar_lurleen.png` |
| **Waylon Smithers** | `Contable` | `Administración` | `smithers@demoe.es` | `smithers@demoe.es` | `avatar_smithers.png` |

![Directorio de empleados creados con avatares y usuario vinculado](imagenes_p2/10_empleados_creados.png)

---

## FASE 3 — Módulo Compra (`purchase`)

> **Necesidad empresarial:** Cada vez más clientes piden alternativas sin alcohol, por lo que Moe decide incorporar **Cerveza Duff 0.0** a su carta. Sin embargo, para evitar desajustes con *Cervezas Duff S.A.*, Waylon Smithers recomienda dejar de hacer pedidos por teléfono e implantar un circuito formal de aprovisionamiento: primero **Solicitud de presupuesto (SdP)** y, tras validar precios y cantidades, confirmación en **Pedido de compra**.

### 3.1. Instalación del módulo Compra (`purchase`)

Desde **Aplicaciones** se buscó e instaló el módulo oficial **Compra** (`purchase`):

![Búsqueda e instalación del módulo Compra](imagenes_p2/11_instalar_compra.png)

---

### 3.2. Alta de `Cerveza Duff 0.0` y creación de la Solicitud de presupuesto `P00001`

Se creó el nuevo producto **`Cerveza Duff 0.0`** (con foto `producto_cerveza_duff_00.png`, coste de compra `0,35 €`, habilitado para compra y venta, e impuestos al 21 % configurados por defecto) y se generó la Solicitud de presupuesto **`P00001`** dirigida al proveedor **`Cervezas Duff S.A.`**:

| Documento | Proveedor | Producto | Cantidad | Precio unitario | Impuesto | Base imponible | IVA (21 %) | Total |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`P00001`** (`SdP`) | `Cervezas Duff S.A.` | `Cerveza Duff 0.0` | `50,00` | `0,35 €` | `21% G (Bienes)` | `17,50 €` | `3,68 €` | **`21,18 €`** |

![Solicitud de presupuesto P00001 en estado SdP](imagenes_p2/12_sdp_compra.png)

---

### 3.3. Confirmación en Pedido de compra `P00001`

Tras comprobar que las condiciones de precio y entrega son correctas, se pulsó **Confirmar pedido** (`button_confirm`). Odoo transicionó el documento **`P00001`** al estado **`Pedido de compra`**, registró la fecha de confirmación, dejó constancia en el *chatter* (`SdP → Pedido de compra`) y habilitó el botón **Crear factura** para la posterior recepción y contabilización de la factura del proveedor:

![Pedido de compra P00001 confirmado](imagenes_p2/13_pedido_compra_confirmado.png)

---

## FASE 4 — Módulo Ventas (`sale_management`)

> **Necesidad empresarial:** Para pedidos de cierto volumen o ventas a crédito a clientes conocidos (como las compras por cajas de Barney Gumble con pago aplazado a 30 días), facturar directamente no ofrece control comercial previo. Se implanta el módulo **Ventas** para gestionar presupuestos formales, aplicar condiciones de pago negociadas y transformar automáticamente cada pedido confirmado en su correspondiente factura contable.

### 4.1. Instalación del módulo Ventas (`sale_management`)

Desde **Aplicaciones** se localizó y activó el módulo **Ventas** (`sale_management`):

![Búsqueda e instalación del módulo Ventas](imagenes_p2/14_instalar_ventas.png)

---

### 4.2. Creación del presupuesto `S00001` con pago a `30 días`

En **Ventas > Pedidos > Presupuestos** se creó el presupuesto **`S00001`** para **`Barney Gumble`**, asignando la condición de pago **`30 días`** (`account.payment.term`) y actualizando el precio de venta a `1,00 €` sin IVA por unidad:

| Documento | Cliente | Condición de pago | Producto | Cantidad | Precio unitario | Impuesto | Base | IVA (21 %) | Total |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`S00001`** | `Barney Gumble` | `30 días` | `Cerveza Duff` | `22,00` | `1,00 €` | `21% G (Bienes)` | `22,00 €` | `4,62 €` | **`26,62 €`** |

![Presupuesto de venta S00001 para Barney Gumble con pago a 30 días](imagenes_p2/15_presupuesto_venta_barney.png)

---

### 4.3. Confirmación del pedido y facturación integrada (`INV/2026/00002`)

Aceptado el presupuesto por el cliente, se ejecutó el flujo comercial completo:

1. **Confirmación del presupuesto** (`action_confirm`), convirtiendo `S00001` en **Pedido de venta**.
2. **Creación de factura desde el propio pedido** mediante el asistente `sale.advance.payment.inv` (factura regular sobre cantidades entregadas/pedidas).
3. **Publicación de la factura** (`action_post`), generando **`INV/2026/00002`** por un importe total de **`26,62 €`** con vencimiento a `30 días`, enlace inteligente `Pedidos de venta: 1` y trazabilidad directa en el historial (`Este asiento contable ha sido creado de: S00001`).

![Factura de venta INV/2026/00002 generada y publicada desde S00001](imagenes_p2/16_factura_venta_barney.png)

---

## FASE 5 — Módulo Punto de venta (`point_of_sale`)

> **Necesidad empresarial:** En horas punta en la barra de la taberna es inviable emitir presupuestos o facturas ordinarias por cada ronda de cervezas. Lurleen Lumpkin necesita un terminal táctil rápido e intuitivo que muestre las fotos de las bebidas con el PVP final (IVA incluido), calcule cambios en efectivo al instante, emita tickets con el logotipo de **La taberna de Moe** y vuelque automáticamente el cierre de caja en la contabilidad.

### 5.1. Instalación del módulo Punto de venta (`point_of_sale`)

Desde **Aplicaciones** se buscó y activó **Punto de venta** (`point_of_sale`), el cual instala como dependencia técnica el núcleo de **Inventario** (`stock`) para el control de productos en tienda:

![Búsqueda e instalación del módulo Punto de venta](imagenes_p2/17_instalar_tpv.png)

---

### 5.2. Habilitación de productos, imágenes y tarifas en el TPV

En **Punto de venta > Productos** se activó la casilla **`Disponible en TPV`** (`available_in_pos = True`) para las dos referencias de bebida, verificando sus imágenes corporativas, sus precios base (sin IVA) y el impuesto de venta `21% G (Bienes)`. Dado que la configuración del TPV `Shop` trabaja con visualización de precios **impuestos incluidos** (`iface_tax_included = 'total'`), Odoo calcula automáticamente el PVP mostrado al público en barra:

| Producto | Disponible en TPV | Precio base (sin IVA) | Impuesto aplicado | PVP en pantalla TPV (IVA incl.) |
| :--- | :---: | :---: | :---: | :---: |
| **Cerveza Duff** | Sí | `1,00 €` | `21% G (Bienes)` | **`1,21 €`** |
| **Cerveza Duff 0.0** | Sí | `1,50 €` | `21% G (Bienes)` | **`1,82 €`** *(exacto `1,815 €`)* |

![Catálogo de productos habilitados en Punto de venta](imagenes_p2/18_productos_tpv.png)

---

### 5.3. Apertura de sesión en `Shop` y registro de ronda en barra

Desde el tablero de **Punto de venta** se inició una **Nueva sesión** (`POS/00001`) en el terminal `Shop`, se confirmó el control de apertura de efectivo y se registró una venta real en barra compuesta por **`5` unidades de `Cerveza Duff`** y **`3` unidades de `Cerveza Duff 0.0`**:

- `5,00 × Cerveza Duff`: base `5,00 €` + IVA 21% `1,05 €` = **`6,05 €`**
- `3,00 × Cerveza Duff 0.0`: base `4,50 €` + IVA 21% `0,95 €` *(redondeo de `0,945 €`)* = **`5,45 €`**
- **Total del pedido:** **`11,50 €`** (**Base imponible:** `9,50 €` | **Impuestos:** **`2,00 €`**)

![Interfaz táctil del TPV con 5 Cerveza Duff y 3 Cerveza Duff 0.0 totalizando 11,50 €](imagenes_p2/19_sesion_tpv_pedido.png)

---

### 5.4. Validación del pago en Efectivo, ticket corporativo y cierre de sesión

Se pulsó el botón **Pago**, se seleccionó el método **Efectivo** y se pulsó **Validar**. Odoo registró el pedido **`00001-001-0001`** y mostró la pantalla **`Pago exitoso`** junto al recibo simplificado personalizado con el logotipo de **La taberna de Moe**, los datos de contacto (`taverna@demoe.es`), el detalle de líneas, el cambio (`0,00 €`) y el cuadro de desglose fiscal (`21% | Importe 2,00 | Base 9,50 | Total 11,50`):

![Pantalla Pago exitoso y recibo simplificado con el logotipo de La taberna de Moe](imagenes_p2/20_recibo_tpv.png)

Por último, se realizó el cierre ordenado de la sesión **`POS/00001`** declarando el efectivo real en caja (`11,50 €`) y ejecutando el control de cierre (`action_pos_session_closing_control`), verificando que su estado final pasó a **`closed`** con el asiento contable de caja generado sin descuadres.

---

## FASE 6 — Ampliación del caso práctico («Otros módulos interesantes» de la UT03)

Con el núcleo económico-comercial completamente informatizado, **La Taberna de Moe** afronta una nueva fase de crecimiento. El incremento de afluencia ha sometido a un uso intensivo la maquinaria del local —provocando un susto reciente en plena noche de servicio— y, al mismo tiempo, la popularidad de Lurleen Lumpkin abre una oportunidad de diversificación mediante espectáculos en directo. Para dar respuesta a ambas necesidades reales se implantan dos módulos oficiales de la lista *"Otros módulos interesantes"* de la UT03: **Mantenimiento** y **Eventos**.

---

### 6.1. Módulo Mantenimiento (`maintenance`) — Control preventivo y correctivo del equipamiento

> **Necesidad empresarial:** Durante un viernes con el local lleno, el tirador principal de cerveza Duff sufrió una fuga repentina de CO2 que paralizó el servicio durante casi una hora. Además, Moe teme que una avería inesperada en la cámara frigorífica arruine el stock de barriles o que la clásica máquina Jukebox deje de funcionar. Necesita implantar un módulo de mantenimiento que inventaríe los equipos críticos del establecimiento, asigne técnicos y empleados responsables y permita gestionar tanto **averías urgentes (mantenimiento correctivo)** como **revisiones programadas (mantenimiento preventivo)**.

#### Instalación del módulo Mantenimiento (`maintenance`)

Desde **Aplicaciones** se localizó y activó el módulo **Mantenimiento** (`maintenance`):

![Búsqueda e instalación del módulo Mantenimiento](imagenes_p2/21_instalar_mantenimiento.png)

#### Alta de los 3 equipos de la taberna (`maintenance.equipment`)

Se registraron los tres activos técnicos esenciales del local dentro del equipo de *Mantenimiento interno*, asignando responsables técnicos y el empleado habitual de cada máquina:

| Equipo | Modelo | N.º de serie | Ubicación | Técnico / Responsable | Empleado asignado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tirador de Cerveza Duff** | `DuffMaster Pro 3000` | `DUFF-TIR-001` | Barra principal | Administrator | Lurleen Lumpkin |
| **Máquina de Discos Jukebox** | `Wurlitzer Springfield Classic` | `JUKE-SPF-089` | Salón clientes | Waylon Smithers | Lurleen Lumpkin |
| **Cámara Frigorífica de Barriles** | `FrigoBar Industrial 4C` | `FRIG-BAR-012` | Almacén trasero | Administrator | Waylon Smithers |

#### Registro de peticiones de mantenimiento (`maintenance.request`)

Se crearon las dos peticiones de mantenimiento en el tablero Kanban del módulo:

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

![Tablero Kanban de peticiones de mantenimiento correctivo y preventivo](imagenes_p2/22_mantenimiento_taberna.png)

---

### 6.2. Módulo Eventos (`event`) — Conciertos en directo y control de aforo

> **Necesidad empresarial:** Aprovechando que su camarera **Lurleen Lumpkin** es una reconocida cantante de country en Springfield, Moe decide organizar veladas de música en directo para fidelizar a los clientes habituales y atraer nuevo público. Sin embargo, el aforo legal del local está estrictamente limitado a **40 personas**, por lo que necesita gestionar tipos de entradas, controlar en tiempo real las plazas restantes y registrar de forma nominal a los asistentes confirmados.

#### Instalación del módulo Eventos (`event`)

Desde **Aplicaciones** se buscó e instaló el módulo oficial **Eventos** (`event`):

![Búsqueda e instalación del módulo Eventos](imagenes_p2/23_instalar_eventos.png)

#### Configuración del concierto, entradas y registro de asistentes

En **Eventos** se creó el evento **`Noche de Música Country con Lurleen Lumpkin`** (`event.event`) con horario en zona `Europe/Madrid`, **aforo limitado a `40` personas** (`seats_limited = True`, `seats_max = 40`) y dos categorías de entradas configuradas (`event.event.ticket`):

| Tipo de entrada | Cupo máximo | Inscritos | Asientos restantes |
| :--- | :---: | :---: | :---: |
| **Entrada General (incluye 1ª Cerveza Duff)** | `30` | `1` | `29` |
| **Entrada VIP Primera Fila** | `10` | `1` | `9` |
| **Total del evento** | **`40`** | **`2`** | **`38`** |

A continuación se registraron y confirmaron (`state = open`, etiqueta **`Inscrito`**) los dos primeros asistentes en `event.registration`:

- **Barney Gumble** (`barney.gumble@springfield.es`) → `Entrada General (incluye 1ª Cerveza Duff)`.
- **Homer Simpson** (`homer.simpson@springfield.es`, `+34 600 742 742`) → `Entrada VIP Primera Fila`.

En la vista de asistentes del evento se verifican conjuntamente la ruta del evento (`Eventos / Noche de Música Country con Lurleen Lumpkin / Asistentes`), ambos inscritos confirmados y el descuento automático de plazas disponibles sobre el aforo total de 40 personas:

![Asistentes registrados en el evento Noche de Música Country con Lurleen Lumpkin](imagenes_p2/24_eventos_taberna.png)

---

## Conclusiones y matriz de verificación final

La implantación escalonada de Odoo 17 sobre la base de datos limpia `taberna_moe` demuestra cómo un ERP modular permite digitalizar de forma progresiva todas las áreas de una pyme —desde la contabilidad y los recursos humanos hasta la cadena de suministro, las ventas, el punto de venta físico, el mantenimiento de activos y la organización de eventos— manteniendo en todo momento un único modelo de datos integrado.

| Fase | Módulos activados | Documentos y registros verificados en `taberna_moe` | Evidencias (`1920×1080`) |
| :--- | :--- | :--- | :--- |
| **Fase 1** | `account`, `mail`, `l10n_es` | BD `taberna_moe`, empresa `La taberna de Moe`, `España - PyMEs (2008)`, `INV/2026/00001` (`605,00 €`, pendiente), `FACTU/2026/12/0001` (`363,00 €`, `PAGADA`) | `01`–`07` |
| **Fase 2** | `hr` | Departamentos `Administración` y `Ventas`; empleados `Lurleen Lumpkin` y `Waylon Smithers` (usuario `smithers@demoe.es`) | `08`–`10` |
| **Fase 3** | `purchase` | Producto `Cerveza Duff 0.0`; SdP `P00001` (`17,50 €` base / `21,18 €` total) confirmada a Pedido de compra | `11`–`13` |
| **Fase 4** | `sale_management` | Presupuesto y Pedido `S00001` (`30 días`, `22,00 €` base / `26,62 €` total); factura generada y publicada `INV/2026/00002` | `14`–`16` |
| **Fase 5** | `point_of_sale` (`stock`) | Productos en TPV (`1,21 €` y `1,82 €` PVP); sesión `POS/00001` (`5× Duff` + `3× Duff 0.0` = `11,50 €`, IVA `2,00 €`), recibo con logo y cierre contable (`closed`) | `17`–`20` |
| **Fase 6** | `maintenance`, `event` | 3 equipos + 2 peticiones de mantenimiento (correctiva `En proceso` y preventiva `Nueva solicitud`); evento de aforo `40` con 2 tipos de entrada y 2 asistentes inscritos (`Homer Simpson` y `Barney Gumble`) | `21`–`24` |
