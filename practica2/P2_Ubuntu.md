# UT03. Práctica 2. Implantación de Odoo 17 en la empresa

## Apartado 3. Copia de seguridad en Odoo (Sección 8 de la teoría)

- **Equipo:** `ubuntuserver24lts` (Ubuntu Server 24.04 LTS)
- **Dirección IP:** `10.1.2.190`
- **Usuario de administración:** `alumno`
- **Base de datos Odoo respaldada:** `taberna_moe` (propietario `odoo`)
- **Directorio de copias de seguridad:** `~/practica2/backups`

---

### 1. Elementos que integran una copia de seguridad o migración de Odoo

Para garantizar una copia de seguridad completa (o una migración íntegra a otro servidor) de una instancia de Odoo 17 sin pérdida de datos ni adjuntos, es necesario respaldar de forma conjunta los siguientes componentes:

1. **Base de datos PostgreSQL (`taberna_moe`):** contiene toda la estructura relacional, registros de negocio (clientes, productos, pedidos, facturas, usuarios, permisos) y el estado de los módulos instalados. Se exporta mediante un volcado lógico SQL con `pg_dump`.
2. **Almacén de archivos adjuntos (*filestore*):** ubicado en `/home/odoo/.local/share/Odoo/filestore/taberna_moe`. Odoo almacena aquí los ficheros binarios (imágenes de productos, avatares, documentos PDF, adjuntos `ir.attachment`) referenciados por hash desde la base de datos. Sin el *filestore*, las imágenes y adjuntos quedarían rotos tras restaurar la BD.
3. **Directorio de sesiones:** ubicado en `/home/odoo/.local/share/Odoo/sessions`, donde se guardan las sesiones activas de los usuarios.
4. **Fichero de configuración de Odoo:** `/home/odoo/conf/odoo-server.conf`, que define parámetros críticos como `addons_path`, credenciales de conexión a PostgreSQL (`db_host`, `db_port`, `db_user`, `db_password`) y el hash de la contraseña maestra (`admin_passwd`).
5. **Módulos personalizados (*custom addons*):** en esta instancia se comprobó `/home/odoo/conf/odoo-server.conf` (`addons_path = /home/odoo/odoo/odoo/addons,/home/odoo/odoo/addons`) y el directorio `/home/odoo/.local/share/Odoo/addons` (solo contiene la carpeta vacía `17.0`, sin módulos de terceros adicionales). No obstante, se incluye `/home/odoo/.local/share/Odoo/addons` en el empaquetado para preservar la estructura completa del directorio de datos de Odoo.
6. *(Opcional en migración completa de servidor)* La definición del servicio `systemd` (`/etc/systemd/system/odoo.service`) para reproducir exactamente los argumentos de arranque.

---

### 2. Comprobación previa de servicios y bases de datos

Antes de realizar la copia de seguridad se verifica que los servicios `postgresql` y `odoo` estén activos y que la base de datos `taberna_moe` exista en el clúster de PostgreSQL.

#### Comandos ejecutados

```bash
sudo systemctl status postgresql --no-pager -l
sudo systemctl status odoo --no-pager -l
sudo -u postgres psql -l
```

#### Salidas reales obtenidas

Estado del servicio `postgresql`:

```text
● postgresql.service - PostgreSQL RDBMS
     Loaded: loaded (/usr/lib/systemd/system/postgresql.service; enabled; preset: enabled)
     Active: active (exited) since Tue 2026-12-01 18:35:52 UTC; 36min ago
   Main PID: 881 (code=exited, status=0/SUCCESS)
        CPU: 538us

dic 01 18:35:52 ubuntuserver24lts systemd[1]: Starting postgresql.service - PostgreSQL RDBMS...
dic 01 18:35:52 ubuntuserver24lts systemd[1]: Finished postgresql.service - PostgreSQL RDBMS.
```

Estado del servicio `odoo`:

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

Listado de bases de datos (`sudo -u postgres psql -l`):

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

Se confirma que `taberna_moe` existe, usa codificación `UTF8` y pertenece al rol `odoo`.

---

