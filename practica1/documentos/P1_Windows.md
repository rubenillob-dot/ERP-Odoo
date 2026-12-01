# UT03. Práctica 1. Instalación de Odoo 17 sobre Ubuntu Server 24 LTS — Parte Cliente (Windows 10 Enterprise LTSC 2019)

| Campo | Valor |
| :--- | :--- |
| **Equipo cliente** | Microsoft Windows 10 Enterprise LTSC (10.0.17763, 64 bits) |
| **Servidor destino** | `10.1.2.190` (`ubuntuserver24lts` — Ubuntu 24.04.5 LTS) |
| **Servicios remotos verificados** | SSH (`22/TCP`), PostgreSQL 16.15 (`5432/TCP`), Odoo 17 (`8069/TCP`) |
| **Herramientas cliente instaladas** | PuTTY `0.85` (64-bit), pgAdmin 4 `v9.19` (64-bit), Python `3.12.10`, Playwright `1.65.2` + Chromium `159` |
| **Carpeta de capturas (`1920×1080`)** | `../imagenes/windows/` |

---

## 1. Comprobación inicial del entorno y conectividad de red

Antes de instalar las herramientas cliente se verificó la arquitectura del sistema operativo (Windows 10 Enterprise LTSC 2019, sin `winget`) y la conectividad TCP frente a los tres servicios expuestos por el servidor Ubuntu `10.1.2.190`:

```powershell
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture
foreach ($port in @(22, 5432, 8069)) {
    $res = Test-NetConnection -ComputerName 10.1.2.190 -Port $port -WarningAction SilentlyContinue
    Write-Host "Port $port : $($res.TcpTestSucceeded)"
}
```

Resultado verificado:

```text
Caption                              Version    OSArchitecture
-------                              -------    --------------
Microsoft Windows 10 Enterprise LTSC 10.0.17763 64 bits

Port 22   : True
Port 5432 : True
Port 8069 : True
```

---

## 2. Descarga e instalación de herramientas oficiales (PuTTY 64-bit, pgAdmin 4 y Python 3)

Al tratarse de Windows 10 Enterprise LTSC 2019 (que no incorpora `winget`), se resolvieron y descargaron directamente los instaladores oficiales mediante `curl.exe` desde sus repositorios oficiales:

| Software | Versión | Enlace oficial utilizado | Ruta de instalación |
| :--- | :--- | :--- | :--- |
| **PuTTY (64-bit)** | `0.85` | `https://the.earth.li/~sgtatham/putty/latest/w64/putty-64bit-0.85-installer.msi` | `%LOCALAPPDATA%\Programs\PuTTY` |
| **pgAdmin 4 (64-bit)** | `9.19` | `https://ftp.postgresql.org/pub/pgadmin/pgadmin4/v9.19/windows/pgadmin4-9.19-x64.exe` | `%LOCALAPPDATA%\Programs\pgAdmin 4` |
| **Python 3 (64-bit)** | `3.12.10` | `https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe` | `%LOCALAPPDATA%\Programs\Python\Python312` |

### 2.1. Comandos de descarga e instalación desatendida

```powershell
New-Item -ItemType Directory -Force -Path "$env:TEMP\installers", "C:\Users\alumno\practica1\imagenes_p1" | Out-Null

# Descargas directas desde enlaces oficiales
curl.exe -fSL -o "$env:TEMP\installers\putty-64bit-0.85-installer.msi" "https://the.earth.li/~sgtatham/putty/latest/w64/putty-64bit-0.85-installer.msi"
curl.exe -fSL -o "$env:TEMP\installers\python-3.12.10-amd64.exe" "https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe"
curl.exe -fSL -o "$env:TEMP\installers\pgadmin4-9.19-x64.exe" "https://ftp.postgresql.org/pub/pgadmin/pgadmin4/v9.19/windows/pgadmin4-9.19-x64.exe"

# Instalación silenciosa de Python 3.12.10 (con adición al PATH de usuario)
Start-Process -FilePath "$env:TEMP\installers\python-3.12.10-amd64.exe" `
    -ArgumentList "/quiet","InstallAllUsers=0","PrependPath=1","Include_test=0" -Wait

