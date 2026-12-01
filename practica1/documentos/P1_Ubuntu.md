# UT03. Práctica 1. Instalación de Odoo 17 sobre Ubuntu Server 24 LTS

## Datos del entorno

| Parámetro | Valor |
| --- | --- |
| **Nombre del servidor** | `ubuntuserver24lts` |
| **Sistema operativo** | Ubuntu 24.04.5 LTS (x86_64, kernel `6.8.0-151-generic`) |
| **Interfaz / IP puente** | `enp0s8` — `10.1.2.190/16` |
| **Usuario administrador** | `alumno` |
| **Usuario de servicio Odoo** | `odoo` (UID `111`, GID `112`, home `/home/odoo`) |
| **Motor de base de datos** | PostgreSQL 16.15 (`16/main`, puerto `5432`) |
| **Versión de Odoo** | Odoo `17.0` (puerto HTTP `8069`) |

---

## 1. Actualización de repositorios e instalación de paquetes base

Se actualizan los índices de paquetes de APT y se instalan `git`, `python3-pip`, `nano`, `postgresql` y `postgresql-client`. Posteriormente se comprueban las versiones de `git`, `python3` y `pip3`.

### Comandos ejecutados

```bash
sudo apt-get update
sudo apt-get install -y git python3-pip nano postgresql postgresql-client
git --version
python3 --version
pip3 --version
```

### Salida real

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

![Paquetes base y versiones](../imagenes/ubuntu/01_paquetes_versiones.png)

---

## 2. Creación del usuario de sistema `odoo`

Se crea el usuario de sistema `odoo` con su grupo homónimo, directorio personal `/home/odoo`, shell `/bin/bash` y contraseña `odoo`.

### Comandos ejecutados

```bash
sudo adduser --system --home=/home/odoo --group --shell=/bin/bash odoo
echo "odoo:odoo" | sudo chpasswd
id odoo
getent passwd odoo
sudo passwd -S odoo
ls -ld /home/odoo
```

### Salida real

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

![Usuario de sistema odoo](../imagenes/ubuntu/02_usuario_odoo.png)

---

## 3. Clonación de Odoo 17 en `/home/odoo/odoo`

Como usuario `odoo`, se clona únicamente la rama `17.0` con profundidad `1` (`--depth 1 --single-branch`) dentro de `/home/odoo/odoo`.

### Comandos ejecutados

```bash
sudo -u odoo -H bash -c 'cd /home/odoo && git clone https://github.com/Odoo/odoo.git --depth 1 --branch 17.0 --single-branch'
sudo -u odoo git -C /home/odoo/odoo status -sb
sudo -u odoo git -C /home/odoo/odoo log -1 --oneline
sudo -u odoo git -C /home/odoo/odoo remote -v
sudo -u odoo ls -la /home/odoo/odoo
```

### Salida real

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

![Clonación de Odoo 17](../imagenes/ubuntu/03_clonacion_odoo17.png)

---

## 4. Creación del rol `odoo` en PostgreSQL

Se comprueba primero que el clúster `16/main` esté levantado con `pg_lsclusters` (en caso de no estar activo, se iniciaría con `sudo pg_ctlcluster 16 main start`). A continuación, se crea el rol `odoo` con permiso `--createdb` y contraseña `odoo`, y se verifica con `\du`.

### Comandos ejecutados

```bash
pg_lsclusters
sudo -u postgres createuser --createdb --no-superuser --no-createrole odoo
sudo -u postgres psql -c "ALTER ROLE odoo WITH PASSWORD 'odoo';"
sudo -u postgres psql -c "\du"
```

### Salida real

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

![Rol odoo en PostgreSQL](../imagenes/ubuntu/04_rol_postgresql_odoo.png)

---

## 5. Instalación de dependencias mediante `debinstall.sh`

Como usuario administrador `alumno`, se ejecuta el script oficial incluido en el repositorio clonado de Odoo para instalar todas las dependencias Debian/Python definidas en `debian/control`.

### Comando ejecutado