### 3. ¿Por qué no debe detenerse `postgresql` durante `pg_dump`?

`pg_dump` realiza una **copia de seguridad lógica** actuando como un **cliente SQL** que se conecta al servidor PostgreSQL (a través del socket local Unix o por TCP/IP). Por este motivo:

1. **Requiere el motor levantado:** si el servicio `postgresql` está detenido, `pg_dump` no puede establecer conexión con el demonio ni consultar el catálogo del sistema y falla inmediatamente (`could not connect to server`).
2. **Garantiza consistencia en caliente (MVCC):** gracias al control de concurrencia multiversión (MVCC) de PostgreSQL, `pg_dump` abre una única transacción en modo `REPEATABLE READ` (instantánea consistente), generando un volcado coherente de todas las tablas aunque existan otras sesiones consultando o escribiendo al mismo tiempo, sin necesidad de bloquear la operación normal del servidor.
3. **Diferencia con las copias físicas:** únicamente sería obligatorio detener `postgresql` si se copiaran en frío los ficheros binarios de datos (`/var/lib/postgresql/...`) a nivel de sistema de ficheros, ya que copiarlos en caliente sin protocolos WAL/PITR provocaría corrupción. Con `pg_dump`, en cambio, `postgresql` debe permanecer siempre **activo**.

> **Nota de buenas prácticas en producción:** aunque `postgresql` debe seguir activo, en entornos con alto volumen de escritura concurrente puede pausarse temporalmente el servicio `odoo` durante el backup si se desea evitar cualquier desincronización puntual entre la base de datos y los archivos recién subidos al `filestore`.

---

### 4. Ejecución de la copia de seguridad completa

#### 4.1. Creación del directorio de destino y volcado de la base de datos

```bash
mkdir -p ~/practica2/backups
sudo -u odoo pg_dump -U odoo taberna_moe > ~/practica2/backups/taberna_moe_backup.sql
```

- **Resultado:** el comando finalizó con código de salida `0` sin errores. Funcionó directamente con el usuario `odoo` porque `/etc/postgresql/16/main/pg_hba.conf` tiene habilitada la regla `local all all peer` para conexiones por socket Unix y `odoo` es el propietario de `taberna_moe`.
- *(Nota: si en otro entorno fallase por autenticación `peer`/`ident`, se recurriría al superusuario `postgres` mediante `sudo -u postgres pg_dump taberna_moe > ~/practica2/backups/taberna_moe_backup.sql`.)*

#### 4.2. Copia comprimida de configuración y datos de Odoo

```bash
sudo tar -czf ~/practica2/backups/odoo_config_y_datos.tar.gz \
  /home/odoo/conf/odoo-server.conf \
  /home/odoo/.local/share/Odoo/filestore/taberna_moe \
  /home/odoo/.local/share/Odoo/sessions \
  /home/odoo/.local/share/Odoo/addons

sudo chown alumno:alumno ~/practica2/backups/odoo_config_y_datos.tar.gz
```

Salida obtenida de `tar`:

```text
tar: Removing leading `/' from member names
tar: Removing leading `/' from hard link targets
```

*(El aviso de `tar` es informativo y normal: elimina la barra inicial `/` para almacenar rutas relativas de forma segura y evitar sobrescrituras accidentales al descomprimir.)*

---

### 5. Verificación de la copia de seguridad

#### Comandos ejecutados

```bash
ls -lh ~/practica2/backups/
head -n 20 ~/practica2/backups/taberna_moe_backup.sql
tail -n 10 ~/practica2/backups/taberna_moe_backup.sql
```

#### Salidas reales obtenidas

Tamaño y permisos de los archivos generados (`ls -lh ~/practica2/backups/`):

```text
total 26M
-rw-r--r-- 1 alumno alumno 3,6M dic  1 19:12 odoo_config_y_datos.tar.gz
-rw-rw-r-- 1 alumno alumno  22M dic  1 19:12 taberna_moe_backup.sql
```

Cabecera del volcado SQL (`head -n 20 ~/practica2/backups/taberna_moe_backup.sql`):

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