# Instalación silenciosa de pgAdmin 4 v9.19 para el usuario actual
Start-Process -FilePath "$env:TEMP\installers\pgadmin4-9.19-x64.exe" `
    -ArgumentList "/CURRENTUSER","/VERYSILENT","/NORESTART" -Wait

# Despliegue per-user del MSI oficial de PuTTY 0.85 (64-bit) sin requerir elevación UAC
$puttyDir = "$env:LOCALAPPDATA\Programs\PuTTY"
Start-Process -FilePath "msiexec.exe" `
    -ArgumentList "/a","`"$env:TEMP\installers\putty-64bit-0.85-installer.msi`"","/qn","TARGETDIR=`"$puttyDir`"" -Wait
Copy-Item "$puttyDir\PFiles\PuTTY\*" "$puttyDir\" -Force -Recurse
Remove-Item "$puttyDir\PFiles", "$puttyDir\putty-64bit-0.85-installer.msi" -Recurse -Force
```

> **Nota técnica (Windows 10 LTSC 2019):** Al ejecutar la instalación de pgAdmin 4 en modo `/CURRENTUSER` sobre LTSC 2019 (que no preinstala `msvcp140.dll` en `System32`), la librería `libpq.dll` (y su dependencia Kerberos `k5sprt64.dll`) requiere las DLL de Visual C++ Runtime (`vcruntime140.dll`, `vcruntime140_1.dll` y `msvcp140.dll`). Se copiaron dichas bibliotecas en `%LOCALAPPDATA%\Programs\pgAdmin 4\runtime\` y `%LOCALAPPDATA%\Programs\pgAdmin 4\python\`, quedando `psycopg` y `pgAdmin 4 v9.19` 100 % operativos.

### 2.2. Instalación de Playwright y navegador Chromium

```powershell
python --version
python -m pip install --upgrade pip playwright
python -m playwright install chromium
```

Versiones instaladas y verificadas:
- `Python 3.12.10`
- `pip 26.3`
- `playwright 1.65.2`
- `Chrome for Testing 159.0.8154.6 (playwright chromium v1255)`

---

## 3. Verificación de conexión SSH desde CMD y acceso con PuTTY

### 3.1. Comprobación desde CMD (`OpenSSH_for_Windows_7.7p1`)

Se verificó la huella pública Ed25519 del servidor (`SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk`) y se estableció una sesión interactiva real desde `cmd.exe` ejecutando `ssh alumno@10.1.2.190` con la contraseña `alumno`. La transcripción completa se ha guardado en `evidencia_ssh_cmd.txt`:

```text
Microsoft Windows [Versión 10.0.17763.316]
(c) 2018 Microsoft Corporation. Todos los derechos reservados.

C:\Users\alumno\practica1>ssh alumno@10.1.2.190
alumno@10.1.2.190's password:
Welcome to Ubuntu 24.04.5 LTS (GNU/Linux 6.8.0-151-generic x86_64)

 System information as of mar 01 dic 2026 17:13:58 UTC

  System load:             0.03
  Usage of /:              17.4% of 53.01GB
  Memory usage:            16%
  Swap usage:              0%
  Processes:               163
  Users logged in:         1
  IPv4 address for enp0s3: 10.0.2.15

