import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def convert_svg_to_png(svg_path: str, png_path: str, width: int = 1080, height: int = 1350):
    svg_file = Path(svg_path).resolve()
    if not svg_file.exists():
        raise FileNotFoundError(f"SVG file not found: {svg_file}")
    
    png_file = Path(png_path).resolve()
    svg_content = svg_file.read_text(encoding="utf-8")

    html_content = f"""<!DOCTYPE html>
<html>
<head>
<style>
  html, body {{
    margin: 0;
    padding: 0;
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    background: transparent;
  }}
  svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}
</style>
</head>
<body>
{svg_content}
</body>
</html>"""

    print(f"Converting SVG to PNG: {svg_file.name} -> {png_file.name}")
    print(f"Target viewport: {width}x{height}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": width, "height": height})
        page.set_content(html_content, wait_until="networkidle")
        page.wait_for_timeout(1000)
        page.screenshot(path=str(png_file), clip={"x": 0, "y": 0, "width": width, "height": height})
        browser.close()

    print(f"Successfully converted SVG to PNG: {png_file}")
    print(f"Output file size: {png_file.stat().st_size} bytes")

if __name__ == "__main__":
    input_file = sys.argv[1] if len(sys.argv) > 1 else "2026-07-24-fresadoras-com.svg"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "2026-07-24-fresadoras-com.png"
    convert_svg_to_png(input_file, output_file)
