import sys
import os
from playwright.sync_api import sync_playwright

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python render_png.py <svg_filename> <png_filename>")
        sys.exit(1)

    svg_filename = sys.argv[1]
    png_filename = sys.argv[2]

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={'width': 1080, 'height': 1350})
            svg_path = os.path.abspath(svg_filename)
            page.goto(f'file:///{svg_path}')
            page.screenshot(path=png_filename)
            browser.close()
        print(f"[OK] PNG renderizado com sucesso: {png_filename}")
    except Exception as e:
        print(f"[Erro] Falha ao renderizar PNG: {e}")
        sys.exit(1)