alumno@ubuntuserver24lts:~$ whoami && hostname && lsb_release -ds && ip -4 -br addr && systemctl is-active odoo postgresql && wkhtmltopdf --version
alumno
ubuntuserver24lts
Ubuntu 24.04.5 LTS
lo               UNKNOWN        127.0.0.1/8
enp0s3           UP             10.0.2.15/24 metric 100
enp0s8           UP             10.1.2.190/16 metric 100
active
active
wkhtmltopdf 0.12.6.1 (with patched qt)
alumno@ubuntuserver24lts:~$ exit
logout
Connection to 10.1.2.190 closed.
```

Con esto quedan comprobados en el servidor:
- Sistema operativo: **Ubuntu 24.04.5 LTS** (`ubuntuserver24lts`).
- Interfaz de red de laboratorio: `enp0s8` con dirección `10.1.2.190/16`.
- Servicios activos (`systemctl is-active`): `odoo` (`active`) y `postgresql` (`active`).
- Generador de informes PDF instalado: `wkhtmltopdf 0.12.6.1 (with patched qt)`.

### 3.2. Acceso y sesión guardada en PuTTY (64-bit)

Además de instalar la suite completa de PuTTY `0.85` (añadida al `PATH` y con acceso directo en el Menú Inicio), se comprobó la conexión con `plink.exe` y se dejó preconfigurada la sesión guardada **`Odoo17-Ubuntu`** en el Registro de Windows (`HKCU\Software\SimonTatham\PuTTY\Sessions\Odoo17-Ubuntu`):

| Parámetro en PuTTY | Valor configurado |
| :--- | :--- |
| **Saved Session** | `Odoo17-Ubuntu` |
| **Host Name (or IP address)** | `alumno@10.1.2.190` |
| **Port** | `22` |
| **Connection type** | `SSH` |
| **Auto-login username** | `alumno` (contraseña: `alumno`) |
| **Huella del servidor (Ed25519)** | `SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk` |

Pasos para abrir la sesión gráfica desde PuTTY:
1. Ejecutar **PuTTY** desde el Menú Inicio o ejecutar `putty.exe -load Odoo17-Ubuntu`.
2. En la categoría **Session**, seleccionar `Odoo17-Ubuntu` y pulsar **Load** (o introducir manualmente `10.1.2.190`, puerto `22` y protocolo `SSH`).
3. Pulsar **Open**, aceptar la alerta de clave de host la primera vez (**Accept**) e iniciar sesión con `alumno` / `alumno`.

Verificación por línea de comandos con el motor de PuTTY (`plink.exe`):

```powershell
plink.exe -ssh -batch -hostkey "SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk" -pw alumno alumno@10.1.2.190 "whoami && hostname && lsb_release -ds && systemctl is-active odoo postgresql"
```

---

## 4. Verificación y automatización de Odoo 17 con Python + Playwright

Se creó y ejecutó el script `odoo_automatizacion.py` en Python + Playwright con resolución fija de `1920×1080` (`viewport={"width": 1920, "height": 1080}`, `locale="es-ES"`) contra `http://10.1.2.190:8069`:

```powershell
python odoo_automatizacion.py
```

### 4.1. Gestor / creación de la base de datos `test`

Al abrir `http://10.1.2.190:8069`, el servidor redirigió automáticamente a `/web/login` debido a que la base de datos **`test`** ya se encontraba creada y operativa. Siguiendo el procedimiento establecido, el script accedió a `http://10.1.2.190:8069/web/database/manager` para verificar y capturar la existencia de la base de datos `test`:

![Gestor de bases de datos Odoo 17 mostrando la BD test](../imagenes/windows/01_crear_bd.png)

*(Nota: el script `odoo_automatizacion.py` contempla igualmente el flujo completo del asistente inicial `/web/database/selector` con Database Name `test`, Email `admin`, Password `admin`, Phone Number vacío, Language `es_ES`, Country `es` y Demo Data marcado en caso de ejecutarse frente a una instancia recién desplegada).*

### 4.2. Inicio de sesión y catálogo de Aplicaciones

A continuación se inició sesión en `/web/login` con las credenciales `admin` / `admin` y se accedió al catálogo de **Aplicaciones**, confirmando que la interfaz web responde correctamente en español y que el módulo **Ventas** (*De presupuestos a facturas*) ya se encuentra activado:

![Catálogo de Aplicaciones de Odoo 17](../imagenes/windows/02_catalogo_apps.png)

### 4.3. Comprobación del módulo Ventas y prueba de `wkhtmltopdf` (Vista previa y PDF)

Desde el módulo **Ventas** se abrió el pedido de venta de demostración **`S00007`** (*Gemini Furniture, Soham Palmer*, importe total `$ 1.961,90`, `order_id=7`) y se realizaron dos comprobaciones complementarias:

1. **Generación directa de informe PDF con `wkhtmltopdf`:** petición autenticada al endpoint de Odoo `http://10.1.2.190:8069/report/pdf/sale.report_saleorder/7`:
   - Código HTTP: `200 OK`
   - `Content-Type`: `application/pdf`
   - Tamaño generado: `518.902 bytes` (guardado como evidencia en `presupuesto_demo.pdf`)
   - Cabecera y metadatos verificados: `%PDF-1.7`, `/Producer (Odoo)`, `/Creator (Odoo)` — confirmando el funcionamiento correcto de `wkhtmltopdf 0.12.6.1 (with patched qt)`.