```bash
sudo /home/odoo/odoo/setup/debinstall.sh
```

### Salida real (resumen y verificación de dependencias Python clave)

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

![Dependencias de Odoo con debinstall.sh](../imagenes/ubuntu/05_debinstall_dependencias.png)

---

## 6. Descarga e instalación de `wkhtmltopdf` 0.12.6

Se descarga el paquete `.deb` de `wkhtmltox` 0.12.6.1-3 (`jammy_amd64`) desde los lanzamientos oficiales en GitHub y se instala mediante `apt` junto con las dependencias de fuentes (`xfonts-75dpi`, `xfonts-base`).

### Comandos ejecutados

```bash
cd ~
wget https://github.com/wkhtmltopdf/packaging/releases/download/0.12.6.1-3/wkhtmltox_0.12.6.1-3.jammy_amd64.deb
sudo apt install -y ./wkhtmltox_0.12.6.1-3.jammy_amd64.deb
which wkhtmltopdf
wkhtmltopdf --version
```

### Salida real

```text
wkhtmltox_0.12.6.1-3.jammy_amd64.deb 100%[===================>] 16,52M  11,0MB/s  in 1,5s

Se instalarán los siguientes paquetes NUEVOS:
  wkhtmltox xfonts-75dpi xfonts-base
...
Configurando wkhtmltox (1:0.12.6.1-3.jammy) ...

/usr/local/bin/wkhtmltopdf
wkhtmltopdf 0.12.6.1 (with patched qt)
```

![Instalación de wkhtmltopdf](../imagenes/ubuntu/06_wkhtmltopdf.png)

---

## 7. Configuración de `/home/odoo/conf/odoo-server.conf`

Se crea el directorio `/home/odoo/conf` y el archivo `/home/odoo/conf/odoo-server.conf` con propietario `odoo:odoo` y permisos `640`.

### Comandos ejecutados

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

### Contenido y permisos verificados

```text
-rw-r----- 1 odoo odoo 144 dic  1 16:51 /home/odoo/conf/odoo-server.conf

[options]
addons_path = /home/odoo/odoo/odoo/addons,/home/odoo/odoo/addons
db_host = 127.0.0.1
db_port = 5432
db_user = odoo
db_password = odoo
```

![Archivo odoo-server.conf](../imagenes/ubuntu/07_odoo_server_conf.png)

---

## 8. Creación y pruebas del servicio `odoo.service` en systemd

Se crea la unidad `/etc/systemd/system/odoo.service` usando la ruta absoluta `/usr/bin/python3` para el binario `python3` (buena práctica exigida por `systemd`), se recarga la configuración del demonio, se habilita el arranque automático y se prueban las operaciones `status`, `stop`, `start` y `restart`.

### Contenido de `/etc/systemd/system/odoo.service`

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

### Comandos ejecutados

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

### Salidas reales de las pruebas de servicio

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

### Registro de arranque en `/home/odoo/odoo.log`

```text
2026-12-01 16:51:56,164 7559 INFO ? odoo: Odoo version 17.0
2026-12-01 16:51:56,164 7559 INFO ? odoo: Using configuration file at /home/odoo/conf/odoo-server.conf
2026-12-01 16:51:56,164 7559 INFO ? odoo: addons paths: ['/home/odoo/odoo/odoo/addons', '/home/odoo/.local/share/Odoo/addons/17.0', '/home/odoo/odoo/addons']
2026-12-01 16:51:56,164 7559 INFO ? odoo: database: odoo@127.0.0.1:5432
2026-12-01 16:51:56,276 7559 INFO ? odoo.addons.base.models.ir_actions_report: Will use the Wkhtmltopdf binary at /usr/local/bin/wkhtmltopdf
2026-12-01 16:51:56,451 7559 WARNING ? odoo.service.server: 'inotify' module not installed. Code autoreload feature is disabled
2026-12-01 16:51:56,452 7559 INFO ? odoo.service.server: HTTP service (werkzeug) running on ubuntuserver24lts:8069
```

