# UT03. Práctica 1. Instalación de Odoo 17 sobre Ubuntu Server 24 LTS

Informe técnico completo del despliegue de **Odoo 17** desde código fuente sobre **Ubuntu Server 24.04.5 LTS**, configuración del servicio con `systemd`, habilitación del acceso remoto a **PostgreSQL 16** y verificación desde un equipo cliente **Windows 10 Enterprise LTSC 2019** mediante SSH/PuTTY, navegador web (prueba de generación de PDF con `wkhtmltopdf`) y **pgAdmin 4**.

## Índice

1. [Preparación e instalación en Ubuntu Server](#1-preparación-e-instalación-en-ubuntu-server)
2. [Servicio systemd y acceso web](#2-servicio-systemd-y-acceso-web)
3. [Configuración remota de PostgreSQL](#3-configuración-remota-de-postgresql)
4. [Acceso desde Windows con SSH/PuTTY, prueba PDF en Odoo y pgAdmin 4](#4-acceso-desde-windows-con-sshputty-prueba-pdf-en-odoo-y-pgadmin-4)
5. [Resumen de evidencias generadas](#5-resumen-de-evidencias-generadas)

---

## Datos del entorno

| Parámetro | Valor |
| :--- | :--- |
| **Servidor** | `ubuntuserver24lts` — Ubuntu 24.04.5 LTS (`x86_64`, kernel `6.8.0-151-generic`) |
| **Interfaz / IP puente** | `enp0s8` — `10.1.2.190/16` |
| **Usuario administrador (servidor)** | `alumno` |
| **Usuario de servicio Odoo** | `odoo` (UID `111`, GID `112`, home `/home/odoo`) |
| **Motor de base de datos** | PostgreSQL 16.15 (`16/main`, puerto `5432/TCP`) |
| **Versión de Odoo** | Odoo `17.0` (puerto HTTP `8069/TCP`) |
| **Generador de informes PDF** | `wkhtmltopdf 0.12.6.1 (with patched qt)` (`/usr/local/bin/wkhtmltopdf`) |
| **Equipo cliente** | Microsoft Windows 10 Enterprise LTSC (`10.0.17763`, 64 bits) |
| **Herramientas cliente** | PuTTY `0.85` (64-bit), pgAdmin 4 `v9.19` (64-bit), Python `3.12.10`, Playwright `1.65.2` + Chromium `159` |
| **Carpeta de capturas** | `imagenes/ubuntu/` y `imagenes/windows/` |

---

## 1. Preparación e instalación en Ubuntu Server

### 1.1. Actualización de repositorios e instalación de paquetes base

Se actualizan los índices de paquetes de APT y se instalan `git`, `python3-pip`, `nano`, `postgresql` y `postgresql-client`. Posteriormente se comprueban las versiones de `git`, `python3` y `pip3`.

#### Comandos ejecutados

```bash
sudo apt-get update
sudo apt-get install -y git python3-pip nano postgresql postgresql-client
git --version
python3 --version
pip3 --version
```

#### Salida real

```text
git version 2.43.0
Python 3.12.3
pip 24.0 from /usr/lib/python3/dist-packages/pip (python 3.12)
```

Verificación de paquetes instalados mediante `dpkg-query`:

```text
git               1:2.43.0-1ubuntu7.4     install ok installed
nano              7.2-2ubuntu0.2          install ok installed
postgresql        16+257build1.1          install ok installed
postgresql-client 16+257build1.1          install ok installed
python3-pip       24.0+dfsg-1ubuntu1.3    install ok installed
```

![Paquetes base y versiones](imagenes/ubuntu/01_paquetes_versiones.png)

### 1.2. Creación del usuario de sistema `odoo`

Se crea el usuario de sistema `odoo` con su grupo homónimo, directorio personal `/home/odoo`, shell `/bin/bash` y contraseña `odoo`.

#### Comandos ejecutados

```bash
sudo adduser --system --home=/home/odoo --group --shell=/bin/bash odoo
echo "odoo:odoo" | sudo chpasswd
id odoo
getent passwd odoo
sudo passwd -S odoo
ls -ld /home/odoo
```

#### Salida real

```text
info: Selecting UID from range 100 to 999 ...
info: Selecting GID from range 100 to 999 ...
info: Adding system user `odoo' (UID 111) ...
info: Adding new group `odoo' (GID 112) ...
info: Adding new user `odoo' (UID 111) with group `odoo' ...
info: Creating home directory `/home/odoo' ...

uid=111(odoo) gid=112(odoo) groups=112(odoo)
odoo:x:111:112::/home/odoo:/bin/bash
odoo P 2026-12-01 -1 -1 -1 -1
drwxr-x--- 2 odoo odoo 4096 dic  1 16:48 /home/odoo
```

![Usuario de sistema odoo](imagenes/ubuntu/02_usuario_odoo.png)

### 1.3. Clonación de Odoo 17 en `/home/odoo/odoo`

Como usuario `odoo`, se clona únicamente la rama `17.0` con profundidad `1` (`--depth 1 --single-branch`) dentro de `/home/odoo/odoo`.

#### Comandos ejecutados

```bash
sudo -u odoo -H bash -c 'cd /home/odoo && git clone https://github.com/Odoo/odoo.git --depth 1 --branch 17.0 --single-branch'
sudo -u odoo git -C /home/odoo/odoo status -sb
sudo -u odoo git -C /home/odoo/odoo log -1 --oneline
sudo -u odoo git -C /home/odoo/odoo remote -v
sudo -u odoo ls -la /home/odoo/odoo
```

#### Salida real

```text
Cloning into 'odoo'...
remote: Enumerating objects: 46161, done.
remote: Counting objects: 100% (46161/46161), done.
Resolving deltas: 100% (14187/14187), done.
Updating files: 100% (40122/40122), done.

## 17.0...origin/17.0
cacee554 (grafted, HEAD -> 17.0, origin/17.0) [FIX] hr_holidays: update date_to to match employee timezone
origin	https://github.com/Odoo/odoo.git (fetch)
origin	https://github.com/Odoo/odoo.git (push)
```

![Clonación de Odoo 17](imagenes/ubuntu/03_clonacion_odoo17.png)

### 1.4. Creación del rol `odoo` en PostgreSQL

Se comprueba primero que el clúster `16/main` esté activo con `pg_lsclusters` (en caso de encontrarse detenido, se iniciaría con `sudo pg_ctlcluster 16 main start`). A continuación, se crea el rol `odoo` con permiso `--createdb` y contraseña `odoo`, y se verifica con `\du`.

#### Comandos ejecutados

```bash
pg_lsclusters
sudo -u postgres createuser --createdb --no-superuser --no-createrole odoo
sudo -u postgres psql -c "ALTER ROLE odoo WITH PASSWORD 'odoo';"
sudo -u postgres psql -c "\du"
```

#### Salida real

```text
Ver Cluster Port Status Owner    Data directory              Log file
16  main    5432 online postgres /var/lib/postgresql/16/main /var/log/postgresql/postgresql-16-main.log

ALTER ROLE
                             List of roles
 Role name |                         Attributes
-----------+------------------------------------------------------------
 odoo      | Create DB
 postgres  | Superuser, Create role, Create DB, Replication, Bypass RLS
```

![Rol odoo en PostgreSQL](imagenes/ubuntu/04_rol_postgresql_odoo.png)

### 1.5. Instalación de dependencias mediante `debinstall.sh`

Como usuario administrador `alumno`, se ejecuta el script oficial incluido en el repositorio clonado de Odoo para instalar todas las dependencias Debian/Python definidas en `debian/control`.

#### Comando ejecutado

```bash
sudo /home/odoo/odoo/setup/debinstall.sh
```

#### Salida real (verificación de dependencias Python clave)

El script finalizó con código de salida `0`, instalando todas las librerías requeridas por Odoo 17:

```text
python3-babel     2.10.3-3build1
python3-jinja2    3.1.2-1ubuntu1.3
python3-lxml      5.2.1-1ubuntu0.2
python3-passlib   1.7.4-4
python3-pil       10.2.0-1ubuntu1.5
python3-psycopg2  2.9.9-1build1
python3-reportlab 4.1.0-4
python3-werkzeug  3.0.1-3ubuntu0.2
```

![Dependencias de Odoo con debinstall.sh](imagenes/ubuntu/05_debinstall_dependencias.png)

### 1.6. Descarga e instalación de `wkhtmltopdf` 0.12.6

Se descarga el paquete `.deb` de `wkhtmltox` `0.12.6.1-3` (`jammy_amd64`) desde los lanzamientos oficiales en GitHub y se instala mediante `apt` junto con las dependencias de fuentes (`xfonts-75dpi`, `xfonts-base`).

#### Comandos ejecutados

```bash
cd ~
wget https://github.com/wkhtmltopdf/packaging/releases/download/0.12.6.1-3/wkhtmltox_0.12.6.1-3.jammy_amd64.deb
sudo apt install -y ./wkhtmltox_0.12.6.1-3.jammy_amd64.deb
which wkhtmltopdf
wkhtmltopdf --version
```

#### Salida real

```text
wkhtmltox_0.12.6.1-3.jammy_amd64.deb 100%[===================>] 16,52M  11,0MB/s  in 1,5s

Se instalarán los siguientes paquetes NUEVOS:
  wkhtmltox xfonts-75dpi xfonts-base
...
Configurando wkhtmltox (1:0.12.6.1-3.jammy) ...

/usr/local/bin/wkhtmltopdf
wkhtmltopdf 0.12.6.1 (with patched qt)
```

![Instalación de wkhtmltopdf](imagenes/ubuntu/06_wkhtmltopdf.png)

### 1.7. Configuración de `/home/odoo/conf/odoo-server.conf`

Se crea el directorio `/home/odoo/conf` y el archivo `/home/odoo/conf/odoo-server.conf` con propietario `odoo:odoo` y permisos `640`.

#### Comandos ejecutados

```bash
sudo mkdir -p /home/odoo/conf
sudo tee /home/odoo/conf/odoo-server.conf > /dev/null <<'EOF'
[options]
addons_path = /home/odoo/odoo/odoo/addons,/home/odoo/odoo/addons
db_host = 127.0.0.1
db_port = 5432
db_user = odoo
db_password = odoo
EOF
sudo chown -R odoo:odoo /home/odoo/conf
sudo chmod 640 /home/odoo/conf/odoo-server.conf
```

#### Contenido y permisos verificados

```text
-rw-r----- 1 odoo odoo 144 dic  1 16:51 /home/odoo/conf/odoo-server.conf

[options]
addons_path = /home/odoo/odoo/odoo/addons,/home/odoo/odoo/addons
db_host = 127.0.0.1
db_port = 5432
db_user = odoo
db_password = odoo
```

![Archivo odoo-server.conf](imagenes/ubuntu/07_odoo_server_conf.png)

---

## 2. Servicio systemd y acceso web

### 2.1. Creación y pruebas del servicio `odoo.service` en `systemd`

Se crea la unidad `/etc/systemd/system/odoo.service` usando la ruta absoluta `/usr/bin/python3` (buena práctica exigida por `systemd`), se recarga la configuración del demonio, se habilita el arranque automático y se prueban las operaciones `status`, `stop`, `start` y `restart`.

#### Contenido de `/etc/systemd/system/odoo.service`

```ini
[Unit]
Description=Odoo 17
Documentation=http://www.odoo.com
After=network.target postgresql.service

[Service]
Type=simple
User=odoo
Group=odoo
ExecStart=/usr/bin/python3 /home/odoo/odoo/odoo-bin -c /home/odoo/conf/odoo-server.conf --logfile /home/odoo/odoo.log --dev=all
KillMode=mixed

[Install]
WantedBy=multi-user.target
```

#### Comandos ejecutados

```bash
sudo systemctl daemon-reload
sudo systemctl enable odoo.service
sudo systemctl start odoo.service
sudo systemctl status odoo.service --no-pager

sudo systemctl stop odoo.service
sudo systemctl status odoo.service --no-pager

sudo systemctl start odoo.service
sudo systemctl status odoo.service --no-pager

sudo systemctl restart odoo.service
sudo systemctl status odoo.service --no-pager
```

#### Salidas reales de las pruebas de servicio

1. **Habilitación y primer arranque (`enable` + `start`):**
   ```text
   Created symlink /etc/systemd/system/multi-user.target.wants/odoo.service → /etc/systemd/system/odoo.service.
   ● odoo.service - Odoo 17
        Loaded: loaded (/etc/systemd/system/odoo.service; enabled; preset: enabled)
        Active: active (running) since Tue 2026-12-01 16:51:55 UTC; 4s ago
      Main PID: 7559 (python3)
   ```
2. **Parada (`stop` + `status`):**
   ```text
   ○ odoo.service - Odoo 17
        Loaded: loaded (/etc/systemd/system/odoo.service; enabled; preset: enabled)
        Active: inactive (dead) since Tue 2026-12-01 16:52:14 UTC; 6ms ago
      Main PID: 7559 (code=exited, status=0/SUCCESS)
   ```
3. **Arranque (`start` + `status`):**
   ```text
   ● odoo.service - Odoo 17
        Loaded: loaded (/etc/systemd/system/odoo.service; enabled; preset: enabled)
        Active: active (running) since Tue 2026-12-01 16:52:14 UTC; 3s ago
      Main PID: 7589 (python3)
   ```
4. **Reinicio (`restart` + `status`):**
   ```text
   ● odoo.service - Odoo 17
        Loaded: loaded (/etc/systemd/system/odoo.service; enabled; preset: enabled)
        Active: active (running) since Tue 2026-12-01 16:52:17 UTC; 3s ago
      Main PID: 7603 (python3)
   ```

#### Registro de arranque en `/home/odoo/odoo.log`

```text
2026-12-01 16:51:56,164 7559 INFO ? odoo: Odoo version 17.0
2026-12-01 16:51:56,164 7559 INFO ? odoo: Using configuration file at /home/odoo/conf/odoo-server.conf
2026-12-01 16:51:56,164 7559 INFO ? odoo: addons paths: ['/home/odoo/odoo/odoo/addons', '/home/odoo/.local/share/Odoo/addons/17.0', '/home/odoo/odoo/addons']
2026-12-01 16:51:56,164 7559 INFO ? odoo: database: odoo@127.0.0.1:5432
2026-12-01 16:51:56,276 7559 INFO ? odoo.addons.base.models.ir_actions_report: Will use the Wkhtmltopdf binary at /usr/local/bin/wkhtmltopdf
2026-12-01 16:51:56,451 7559 WARNING ? odoo.service.server: 'inotify' module not installed. Code autoreload feature is disabled
2026-12-01 16:51:56,452 7559 INFO ? odoo.service.server: HTTP service (werkzeug) running on ubuntuserver24lts:8069
```

![Servicio systemd odoo.service y log](imagenes/ubuntu/08_odoo_systemd_service.png)

### 2.2. Verificación del acceso web a Odoo 17 (`10.1.2.190:8069`)

Se comprueba que Odoo responde correctamente por HTTP en `http://10.1.2.190:8069` y expone el gestor de bases de datos (`/web/database/manager`).

#### Comprobación HTTP con `curl`

```bash
curl -sI http://10.1.2.190:8069/web/database/manager | head -n 8
```

```text
HTTP/1.1 200 OK
Server: Werkzeug/3.0.1 Python/3.12.3
Date: Tue, 01 Dec 2026 16:52:21 GMT
Content-Type: text/html; charset=utf-8
Content-Length: 68630
Set-Cookie: session_id=cd0a5475a46a8d5d047e8469550720c97b47861a; Expires=Wed, 01 Dec 2027 16:52:21 GMT; Max-Age=604800; HttpOnly; Path=/
X-Content-Type-Options: nosniff
Connection: close
```

![Gestor de bases de datos de Odoo 17 en 10.1.2.190:8069](imagenes/ubuntu/10_odoo_web_manager.png)

---

## 3. Configuración remota de PostgreSQL

Se asigna la contraseña `postgres` tanto al usuario del sistema Linux `postgres` como al rol de base de datos `postgres`, se verifica `\du`, se habilita la escucha en todas las interfaces (`listen_addresses = '*'`) en `/etc/postgresql/16/main/postgresql.conf`, se añade la regla `host all all all scram-sha-256` en `/etc/postgresql/16/main/pg_hba.conf` y se reinician `postgresql.service` y `odoo.service`.

### 3.1. Comandos ejecutados

```bash
echo "postgres:postgres" | sudo chpasswd
sudo -u postgres psql -c "ALTER ROLE postgres PASSWORD 'postgres';"
sudo -u postgres psql -c "\du"

sudo sed -i "s/^#listen_addresses = 'localhost'/listen_addresses = '*'/" /etc/postgresql/16/main/postgresql.conf
echo "host all all all scram-sha-256" | sudo tee -a /etc/postgresql/16/main/pg_hba.conf

sudo systemctl restart postgresql.service
sudo systemctl restart odoo.service
```

### 3.2. Verificación de configuración, puertos y conexión TCP remota

- **Línea activa en `/etc/postgresql/16/main/postgresql.conf`:**
  ```text
  60:listen_addresses = '*'		# what IP address(es) to listen on;
  ```
- **Últimas líneas de `/etc/postgresql/16/main/pg_hba.conf`:**
  ```text
  host    replication     all             127.0.0.1/32            scram-sha-256
  host    replication     all             ::1/128                 scram-sha-256
  host all all all scram-sha-256
  ```
- **Puertos en escucha (`sudo ss -tlnp | grep -E '5432|8069'`):**
  ```text
  LISTEN 0      200          0.0.0.0:5432       0.0.0.0:*    users:(("postgres",pid=7657,fd=6))
  LISTEN 0      128          0.0.0.0:8069       0.0.0.0:*    users:(("python3",pid=7699,fd=6))
  LISTEN 0      200             [::]:5432          [::]:*    users:(("postgres",pid=7657,fd=7))
  ```
- **Estado del cortafuegos (`sudo ufw status`):** `Status: inactive`.
- **Prueba de conexión remota contra la IP puente `10.1.2.190:5432`:**
  ```bash
  PGPASSWORD=postgres psql -h 10.1.2.190 -p 5432 -U postgres -d postgres -c "SELECT current_user, inet_server_addr(), inet_server_port(), version();"
  ```
  ```text
   current_user | inet_server_addr | inet_server_port |                                                                 version
  --------------+------------------+------------------+------------------------------------------------------------------------------------------------------------------------------------------
   postgres     | 10.1.2.190       |             5432 | PostgreSQL 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1) on x86_64-pc-linux-gnu, compiled by gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, 64-bit
  (1 row)
  ```

![Acceso remoto PostgreSQL](imagenes/ubuntu/09_postgresql_remoto.png)

---

## 4. Acceso desde Windows con SSH/PuTTY, prueba PDF en Odoo y pgAdmin 4

### 4.1. Comprobación del cliente Windows y conectividad TCP

Desde el equipo cliente (**Microsoft Windows 10 Enterprise LTSC 2019**, 64 bits) se verificó la conectividad TCP hacia los tres puertos expuestos por `10.1.2.190`:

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

### 4.2. Instalación de herramientas cliente (PuTTY, pgAdmin 4, Python 3 y Playwright)

Al tratarse de Windows 10 Enterprise LTSC 2019 (sin `winget`), se descargaron los instaladores oficiales mediante `curl.exe` y se instalaron de forma desatendida para el usuario actual:

| Software | Versión | Enlace oficial utilizado | Ruta de instalación |
| :--- | :--- | :--- | :--- |
| **PuTTY (64-bit)** | `0.85` | `https://the.earth.li/~sgtatham/putty/latest/w64/putty-64bit-0.85-installer.msi` | `%LOCALAPPDATA%\Programs\PuTTY` |
| **pgAdmin 4 (64-bit)** | `9.19` | `https://ftp.postgresql.org/pub/pgadmin/pgadmin4/v9.19/windows/pgadmin4-9.19-x64.exe` | `%LOCALAPPDATA%\Programs\pgAdmin 4` |
| **Python 3 (64-bit)** | `3.12.10` | `https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe` | `%LOCALAPPDATA%\Programs\Python\Python312` |

```powershell
New-Item -ItemType Directory -Force -Path "$env:TEMP\installers", "C:\Users\alumno\practica1\imagenes_p1" | Out-Null

# Descargas directas desde enlaces oficiales
curl.exe -fSL -o "$env:TEMP\installers\putty-64bit-0.85-installer.msi" "https://the.earth.li/~sgtatham/putty/latest/w64/putty-64bit-0.85-installer.msi"
curl.exe -fSL -o "$env:TEMP\installers\python-3.12.10-amd64.exe" "https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe"
curl.exe -fSL -o "$env:TEMP\installers\pgadmin4-9.19-x64.exe" "https://ftp.postgresql.org/pub/pgadmin/pgadmin4/v9.19/windows/pgadmin4-9.19-x64.exe"

# Instalación silenciosa de Python 3.12.10 (añadiéndolo al PATH de usuario)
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

# Instalación de Playwright y Chromium para automatización web y capturas
python -m pip install --upgrade pip playwright
python -m playwright install chromium
```

> **Nota técnica (Windows 10 LTSC 2019):** Al ejecutar la instalación de pgAdmin 4 en modo `/CURRENTUSER` sobre LTSC 2019 (que no preinstala `msvcp140.dll` en `System32`), la librería `libpq.dll` (y su dependencia Kerberos `k5sprt64.dll`) requiere las DLL de Visual C++ Runtime (`vcruntime140.dll`, `vcruntime140_1.dll` y `msvcp140.dll`). Se copiaron dichas bibliotecas en `%LOCALAPPDATA%\Programs\pgAdmin 4\runtime\` y `%LOCALAPPDATA%\Programs\pgAdmin 4\python\`, dejando `psycopg` y `pgAdmin 4 v9.19` plenamente operativos.

Versiones verificadas en el entorno de automatización:
- `Python 3.12.10`
- `pip 26.3`
- `playwright 1.65.2`
- `Chrome for Testing 159.0.8154.6 (playwright chromium v1255)`

### 4.3. Acceso SSH desde CMD y sesión guardada en PuTTY

#### Comprobación desde CMD (`OpenSSH_for_Windows_7.7p1`)

Se verificó la huella pública Ed25519 del servidor (`SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk`) y se estableció una sesión interactiva real desde `cmd.exe` ejecutando `ssh alumno@10.1.2.190` con la contraseña `alumno`. La transcripción completa se conserva en `evidencia_ssh_cmd.txt`:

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

#### Acceso y sesión guardada en PuTTY (64-bit)

Se desplegó la suite PuTTY `0.85` (en el `PATH` y Menú Inicio), se comprobó la conexión no interactiva mediante `plink.exe` y se dejó guardada la sesión **`Odoo17-Ubuntu`** en el Registro de Windows (`HKCU\Software\SimonTatham\PuTTY\Sessions\Odoo17-Ubuntu`):

| Parámetro en PuTTY | Valor configurado |
| :--- | :--- |
| **Saved Session** | `Odoo17-Ubuntu` |
| **Host Name (or IP address)** | `alumno@10.1.2.190` |
| **Port** | `22` |
| **Connection type** | `SSH` |
| **Auto-login username** | `alumno` (contraseña: `alumno`) |
| **Huella del servidor (Ed25519)** | `SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk` |

Pasos para abrir la sesión gráfica desde PuTTY:
1. Ejecutar **PuTTY** desde el Menú Inicio o mediante `putty.exe -load Odoo17-Ubuntu`.
2. En la categoría **Session**, seleccionar `Odoo17-Ubuntu` y pulsar **Load** (o introducir `10.1.2.190`, puerto `22`, protocolo `SSH`).
3. Pulsar **Open**, aceptar la clave de host la primera vez (**Accept**) e iniciar sesión con `alumno` / `alumno`.

Verificación por línea de comandos con el motor de PuTTY (`plink.exe`):

```powershell
plink.exe -ssh -batch -hostkey "SHA256:cmYxQlj3cfnhMrvNjPnZdXLNeMdt/DvDHm8ykwmSnfk" -pw alumno alumno@10.1.2.190 "whoami && hostname && lsb_release -ds && systemctl is-active odoo postgresql"
```

### 4.4. Verificación web de Odoo 17 y prueba de informes PDF (`wkhtmltopdf`)

Se ejecutó el script `odoo_automatizacion.py` (Python + Playwright, resolución `1920×1080`, `locale="es-ES"`) contra `http://10.1.2.190:8069`:

```powershell
python odoo_automatizacion.py
```

#### Gestor y verificación de la base de datos `test`

Al abrir `http://10.1.2.190:8069`, el servidor redirigió automáticamente a `/web/login` al encontrarse ya creada y operativa la base de datos **`test`**. El script accedió a `http://10.1.2.190:8069/web/database/manager` para verificar y capturar su estado (contemplando también el flujo de creación inicial con `test`, `admin`/`admin`, idioma `es_ES`, país `es` y datos de demostración):

![Gestor de bases de datos Odoo 17 mostrando la BD test](imagenes/windows/01_crear_bd.png)

#### Inicio de sesión y catálogo de Aplicaciones

Se inició sesión en `/web/login` con `admin` / `admin` y se comprobó el catálogo de **Aplicaciones**, confirmando la interfaz en español y la activación del módulo **Ventas** (*De presupuestos a facturas*):

![Catálogo de Aplicaciones de Odoo 17](imagenes/windows/02_catalogo_apps.png)

#### Prueba de generación de PDF con `wkhtmltopdf` y vista previa en Ventas

Dentro del módulo **Ventas** se abrió el pedido de demostración **`S00007`** (*Gemini Furniture, Soham Palmer*, importe total `$ 1.961,90`, `order_id=7`) y se realizaron dos comprobaciones complementarias:

1. **Generación directa de informe PDF con `wkhtmltopdf`:** petición autenticada a `http://10.1.2.190:8069/report/pdf/sale.report_saleorder/7`:
   - Código HTTP: `200 OK`
   - `Content-Type`: `application/pdf`
   - Tamaño generado: `518.902 bytes` (conservado en `evidencias/presupuesto_demo.pdf`)
   - Cabecera y metadatos verificados: `%PDF-1.7`, `/Producer (Odoo)`, `/Creator (Odoo)`, confirmando el funcionamiento correcto de `wkhtmltopdf 0.12.6.1 (with patched qt)`.
2. **Vista previa del portal de clientes:** apertura de **Vista previa** en el pedido `S00007` (`/my/orders/7`), mostrando el desglose completo de productos, impuestos, totales y el documento PDF renderizado:

![Vista previa y prueba de informe PDF en Ventas de Odoo 17](imagenes/windows/03_prueba_pdf.png)

### 4.5. Conexiones remotas a PostgreSQL 16 desde pgAdmin 4

Se inicializó la base de datos local de configuración de pgAdmin 4 (`%APPDATA%\pgAdmin\pgadmin4.db`) y se registraron de forma persistente (verificables desde la interfaz gráfica y cargadas mediante `setup.py load-servers`) las dos conexiones hacia el servidor PostgreSQL `16.15` en `10.1.2.190:5432`:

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

#### Conexión 1: superusuario `postgres`

Con el perfil **`Odoo17 Ubuntu (postgres)`** se desplegó en el *Object Explorer* la ruta `Databases (2) -> test -> Schemas (1) -> public -> Tables (364)`, visualizando las **364 tablas** del esquema `public` de Odoo (propiedad del rol `odoo`, como `account_account`, `account_journal`, `res_partner` o `sale_order`):

![pgAdmin 4 conectado como postgres mostrando las 364 tablas de la base de datos test](imagenes/windows/04_pgadmin_postgres.png)

#### Conexión 2: usuario `odoo`

Con el perfil **`Odoo17 Ubuntu (odoo)`** se comprobó el acceso remoto del rol `odoo` contra `10.1.2.190:5432` (Maintenance database `postgres`), verificando ambos perfiles bajo `Servers (2)` y el listado de bases de datos (`postgres` propiedad de `postgres` y `test` propiedad de `odoo`):

![pgAdmin 4 conectado como usuario odoo mostrando las bases de datos remotas](imagenes/windows/05_pgadmin_odoo.png)

---

## 5. Resumen de evidencias generadas

- **Informe técnico unificado:** `Practica1_Odoo17.md`
- **Script de automatización Odoo 17:** [`scripts/odoo_automatizacion.py`](scripts/odoo_automatizacion.py)
- **Evidencia de consola SSH (CMD):** [`evidencias/evidencia_ssh_cmd.txt`](evidencias/evidencia_ssh_cmd.txt)
- **Evidencia PDF generada por `wkhtmltopdf`:** [`evidencias/presupuesto_demo.pdf`](evidencias/presupuesto_demo.pdf) (`518.902 bytes`)
- **Capturas verificadas en `imagenes/` (15 archivos PNG):**
  - Servidor Ubuntu Server:
    - `imagenes/ubuntu/01_paquetes_versiones.png`
    - `imagenes/ubuntu/02_usuario_odoo.png`
    - `imagenes/ubuntu/03_clonacion_odoo17.png`
    - `imagenes/ubuntu/04_rol_postgresql_odoo.png`
    - `imagenes/ubuntu/05_debinstall_dependencias.png`
    - `imagenes/ubuntu/06_wkhtmltopdf.png`
    - `imagenes/ubuntu/07_odoo_server_conf.png`
    - `imagenes/ubuntu/08_odoo_systemd_service.png`
    - `imagenes/ubuntu/09_postgresql_remoto.png`
    - `imagenes/ubuntu/10_odoo_web_manager.png`
  - Cliente Windows 10 (`1920×1080`):
    - `imagenes/windows/01_crear_bd.png`
    - `imagenes/windows/02_catalogo_apps.png`
    - `imagenes/windows/03_prueba_pdf.png`
    - `imagenes/windows/04_pgadmin_postgres.png`
    - `imagenes/windows/05_pgadmin_odoo.png`