2. **Vista previa del portal de clientes:** pulsación del botón **Vista previa** del pedido `S00007` (`/my/orders/7`), mostrando el desglose completo de productos, impuestos, totales y el documento PDF adjunto:

![Vista previa y prueba de informe PDF en Ventas de Odoo 17](../imagenes/windows/03_prueba_pdf.png)

---

## 5. Configuración y verificación de conexiones remotas en pgAdmin 4 v9.19

Se inicializó la base de datos local de configuración de pgAdmin 4 en modo escritorio (`%APPDATA%\pgAdmin\pgadmin4.db`) y se registraron de forma persistente las dos conexiones remotas hacia el servidor PostgreSQL `16.15` de Ubuntu (`10.1.2.190:5432`, Maintenance database `postgres`), verificables tanto desde la interfaz gráfica de pgAdmin 4 como mediante el archivo de definición cargado con `setup.py load-servers`:

| Parámetro | Conexión 1 (Administrador) | Conexión 2 (Aplicación Odoo) |
| :--- | :--- | :--- |
| **Nombre en pgAdmin 4** | `Odoo17 Ubuntu (postgres)` | `Odoo17 Ubuntu (odoo)` |
| **Server Group** | `Servers` | `Servers` |
| **Host name/address** | `10.1.2.190` | `10.1.2.190` |
| **Port** | `5432` | `5432` |
| **Maintenance database** | `postgres` | `postgres` |
| **Username** | `postgres` | `odoo` |
| **Password** | `postgres` | `odoo` |
| **SSL mode** | `prefer` | `prefer` |

### 5.1. Conexión 1: usuario `postgres` (despliegue de BD `test` y tablas)

Se estableció conexión con el perfil **`Odoo17 Ubuntu (postgres)`** y se desplegó en el *Object Explorer* la ruta `Databases (2) -> test -> Schemas (1) -> public -> Tables (364)`, visualizando las **364 tablas** del esquema `public` de Odoo (cuyo propietario es el rol `odoo`, tales como `account_account`, `account_journal`, `res_partner`, `sale_order`, etc.):

![pgAdmin 4 conectado como postgres mostrando las 364 tablas de la base de datos test](../imagenes/windows/04_pgadmin_postgres.png)

### 5.2. Conexión 2: usuario `odoo`

Se estableció conexión con el perfil **`Odoo17 Ubuntu (odoo)`** contra `10.1.2.190:5432` (Maintenance database `postgres`), verificando el acceso remoto del rol `odoo`, la presencia de ambos servidores configurados bajo `Servers (2)` y el listado de bases de datos (`postgres` propiedad de `postgres` y `test` propiedad de `odoo`):

![pgAdmin 4 conectado como usuario odoo mostrando las bases de datos remotas](../imagenes/windows/05_pgadmin_odoo.png)

---

## 6. Resumen de entregables generados

- **Informe técnico:** `P1_Windows.md`
- **Script de automatización Odoo 17:** [`../scripts/odoo_automatizacion.py`](../scripts/odoo_automatizacion.py)
- **Evidencia de consola SSH (CMD):** [`../evidencias/evidencia_ssh_cmd.txt`](../evidencias/evidencia_ssh_cmd.txt)
- **Evidencia PDF generada por `wkhtmltopdf`:** [`../evidencias/presupuesto_demo.pdf`](../evidencias/presupuesto_demo.pdf) (`518.902 bytes`)
- **Capturas PNG reales (`1920×1080`) en `../imagenes/windows/`:**
  - `../imagenes/windows/01_crear_bd.png` (`1920×1080`)
  - `../imagenes/windows/02_catalogo_apps.png` (`1920×1080`)
  - `../imagenes/windows/03_prueba_pdf.png` (`1920×1080`)
  - `../imagenes/windows/04_pgadmin_postgres.png` (`1920×1080`)
  - `../imagenes/windows/05_pgadmin_odoo.png` (`1920×1080`)
