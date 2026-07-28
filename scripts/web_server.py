import os
import sys
import json
import urllib.parse
import webbrowser
import importlib
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

# Import post_generator module from current script folder
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
sys.path.insert(0, SCRIPT_DIR)
import post_generator

# Mapping for Grid Reference Columns (A-J -> X 100-1000) and Rows (1-13 -> Y 100-1300)
GRID_COLS = {
    'A': 0, 'B': 100, 'C': 200, 'D': 300, 'E': 400,
    'F': 500, 'G': 600, 'H': 700, 'I': 800, 'J': 900
}
GRID_ROWS = {
    1: 0, 2: 100, 3: 200, 4: 300, 5: 400, 6: 500, 7: 600,
    8: 700, 9: 800, 10: 900, 11: 1000, 12: 1100, 13: 1200
}

VALID_IMG_EXTS = ('.jpg', '.jpeg', '.png', '.webp', '.heic')

def scan_workspace_images():
    """Scans all folders in the workspace for image files."""
    images = []
    ignore_dirs = {'.agents', '.git', 'svg', 'png', 'scripts', '__pycache__', '.gemini'}
    
    for root, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for file in files:
            if file.lower().endswith(VALID_IMG_EXTS):
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, BASE_DIR).replace('\\', '/')
                folder = rel_path.split('/')[0] if '/' in rel_path else 'raiz'
                images.append({
                    "rel_path": rel_path,
                    "filename": file,
                    "folder": folder,
                    "full_path": full_path.replace('\\', '/')
                })
    images.sort(key=lambda x: (x["folder"], x["filename"]))
    return images

class PostAppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        # Trata o favicon para evitar erro no servidor
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        if path in ("/", "/index.html"):
            html_path = os.path.join(SCRIPT_DIR, "web", "index.html")
            if os.path.exists(html_path):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                try:
                    with open(html_path, "rb") as f:
                        self.wfile.write(f.read())
                except (ConnectionAbortedError, ConnectionResetError):
                    pass
                return
            else:
                self.send_error(404, "web/index.html não encontrado.")
                return

        if path == "/api/images":
            images = scan_workspace_images()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            try:
                self.wfile.write(json.dumps({"status": "success", "images": images}, ensure_ascii=False).encode('utf-8'))
            except (ConnectionAbortedError, ConnectionResetError):
                pass
            return

        # Serve requested image/file directly from BASE_DIR with URL unquoting
        decoded_path = urllib.parse.unquote(path).lstrip("/")
        full_file_path = os.path.normpath(os.path.join(BASE_DIR, decoded_path))

        if os.path.isfile(full_file_path):
            ext = os.path.splitext(full_file_path)[1].lower()
            if ext in (".heic", ".heif"):
                try:
                    import io
                    import pillow_heif
                    from PIL import Image
                    pillow_heif.register_heif_opener()
                    with Image.open(full_file_path) as img:
                        img = img.convert("RGB")
                        buf = io.BytesIO()
                        img.save(buf, format="JPEG", quality=85)
                        data = buf.getvalue()
                    self.send_response(200)
                    self.send_header("Content-Type", "image/jpeg")
                    self.end_headers()
                    self.wfile.write(data)
                    return
                except (ConnectionAbortedError, ConnectionResetError):
                    return
                except Exception as e:
                    print(f"[HEIC CONVERT ERR] {e}")

            content_type = "application/octet-stream"
            if ext == ".png":
                content_type = "image/png"
            elif ext in (".jpg", ".jpeg"):
                content_type = "image/jpeg"
            elif ext == ".svg":
                content_type = "image/svg+xml"
            elif ext == ".html":
                content_type = "text/html; charset=utf-8"
            elif ext == ".js":
                content_type = "application/javascript; charset=utf-8"
            elif ext == ".css":
                content_type = "text/css; charset=utf-8"

            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.end_headers()
            try:
                with open(full_file_path, "rb") as f:
                    self.wfile.write(f.read())
            except (ConnectionAbortedError, ConnectionResetError):
                pass
            return
        else:
            self.send_error(404, f"Arquivo não encontrado: {path}")
            return

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        try:
            importlib.reload(post_generator)
        except Exception as e:
            print(f"[RELOAD WARN] {e}")

        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(post_data) if post_data else {}
        except Exception as e:
            self.send_response(400)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": f"Invalid JSON: {e}"}).encode('utf-8'))
            return

        if path == "/api/generate":
            self.handle_generate(data)
        elif path == "/api/regenerate":
            self.handle_regenerate(data)
        elif path == "/api/convert-png":
            self.handle_convert_png(data)
        elif path == "/api/open-in-ide":
            self.handle_open_in_ide(data)
        else:
            self.send_error(404, "Endpoint não encontrado")

    def handle_generate(self, data):
        try:
            image_path = data.get("image_path")
            title = data.get("title", "")
            support_text = data.get("support_text", "")
            layout = data.get("layout", "auto")
            overlay_color = data.get("overlay_color", "auto")
            geo_style = data.get("geo_style", "auto")
            remove_bg = bool(data.get("remove_bg", False))
            text_box_style = data.get("text_box_style", "auto")
            overlay_mode = data.get("overlay_mode", "auto")
            box_fill_mode = data.get("box_fill_mode", "default")
            box_grad_dir = data.get("box_grad_dir", "top-down")
            grid_col_start = data.get("grid_col_start") or data.get("grid_col")
            grid_row_start = data.get("grid_row_start") or data.get("grid_row")
            grid_col_end = data.get("grid_col_end")
            grid_row_end = data.get("grid_row_end")
            pos_x = data.get("pos_x")
            pos_y = data.get("pos_y")
            pos_w = data.get("pos_w")
            pos_h = data.get("pos_h")

            # Resolves Grid Reference if selected
            cols_list = ['A','B','C','D','E','F','G','H','I','J']
            if grid_col_start and grid_row_start and str(grid_col_start).upper() in cols_list and int(grid_row_start) in range(1, 14):
                c_start = str(grid_col_start).upper()
                r_start = int(grid_row_start)
                c_end = str(grid_col_end).upper() if grid_col_end and str(grid_col_end).upper() in cols_list else c_start
                r_end = int(grid_row_end) if grid_row_end and int(grid_row_end) in range(1, 14) else r_start

                idx1 = cols_list.index(c_start)
                idx2 = cols_list.index(c_end)
                min_col, max_col = min(idx1, idx2), max(idx1, idx2)
                min_row, max_row = min(r_start - 1, r_end - 1), max(r_start - 1, r_end - 1)

                col_w = 108.0
                row_h = 1350.0 / 13.0

                pos_x = round(min_col * col_w)
                pos_y = round(min_row * row_h)
                pos_w = round((max_col - min_col + 1) * col_w)
                pos_h = round((max_row - min_row + 1) * row_h)
                layout = f"{pos_x},{pos_y},{pos_w},{pos_h}"
            elif pos_x is not None and pos_y is not None and str(pos_x).strip() != "" and str(pos_y).strip() != "":
                if pos_w and pos_h:
                    layout = f"{pos_x},{pos_y},{pos_w},{pos_h}"
                else:
                    layout = f"{pos_x},{pos_y}"

            if not image_path:
                raise ValueError("Nenhuma imagem selecionada.")

            # Resolve full path if relative
            full_img_path = image_path
            if not os.path.isabs(full_img_path):
                full_img_path = os.path.join(BASE_DIR, image_path).replace('\\', '/')

            result = post_generator.build_post(
                folder_or_image=full_img_path,
                title_top=title,
                support_text=support_text,
                layout=layout,
                overlay_color=overlay_color,
                geo_style=geo_style,
                remove_bg=remove_bg,
                pos_x=pos_x,
                pos_y=pos_y,
                pos_w=pos_w,
                pos_h=pos_h,
                text_box_style=text_box_style,
                overlay_mode=overlay_mode,
                box_fill_mode=box_fill_mode,
                box_grad_dir=box_grad_dir
            )

            # Convert result filepaths to web-accessible relative URIs
            result["svg_url"] = result["svg_filename"].replace('\\', '/')
            result["png_url"] = result["png_filename"].replace('\\', '/')
            result["selected_img_url"] = os.path.relpath(result["selected_img"], BASE_DIR).replace('\\', '/')

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": result}, ensure_ascii=False).encode('utf-8'))
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))

    def handle_regenerate(self, data):
        try:
            new_image_path = data.get("new_image_path")
            title = data.get("title", "")
            support_text = data.get("support_text", "")
            layout = data.get("layout", "auto")
            overlay_color = data.get("overlay_color", "auto")
            geo_style = data.get("geo_style", "auto")
            text_box_style = data.get("text_box_style")
            overlay_mode = data.get("overlay_mode")
            box_fill_mode = data.get("box_fill_mode", "default")
            box_grad_dir = data.get("box_grad_dir", "top-down")
            remove_bg = bool(data.get("remove_bg", False))
            pos_x = data.get("pos_x")
            pos_y = data.get("pos_y")
            pos_w = data.get("pos_w")
            pos_h = data.get("pos_h")

            if not new_image_path:
                raise ValueError("Nenhuma nova imagem informada para regerar.")

            full_img_path = new_image_path
            if not os.path.isabs(full_img_path):
                full_img_path = os.path.join(BASE_DIR, new_image_path).replace('\\', '/')

            result = post_generator.build_post(
                folder_or_image=full_img_path,
                title_top=title,
                support_text=support_text,
                layout=layout,
                overlay_color=overlay_color,
                geo_style=geo_style,
                remove_bg=remove_bg,
                pos_x=pos_x,
                pos_y=pos_y,
                pos_w=pos_w,
                pos_h=pos_h,
                text_box_style=text_box_style,
                overlay_mode=overlay_mode,
                box_fill_mode=box_fill_mode,
                box_grad_dir=box_grad_dir
            )

            result["svg_url"] = result["svg_filename"].replace('\\', '/')
            result["png_url"] = result["png_filename"].replace('\\', '/')
            result["selected_img_url"] = os.path.relpath(result["selected_img"], BASE_DIR).replace('\\', '/')

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": result}, ensure_ascii=False).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))

    def handle_convert_png(self, data):
        try:
            svg_url = data.get("svg_url") or data.get("svg_filename")
            if not svg_url:
                raise ValueError("Nenhum arquivo SVG especificado.")

            # Resolve o caminho absoluto do arquivo SVG
            if os.path.isabs(svg_url):
                svg_path = svg_url
            else:
                svg_path = os.path.join(BASE_DIR, svg_url).replace('\\', '/')

            if not os.path.isfile(svg_path):
                raise ValueError(f"Arquivo SVG não encontrado: {svg_path}")

            # Define o caminho do PNG correspondente
            svg_basename = os.path.basename(svg_path)
            png_basename = os.path.splitext(svg_basename)[0] + ".png"
            png_dir = os.path.join(BASE_DIR, "png").replace('\\', '/')
            os.makedirs(png_dir, exist_ok=True)
            png_path = os.path.join(png_dir, png_basename).replace('\\', '/')

            # Executa a renderização sob demanda via Playwright
            post_generator.render_svg_to_png(svg_path, png_path)

            png_url = f"png/{png_basename}"

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({
                "status": "success",
                "png_url": png_url,
                "png_filename": png_basename
            }, ensure_ascii=False).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))

    def handle_open_in_ide(self, data):
        try:
            svg_path = data.get("svg_filename") or data.get("svg_url")
            if not svg_path:
                raise ValueError("Nenhum arquivo SVG especificado.")
            if not os.path.isabs(svg_path):
                svg_path = os.path.join(BASE_DIR, svg_path).replace('\\', '/')
            if not os.path.isfile(svg_path):
                raise ValueError(f"Arquivo SVG não encontrado: {svg_path}")

            full_path = os.path.abspath(svg_path)
            if sys.platform == "win32":
                os.system(f'code "{full_path}"')
            else:
                subprocess.Popen(["code", full_path])

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "message": f"Abrindo no editor: {full_path}"}).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))

class SingleInstanceServer(ThreadingHTTPServer):
    allow_reuse_address = False

def run_server(port=8000, open_browser=True):
    httpd = None
    while port < 8020:
        try:
            server_address = ('', port)
            httpd = SingleInstanceServer(server_address, PostAppHandler)
            break
        except OSError:
            port += 1

    if not httpd:
        raise RuntimeError("Não foi possível reservar uma porta livre entre 8000 e 8020.")

    url = f"http://localhost:{port}"
    print(f"==================================================")
    print(f" Servidor Web do Gerador de Posts iniciado!")
    print(f" Acesse no navegador: {url}")
    print(f"==================================================")
    if open_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor finalizado.")
        httpd.server_close()

if __name__ == "__main__":
    port_arg = 8000
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port_arg = int(sys.argv[1])
    no_open = "--no-browser" in sys.argv
    run_server(port=port_arg, open_browser=not no_open)