![Servicio systemd odoo.service y log](../imagenes/ubuntu/08_odoo_systemd_service.png)

---

## 9. Configuración de PostgreSQL para acceso remoto (`10.1.2.190:5432`)

Se asigna la contraseña `postgres` tanto al usuario del sistema Linux `postgres` como al rol de base de datos `postgres`, se comprueba `\du`, se habilita la escucha en todas las interfaces (`listen_addresses = '*'`) en `/etc/postgresql/16/main/postgresql.conf`, se añade la regla `host all all all scram-sha-256` en `/etc/postgresql/16/main/pg_hba.conf` y se reinicia `postgresql.service`.

### Comandos ejecutados

```bash
echo "postgres:postgres" | sudo chpasswd
sudo -u postgres psql -c "ALTER ROLE postgres PASSWORD 'postgres';"
sudo -u postgres psql -c "\du"

sudo sed -i "s/^#listen_addresses = 'localhost'/listen_addresses = '*'/" /etc/postgresql/16/main/postgresql.conf
echo "host all all all scram-sha-256" | sudo tee -a /etc/postgresql/16/main/pg_hba.conf

sudo systemctl restart postgresql.service
sudo systemctl restart odoo.service
```

### Verificación de configuración, puertos y conexión TCP remota

- Línea activa en `/etc/postgresql/16/main/postgresql.conf`:
  ```text
  60:listen_addresses = '*'		# what IP address(es) to listen on;
  ```
- Últimas líneas de `/etc/postgresql/16/main/pg_hba.conf`:
  ```text
  host    replication     all             127.0.0.1/32            scram-sha-256
  host    replication     all             ::1/128                 scram-sha-256
  host all all all scram-sha-256
  ```
- Puertos en escucha (`sudo ss -tlnp | grep -E '5432|8069'`):
  ```text
  LISTEN 0      200          0.0.0.0:5432       0.0.0.0:*    users:(("postgres",pid=7657,fd=6))
  LISTEN 0      128          0.0.0.0:8069       0.0.0.0:*    users:(("python3",pid=7699,fd=6))
  LISTEN 0      200             [::]:5432          [::]:*    users:(("postgres",pid=7657,fd=7))
  ```
- Estado del cortafuegos (`sudo ufw status`): `Status: inactive`.
- Prueba de conexión remota a través de la IP puente `10.1.2.190:5432`:
  ```bash
  PGPASSWORD=postgres psql -h 10.1.2.190 -p 5432 -U postgres -d postgres -c "SELECT current_user, inet_server_addr(), inet_server_port(), version();"
  ```
  ```text
   current_user | inet_server_addr | inet_server_port |                                                                 version
  --------------+------------------+------------------+------------------------------------------------------------------------------------------------------------------------------------------
   postgres     | 10.1.2.190       |             5432 | PostgreSQL 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1) on x86_64-pc-linux-gnu, compiled by gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, 64-bit
  (1 row)
  ```

![Acceso remoto PostgreSQL](../imagenes/ubuntu/09_postgresql_remoto.png)

---

## 10. Verificación final del servicio web de Odoo 17

Se comprueba que Odoo responde correctamente por HTTP en `http://10.1.2.190:8069` y muestra el gestor de bases de datos (`/web/database/manager`).

### Comprobación HTTP con `curl`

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

![Gestor de bases de datos de Odoo 17 en 10.1.2.190:8069](../imagenes/ubuntu/10_odoo_web_manager.png)

### Notas para la parte cliente (opcional)

Si se realiza posteriormente la conexión desde un equipo cliente en la red puente:

- **Navegador web (Odoo 17):** acceder a `http://10.1.2.190:8069` — `[CAPTURA: Creación de la primera base de datos de Odoo 17 desde el navegador cliente]`
- **pgAdmin / DBeaver (PostgreSQL remoto):** conectar a `10.1.2.190`, puerto `5432`, usuario `postgres` (o `odoo`), contraseña `postgres` (o `odoo`) — `[CAPTURA: Conexión remota al servidor PostgreSQL 16 desde cliente gráfico]`
