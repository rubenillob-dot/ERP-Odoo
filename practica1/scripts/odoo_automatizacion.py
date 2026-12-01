import re
from pathlib import Path
from playwright.sync_api import sync_playwright

ODOO_URL = "http://10.1.2.190:8069"
OUT_DIR = Path(r"C:\Users\alumno\practica1\imagenes_p1")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            locale="es-ES",
            accept_downloads=True,
        )
        page = context.new_page()
        page.set_default_timeout(45000)

        print(f"[1] Abriendo {ODOO_URL} ...")
        page.goto(ODOO_URL, wait_until="domcontentloaded")
        page.wait_for_timeout(1500)
        print(f"    URL actual: {page.url}")

        # Paso 1: Asistente de creacion o gestor de bases de datos
        if "/web/database/selector" in page.url and page.locator('input[name="name"]').is_visible():
            print("[1] Detectado asistente inicial de creacion de BD. Rellenando formulario...")
            page.fill('input[name="name"]', "test")
            page.fill('input[name="login"]', "admin")
            page.fill('input[name="password"]', "admin")
            phone = page.locator('input[name="phone"]')
            if phone.count() > 0:
                phone.fill("")
            lang = page.locator('select[name="lang"]')
            if lang.count() > 0:
                lang.select_option("es_ES")
            country = page.locator('select[name="country_code"]')
            if country.count() > 0:
                country.select_option("es")
            demo = page.locator('input[name="demo"]')
            if demo.count() > 0 and not demo.is_checked():
                demo.check()
            page.wait_for_timeout(500)
            page.screenshot(path=str(OUT_DIR / "01_crear_bd.png"))
            print("    Guardada imagenes_p1/01_crear_bd.png")
            page.click('button[type="submit"]')
            page.wait_for_selector(".o_main_navbar, .o_navbar", timeout=180000)
        else:
            print("[1] La BD 'test' ya existe (redirigido a login). Abriendo /web/database/manager ...")
            page.goto(f"{ODOO_URL}/web/database/manager", wait_until="domcontentloaded")
            page.wait_for_selector(".o_database_list", timeout=20000)
            page.wait_for_timeout(1000)
            page.screenshot(path=str(OUT_DIR / "01_crear_bd.png"))
            print("    Guardada imagenes_p1/01_crear_bd.png")
            page.goto(f"{ODOO_URL}/web/login", wait_until="domcontentloaded")
            page.wait_for_selector('input[name="login"]', timeout=20000)

        # Paso 2: Inicio de sesion con admin / admin
        if "/web/login" in page.url:
            print("[2] Iniciando sesion como admin / admin ...")
            page.fill('input[name="login"]', "admin")
            page.fill('input[name="password"]', "admin")
            page.click('button[type="submit"]')
            page.wait_for_selector(".o_main_navbar, .o_navbar", timeout=45000)
            page.wait_for_timeout(2000)
            print(f"    Sesion iniciada. URL: {page.url}")

        # Navegar al catalogo de Aplicaciones
        print("[2] Accediendo al catalogo de Aplicaciones ...")
        apps_btn = page.locator('.o_navbar_apps_menu button, button[title="Home Menu"], button[title="Menú de inicio"]').first
        apps_btn.click()
        page.wait_for_timeout(700)

        apps_item = page.locator('a.dropdown-item:has-text("Aplicaciones"), a.dropdown-item:has-text("Apps")').first
        apps_item.click()
        page.wait_for_selector(".o_kanban_record", timeout=45000)
        page.wait_for_timeout(2000)
        page.screenshot(path=str(OUT_DIR / "02_catalogo_apps.png"))
        print("    Guardada imagenes_p1/02_catalogo_apps.png")

        # Paso 3: Comprobar e instalar el modulo Ventas si no esta instalado
        print("[3] Comprobando estado del modulo Ventas ...", flush=True)
        sales_card = None
        for card in page.locator(".o_kanban_record").all():
            txt = card.inner_text()
            first_line = next((l.strip() for l in txt.splitlines() if l.strip()), "")
            if first_line in ("Ventas", "Sales"):
                sales_card = card
                print("    Tarjeta encontrada:", " | ".join(l.strip() for l in txt.splitlines() if l.strip()), flush=True)
                break

        if sales_card is not None:
            activate_btn = sales_card.locator('button[name="button_immediate_install"], button:has-text("Activar"), button:has-text("Activate")')
            if activate_btn.count() > 0 and activate_btn.first.is_visible():
                print("    El modulo Ventas no estaba instalado. Instalando ahora...", flush=True)
                activate_btn.first.click()
                page.wait_for_timeout(8000)
                page.wait_for_selector(".o_main_navbar, .o_navbar", timeout=240000)
                page.wait_for_timeout(4000)
                print("    Modulo Ventas instalado correctamente.", flush=True)
            else:
                print("    El modulo Ventas ya se encuentra instalado.", flush=True)
        else:
            print("    Tarjeta Ventas no encontrada en primera pagina; continuando al menu Ventas.", flush=True)

        # Abrir el modulo Ventas desde el menu principal
        print("[3] Abriendo el modulo Ventas y un pedido de demostracion ...")
        apps_btn = page.locator('.o_navbar_apps_menu button, button[title="Home Menu"], button[title="Menú de inicio"]').first
        apps_btn.click()
        page.wait_for_timeout(800)
        ventas_item = page.locator('a.dropdown-item:has-text("Ventas"), a.dropdown-item:has-text("Sales")').first
        ventas_item.click()
        page.wait_for_selector(".o_data_row", timeout=45000)
        page.wait_for_timeout(1500)

        # Abrir el primer pedido de venta de demostracion
        first_row = page.locator(".o_data_row").first
        order_ref = first_row.inner_text().splitlines()[0].strip()
        print(f"    Abriendo pedido de demostracion: {order_ref}")
        first_row.click()
        page.wait_for_selector(".o_form_view", timeout=45000)
        page.wait_for_timeout(1500)

        m = re.search(r"id=(\d+)", page.url)
        order_id = m.group(1) if m else "1"
        print(f"    URL pedido: {page.url} (order_id={order_id})")

        # 3a) Verificar generacion real de PDF con wkhtmltopdf via endpoint de Odoo
        pdf_url = f"{ODOO_URL}/report/pdf/sale.report_saleorder/{order_id}"
        print(f"    Probando generacion PDF via wkhtmltopdf: {pdf_url}")
        pdf_resp = context.request.get(pdf_url, timeout=90000)
        pdf_bytes = pdf_resp.body()
        ct = pdf_resp.headers.get("content-type", "")
        print(f"    Respuesta PDF: HTTP {pdf_resp.status}, Content-Type={ct}, Bytes={len(pdf_bytes)}, Header={pdf_bytes[:8]!r}")
        assert pdf_resp.status == 200 and pdf_bytes.startswith(b"%PDF"), "Error generando PDF con wkhtmltopdf!"
        pdf_path = OUT_DIR / "presupuesto_demo.pdf"
        pdf_path.write_bytes(pdf_bytes)
        print(f"    PDF real guardado en {pdf_path}")

        # 3b) Pulsar boton Vista previa del pedido para verificar la vista cliente / PDF
        preview_btn = page.locator('button[name="action_preview_sale_order"], button:has-text("Vista previa"), button:has-text("Customer Preview")').first
        if preview_btn.is_visible():
            print("    Pulsando boton 'Vista previa' ...")
            preview_btn.click()
            page.wait_for_selector(".o_portal_wrap, #quote_content, .o_portal_sidebar", timeout=45000)
            page.wait_for_timeout(2000)
            print(f"    URL Vista previa: {page.url}")
            page.screenshot(path=str(OUT_DIR / "03_prueba_pdf.png"))
            print("    Guardada imagenes_p1/03_prueba_pdf.png")
        else:
            print("    Boton Vista previa no visible; guardando formulario del pedido.")
            page.screenshot(path=str(OUT_DIR / "03_prueba_pdf.png"))

        browser.close()
        print("[OK] Automatizacion Odoo 17 finalizada correctamente.")


if __name__ == "__main__":
    main()