Cierre del volcado SQL (`tail -n 10 ~/practica2/backups/taberna_moe_backup.sql`):

```sql
REVOKE USAGE ON SCHEMA public FROM PUBLIC;
GRANT ALL ON SCHEMA public TO PUBLIC;


--
-- PostgreSQL database dump complete
--

\unrestrict l1gvyzstT8hWDLx7LQFgFeZgi2o14Ojd8gd3kyZPHcSi2QmPIqRLc1Yde7x4GM6
```

Comprobaciones adicionales realizadas:

- **Líneas totales en `taberna_moe_backup.sql`:** `144 024` líneas, cerrando correctamente con `-- PostgreSQL database dump complete`.
- **Entradas verificadas en `odoo_config_y_datos.tar.gz` (`tar -tzf`):** `916` elementos, incluyendo `home/odoo/conf/odoo-server.conf`, todo el `filestore/taberna_moe/`, `sessions/` y `addons/`.
- **Servicios activos tras el proceso (`systemctl is-active postgresql odoo`):** `active` y `active`.

#### Captura de consola

![Copia de seguridad de Odoo por consola](imagenes_p2/25_backup_consola.png)

---

### 6. Procedimiento de restauración de la copia de seguridad con `psql`

Para restaurar la copia de seguridad en el mismo servidor (recuperación ante fallos) o en un servidor nuevo (migración), se deben seguir estos pasos con `postgresql` en ejecución:

#### 6.1. Detener el servicio Odoo para evitar conexiones activas a la BD

```bash
sudo systemctl stop odoo
```

#### 6.2. Recrear (o crear) la base de datos vacía perteneciente a `odoo`

Si se va a sobrescribir una base de datos existente:

```bash
sudo -u postgres dropdb --if-exists taberna_moe
sudo -u postgres createdb -O odoo -E UTF8 -T template0 --lc-collate=C --lc-ctype=es_ES.UTF-8 taberna_moe
```

*(En un servidor nuevo, si aún no existiera el rol `odoo`, primero se crearía con `sudo -u postgres createuser -s odoo` o con los privilegios adecuados según la configuración de Odoo.)*

#### 6.3. Restaurar el volcado SQL mediante `psql`

```bash
sudo -u odoo psql -U odoo -d taberna_moe < ~/practica2/backups/taberna_moe_backup.sql
```

*(Alternativamente, ejecutando como superusuario `postgres` si hubiera restricciones de permisos o extensiones: `sudo -u postgres psql -d taberna_moe -f ~/practica2/backups/taberna_moe_backup.sql`.)*

#### 6.4. Restaurar la configuración y los datos de Odoo (`filestore`, `sessions`, `addons`)

```bash
sudo tar -xzf ~/practica2/backups/odoo_config_y_datos.tar.gz -C /
sudo chown -R odoo:odoo /home/odoo/conf /home/odoo/.local/share/Odoo
```

#### 6.5. Arrancar de nuevo Odoo y comprobar el servicio

```bash
sudo systemctl start odoo
sudo systemctl status odoo --no-pager
```

---

### 7. Comando listo para repetir la sesión en Konsole (captura manual opcional)

Si se desea repetir los comandos de forma limpia en una ventana de **Konsole** para obtener una captura manual:

```bash
clear && \
systemctl is-active postgresql odoo && \
sudo -u postgres psql -l && \
mkdir -p ~/practica2/backups && \
sudo -u odoo pg_dump -U odoo taberna_moe > ~/practica2/backups/taberna_moe_backup.sql && \
sudo tar -czf ~/practica2/backups/odoo_config_y_datos.tar.gz /home/odoo/conf/odoo-server.conf /home/odoo/.local/share/Odoo/filestore/taberna_moe /home/odoo/.local/share/Odoo/sessions /home/odoo/.local/share/Odoo/addons && \
sudo chown alumno:alumno ~/practica2/backups/odoo_config_y_datos.tar.gz && \
ls -lh ~/practica2/backups/ && \
head -n 20 ~/practica2/backups/taberna_moe_backup.sql && \
tail -n 10 ~/practica2/backups/taberna_moe_backup.sql
```
