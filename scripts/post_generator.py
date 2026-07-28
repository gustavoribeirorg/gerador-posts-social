import os
import json
import random
import base64
import io
import re
import sys
import unicodedata
import asyncio
import subprocess
from datetime import datetime
from PIL import Image
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass
import rembg
import numpy as np
from playwright.sync_api import sync_playwright

# Configura stdout para UTF-8 no Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

HISTORY_FILE = 'used_images.json'

def get_used_history():
    """Lê o arquivo de histórico de imagens e estilos já utilizados."""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {"used_images": [], "last_geo_style": "", "last_overlay_color": "", "last_overlay_mode": "", "last_layout": "", "last_text_box_style": ""}

def record_used_image(img_path):
    """Registra uma imagem como utilizada no arquivo used_images.json."""
    data = get_used_history()
    clean_path = img_path.replace('\\', '/')
    if clean_path not in data["used_images"]:
        data["used_images"].append(clean_path)
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def record_used_style(geo_style, overlay_color, overlay_mode, layout, text_box_style=""):
    """Registra os estilos e layout utilizados na última geração para evitar repetições consecutivas."""
    data = get_used_history()
    data["last_geo_style"] = geo_style
    data["last_overlay_color"] = overlay_color
    data["last_overlay_mode"] = overlay_mode
    data["last_layout"] = str(layout)
    data["last_text_box_style"] = text_box_style
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def select_image(folder_path, explicit_image=None):
    """
    Seleciona a imagem para o fundo:
    - Se uma imagem específica for passada, usa ela.
    - Se não, escolhe uma imagem aleatória não utilizada ainda da pasta informada.
    """
    if explicit_image and os.path.exists(explicit_image):
        record_used_image(explicit_image)
        return explicit_image
    
    valid_exts = ('.jpg', '.jpeg', '.png', '.webp')
    if not os.path.exists(folder_path):
        raise FileNotFoundError(f"Pasta '{folder_path}' não foi encontrada.")
        
    all_imgs = [os.path.join(folder_path, f).replace('\\', '/') 
                for f in os.listdir(folder_path) if f.lower().endswith(valid_exts)]
    
    if not all_imgs:
        raise FileNotFoundError(f"Nenhuma imagem encontrada na pasta '{folder_path}'.")
        
    used = get_used_history()["used_images"]
    unused = [img for img in all_imgs if img not in used]
    
    selected = random.choice(unused) if unused else random.choice(all_imgs)
    record_used_image(selected)
    return selected

def image_to_base64(image_path, target_width=1080, remove_bg=False):
    """Converte e redimensiona a imagem para Base64 Data URI (com remoção opcional de fundo)."""
    img = Image.open(image_path)
    
    if remove_bg:
        try:
            from rembg import remove
            img = remove(img)
            print("[OK] Fundo removido com sucesso via rembg (IA)")
        except Exception as e:
            print(f"[AVISO] rembg não disponível ({e}), aplicando tratamento de transparência por luminância...")
            img = img.convert("RGBA")
            datas = img.getdata()
            newData = []
            for item in datas:
                if item[0] > 235 and item[1] > 235 and item[2] > 235:
                    newData.append((255, 255, 255, 0))
                else:
                    newData.append(item)
            img.putdata(newData)

    target_height = int(img.height * (target_width / float(img.width)))
    img_resized = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
    
    buf = io.BytesIO()
    if img_resized.mode in ('RGBA', 'LA') or (img_resized.mode == 'P' and 'transparency' in img_resized.info):
        img_resized.save(buf, format='PNG')
        mime_type = "image/png"
    else:
        img_resized.save(buf, format='JPEG', quality=88)
        mime_type = "image/jpeg"
        
    b64_str = base64.b64encode(buf.getvalue()).decode('utf-8')
    return f"data:{mime_type};base64,{b64_str}"

def slugify(text):
    """Converte o texto para slug simples (duas primeiras palavras, minúsculas, sem acentos)."""
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('utf-8')
    words = re.findall(r'\w+', text.lower())[:2]
    return "-".join(words)

def generate_filenames(title_text):
    """Gera nomes padronizados no formato svg/YYYY-MM-DD-palavra1-palavra2.svg e png/YYYY-MM-DD-palavra1-palavra2.png."""
    date_str = datetime.now().strftime('%Y-%m-%d')
    slug = slugify(title_text)
    base_name = f"{date_str}-{slug}"
    
    svg_dir = 'svg'
    png_dir = 'png'
    os.makedirs(svg_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)
    
    svg_path = os.path.join(svg_dir, f"{base_name}.svg").replace('\\', '/')
    png_path = os.path.join(png_dir, f"{base_name}.png").replace('\\', '/')
    return svg_path, png_path

def render_svg_to_png(svg_filename, png_filename):
    """Renderiza o arquivo SVG em PNG chamando script via subprocesso isolado (100% thread-safe)."""
    script_path = os.path.join(SCRIPT_DIR, "render_png.py")
    cmd = [sys.executable, script_path, svg_filename, png_filename]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[Aviso] Erro na conversão PNG: {res.stderr}")
    else:
        print(f"[OK] PNG salvo com sucesso: {png_filename}")

def detect_subject_info(img_path):
    """
    Analisa a imagem com rembg e PIL para detectar a caixa delimitadora (bounding box)
    e o centro de massa do assunto principal (equipamento/produto).
    Retorna layout recomendado e coordenadas relativas para evitar sobreposição.
    """
    try:
        img = Image.open(img_path)
        nobg = rembg.remove(img)
        alpha = np.array(nobg)[:, :, 3]
        non_zero = np.argwhere(alpha > 30)
        if len(non_zero) > 0:
            ymin, xmin = non_zero.min(axis=0)
            ymax, xmax = non_zero.max(axis=0)
            w, h = img.width, img.height
            cx = (xmin + xmax) / 2 / w
            cy = (ymin + ymax) / 2 / h
            rel_ymax = ymax / h
            
            # Se o assunto está centralizado ou na parte superior -> card-bottom preserva o assunto 100% visível
            if rel_ymax <= 0.72 or (0.38 <= cx <= 0.62):
                rec_layout = "card-bottom"
            elif cx > 0.62:
                rec_layout = "left"
            elif cx < 0.38:
                rec_layout = "right"
            else:
                rec_layout = "card-bottom"
                
            return {
                'cx': cx, 'cy': cy, 'rel_ymax': rel_ymax,
                'recommended_layout': rec_layout
            }
    except Exception as e:
        print(f"[Aviso] Não foi possível analisar limites da imagem ({e}). Usando layout padrão.")
    return {'cx': 0.5, 'cy': 0.5, 'rel_ymax': 0.7, 'recommended_layout': 'card-bottom'}

def render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode="default", box_grad_dir="top-down"):
    """Gera a marcação SVG do container/caixa de texto com base no estilo, preenchimento e direção do degradê selecionados."""
    card_x = int(card_x)
    card_y = int(card_y)
    card_w = int(card_w)
    card_h = int(card_h)
    
    grad_defs = ""
    if box_fill_mode in ("grad-black-trans", "grad-white-trans"):
        stop_color = "#000000" if box_fill_mode == "grad-black-trans" else "#ffffff"
        start_opacity = "0.92" if box_fill_mode == "grad-black-trans" else "0.95"
        
        if box_grad_dir == "left-right":
            g_coords = 'x1="0%" y1="0%" x2="100%" y2="0%"'
        elif box_grad_dir == "right-left":
            g_coords = 'x1="100%" y1="0%" x2="0%" y2="0%"'
        elif box_grad_dir == "bottom-up":
            g_coords = 'x1="0%" y1="100%" x2="0%" y2="0%"'
        else:  # top-down (default)
            g_coords = 'x1="0%" y1="0%" x2="0%" y2="100%"'
            
        grad_defs = f'''<defs>
          <linearGradient id="boxGradient" {g_coords}>
            <stop offset="0%" stop-color="{stop_color}" stop-opacity="{start_opacity}" />
            <stop offset="70%" stop-color="{stop_color}" stop-opacity="0.45" />
            <stop offset="100%" stop-color="{stop_color}" stop-opacity="0.0" />
          </linearGradient>
        </defs>'''
        fill_attr = 'fill="url(#boxGradient)"'
    elif box_fill_mode == "solid":
        fill_attr = f'fill="{overlay_color}" fill-opacity="0.95"'
    else:  # default / glass
        fill_attr = f'fill="{overlay_color}" fill-opacity="0.84"'
    
    if text_box_style == "rect-glass":
        return f'<g>{grad_defs}<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" {fill_attr} stroke="#eb8316" stroke-width="1.5" stroke-opacity="0.7" rx="18" /></g>'
    elif text_box_style == "band-left":
        bx = 0
        bw = card_x + card_w + 30
        return f'''<g>
          {grad_defs}
          <rect x="{bx}" y="{card_y}" width="{bw}" height="{card_h}" {fill_attr} />
          <line x1="{bx}" y1="{card_y}" x2="{bx}" y2="{card_y + card_h}" stroke="#eb8316" stroke-width="6" />
          <line x1="{bx}" y1="{card_y + card_h}" x2="{bx + bw}" y2="{card_y + card_h}" stroke="#eb8316" stroke-width="2" opacity="0.5" />
        </g>'''
    elif text_box_style == "badge":
        badge_y = card_y - 8
        return f'''<g>
          {grad_defs}
          <rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" {fill_attr} rx="14" />
          <rect x="{card_x + 24}" y="{badge_y}" width="90" height="16" fill="#eb8316" rx="8" />
        </g>'''
    elif text_box_style == "round-pill":
        rx_val = min(card_h // 2, 45)
        return f'<g>{grad_defs}<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" {fill_attr} stroke="#eb8316" stroke-width="1.5" stroke-opacity="0.6" rx="{rx_val}" /></g>'
    elif text_box_style == "no-box":
        bg_rect = f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" {fill_attr} rx="12" />' if box_fill_mode != "default" else ""
        return f'''<g>
          {grad_defs}
          {bg_rect}
          <rect x="{card_x - 10}" y="{card_y - 10}" width="{card_w + 20}" height="{card_h + 20}" fill="url(#dotGrid)" opacity="0.3" />
        </g>'''
    else:  # corner-cut
        cx2 = card_x + card_w
        cy2 = card_y + card_h
        cut = 32
        return f'''<g>
          {grad_defs}
          <polygon points="{card_x + cut},{card_y} {cx2},{card_y} {cx2},{cy2} {card_x},{cy2} {card_x},{card_y + cut}" {fill_attr} />
          <line x1="{card_x + cut}" y1="{card_y}" x2="{card_x}" y2="{card_y + cut}" stroke="#eb8316" stroke-width="2" opacity="0.8" />
        </g>'''

def build_post(folder_or_image, title_top, support_text, layout="auto", overlay_color="auto", geo_style="auto", remove_bg=False, pos_x=None, pos_y=None, text_box_style=None, overlay_mode=None, pos_w=None, pos_h=None, render_png=False, box_fill_mode="default", box_grad_dir="top-down"):
    """
    Gera um post SVG e PNG combinando a imagem da pasta selecionada, o título e o texto de apoio.
    Layouts disponíveis: 'left', 'right', 'bottom', 'center', 'top-left', 'card-bottom', ou coordenadas customizadas 'X,Y' (ex: '400,300').
    """
    if os.path.isfile(folder_or_image):
        img_path = select_image(os.path.dirname(folder_or_image), folder_or_image)
    else:
        img_path = select_image(folder_or_image)
        
    print(f"[OK] Imagem selecionada: {img_path}")
    
    # Analisa a imagem para detectar a localização do assunto principal
    subject_info = detect_subject_info(img_path)
    print(f"[OK] Análise de imagem: assunto em cx={subject_info['cx']:.2f}, cy={subject_info['cy']:.2f} -> Layout recomendado: {subject_info['recommended_layout']}")

    AVAILABLE_LAYOUTS = ["left", "right", "bottom", "center", "top-left", "card-bottom"]
    AVAILABLE_GEO_STYLES = ["precision", "frame", "card", "lines", "tech-hex", "minimal-dots"]
    AVAILABLE_OVERLAYS = ["#000000", "#0a0d12", "#0f141d", "#140e0a", "#080c10", "#18100c"]
    AVAILABLE_OVERLAY_MODES = ["gradient", "solid", "card-glass"]
    # Estilos visuais do container de texto (completamente distintos entre si)
    AVAILABLE_TEXT_BOX_STYLES = [
        "rect-glass",    # retângulo com borda laranja e fundo semi-transparente
        "band-left",     # faixa horizontal que começa da borda esquerda (sem border-radius)
        "badge",         # bloco compacto com badge/pílula laranja acima do título
        "round-pill",    # retângulo com cantos muito arredondados (border-radius grande)
        "no-box",        # sem caixa - texto com drop-shadow forte, fundo pontilhado
        "corner-cut",    # retângulo com canto superior esquerdo cortado em diagonal
    ]

    # Verifica se layout especifica coordenadas customizadas 'X,Y' ou 'X,Y,W,H'
    custom_coords = None
    custom_box = None

    if layout and ("," in str(layout) or ":" in str(layout)):
        clean_lay = str(layout).replace("pos:", "").replace("custom:", "")
        if "," in clean_lay:
            parts = clean_lay.split(",")
            try:
                if len(parts) >= 4:
                    custom_coords = (float(parts[0].strip()), float(parts[1].strip()))
                    custom_box = (float(parts[2].strip()), float(parts[3].strip()))
                elif len(parts) >= 2:
                    custom_coords = (float(parts[0].strip()), float(parts[1].strip()))
            except ValueError:
                pass

    if pos_x is not None and pos_y is not None:
        try:
            custom_coords = (float(pos_x), float(pos_y))
            if pos_w is not None and pos_h is not None:
                custom_box = (float(pos_w), float(pos_h))
        except ValueError:
            pass

    # Lê histórico de estilos para evitar repetições consecutive
    history_data = get_used_history()
    last_geo = history_data.get("last_geo_style", "")
    last_color = history_data.get("last_overlay_color", "")
    last_mode = history_data.get("last_overlay_mode", "")
    last_layout = history_data.get("last_layout", "")
    last_tbs = history_data.get("last_text_box_style", "")

    if layout in ("auto", None, "", "default") and not custom_coords:
        rec_layout = subject_info['recommended_layout']
        if rec_layout == last_layout:
            alt_layouts = [l for l in AVAILABLE_LAYOUTS if l != last_layout]
            layout = random.choice(alt_layouts)
        else:
            layout = rec_layout

    if geo_style in ("auto", None, "", "default"):
        geo_choices = [g for g in AVAILABLE_GEO_STYLES if g != last_geo]
        geo_style = random.choice(geo_choices if geo_choices else AVAILABLE_GEO_STYLES)

    if overlay_color in ("auto", None, "", "default"):
        col_choices = [c for c in AVAILABLE_OVERLAYS if c != last_color]
        overlay_color = random.choice(col_choices if col_choices else AVAILABLE_OVERLAYS)

    if overlay_mode in ("auto", None, "", "default"):
        mode_choices = [m for m in AVAILABLE_OVERLAY_MODES if m != last_mode]
        overlay_mode = random.choice(mode_choices if mode_choices else AVAILABLE_OVERLAY_MODES)

    if text_box_style in ("auto", None, "", "default"):
        tbs_choices = [s for s in AVAILABLE_TEXT_BOX_STYLES if s != last_tbs]
        text_box_style = random.choice(tbs_choices if tbs_choices else AVAILABLE_TEXT_BOX_STYLES)

    record_used_style(geo_style, overlay_color, overlay_mode, layout if not custom_coords else f"custom:{custom_coords}", text_box_style)

    if custom_coords:
        print(f"[OK] Diagramação selecionada: Posição Customizada XY={custom_coords}, Box={custom_box}, geo_style='{geo_style}', overlay='{overlay_color}', overlay_mode='{overlay_mode}', text_box='{text_box_style}'")
    else:
        print(f"[OK] Diagramação selecionada: layout='{layout}', geo_style='{geo_style}', overlay='{overlay_color}', overlay_mode='{overlay_mode}', text_box='{text_box_style}'")

    b64_data = image_to_base64(img_path, remove_bg=remove_bg)
    svg_filename, png_filename = generate_filenames(title_top)
    
    # Processa palavras do título (garantindo que não ultrapasse os limites nem a largura dos cards)
    is_lateral = layout in ("right", "left", "top-left") or (custom_coords and custom_coords[0] > 300 and custom_coords[1] < 600)
    max_title_chars = 18 if is_lateral else 28

    # Verifica se o usuário informou quebras de linha explícitas (enter, \n ou '|')
    explicit_lines = [l.strip() for l in re.split(r'[\r\n|]|<br\s*/?>', title_top) if l.strip()]
    if len(explicit_lines) > 1:
        tspans = []
        for i, line in enumerate(explicit_lines):
            dy = 0 if i == 0 else 62
            cls_attr = ' class="title-accent"' if i == len(explicit_lines) - 1 else ''
            tspans.append(f'<tspan x="0" dy="{dy}"{cls_attr}>{line}</tspan>')
        title_markup = "".join(tspans)
        bar_height = max(55, len(explicit_lines) * 52 + (len(explicit_lines) - 1) * 10)
    else:
        words = title_top.strip().split()
        if len(words) >= 4:
            full_line1 = " ".join(words[:-2])
            if len(full_line1) <= max_title_chars:
                line1 = full_line1
                line2 = " ".join(words[-2:])
                title_markup = f'<tspan x="0" dy="0">{line1}</tspan><tspan x="0" dy="62" class="title-accent">{line2}</tspan>'
                bar_height = 110
            elif len(words) >= 5:
                mid = (len(words) - 2) // 2
                line1 = " ".join(words[:mid])
                line2 = " ".join(words[mid:-2])
                line3 = " ".join(words[-2:])
                title_markup = f'<tspan x="0" dy="0">{line1}</tspan><tspan x="0" dy="62">{line2}</tspan><tspan x="0" dy="62" class="title-accent">{line3}</tspan>'
                bar_height = 160
            else:
                mid = len(words) // 2
                line1 = " ".join(words[:mid])
                line2 = " ".join(words[mid:-1])
                line3 = words[-1]
                title_markup = f'<tspan x="0" dy="0">{line1}</tspan><tspan x="0" dy="62">{line2}</tspan><tspan x="0" dy="62" class="title-accent">{line3}</tspan>'
                bar_height = 160
        elif len(words) == 3:
            if len(words[1]) <= 3 or " ".join(words[1:]).lower() in ("e produtividade", "de precisao", "em foco"):
                line1 = words[0]
                line2 = f"{words[1]} {words[2]}"
                title_markup = f'<tspan x="0" dy="0">{line1}</tspan><tspan x="0" dy="62" class="title-accent">{line2}</tspan>'
                bar_height = 110
            else:
                title_markup = f'<tspan x="0" dy="0">{words[0]}</tspan><tspan x="0" dy="62">{words[1]}</tspan><tspan x="0" dy="62" class="title-accent">{words[2]}</tspan>'
                bar_height = 160
        elif len(words) == 2:
            title_markup = f'<tspan x="0" dy="0">{words[0]}</tspan><tspan x="0" dy="62" class="title-accent">{words[1]}</tspan>'
            bar_height = 110
        else:
            title_markup = f'<tspan x="0" dy="0" class="title-accent">{title_top}</tspan>'
            bar_height = 55

    # Processa linhas do texto de apoio (aceita quebras explícitas ou faz cálculo automático)
    if any(c in support_text for c in ('\n', '\r', '|')):
        support_lines = [l.strip() for l in re.split(r'[\r\n|]|<br\s*/?>', support_text) if l.strip()]
    else:
        support_words = support_text.split()
        support_lines = []
        curr_line = []
        max_chars = 22 if is_lateral else 36
        for w in support_words:
            if len(" ".join(curr_line + [w])) <= max_chars:
                curr_line.append(w)
            else:
                if curr_line:
                    support_lines.append(" ".join(curr_line))
                curr_line = [w]
        if curr_line:
            support_lines.append(" ".join(curr_line))

    support_markup = "".join([f'<tspan x="0" dy="{38 if i==0 else 44}">{line}</tspan>' for i, line in enumerate(support_lines)])

    # Configuração de alinhamento da imagem de fundo (sempre cobrindo todo o canvas 1080x1350)
    if layout in ("left", "top-left"):
        img_preserve_aspect = "xMaxYMid slice"
        img_x_offset = "0"
    elif layout in ("right",):
        img_preserve_aspect = "xMinYMid slice"
        img_x_offset = "0"
    else:
        img_preserve_aspect = "xMidYMid slice"
        img_x_offset = "0"

    # Configuração de coordenadas do bloco de texto e áreas de contraste
    if custom_coords:
        cx_val, cy_val = custom_coords

        # Calcula a altura dinâmica necessária com base no número de linhas
        border_h = bar_height + 210 + (len(support_lines) - 1) * 44

        if custom_box:
            cw_val, ch_val = custom_box
            card_w = max(360, min(int(cw_val), 960))
            card_h = max(border_h, int(ch_val))

            # Posicionamento horizontal usando cx_val como canto esquerdo da caixa
            card_x = max(40, min(int(cx_val), 1040 - card_w))
            text_x = card_x + 40

            # Posicionamento vertical usando cy_val como topo da caixa
            card_y = max(40, min(int(cy_val), 1290 - card_h))
            title_y = card_y + 60
        else:
            # Posicionamento automático de largura por lado
            if cx_val > 540:
                card_w = min(640, int(cx_val - 40))
                card_x = max(60, int(cx_val - card_w))
                text_x = card_x + 40
            else:
                card_x = max(40, int(cx_val - 40))
                card_w = min(1020 - card_x, 680)
                text_x = card_x + 40

            max_card_y = 1290 - border_h
            card_y = max(40, min(int(cy_val - 40), max_card_y))
            title_y = card_y + 60
            card_h = border_h

        title_transform = f'translate({text_x}, {title_y})'
        divider_transform = f'translate({text_x}, {title_y + bar_height + 30})'
        support_transform = f'translate({text_x}, {title_y + bar_height + 75})'

        rect_x = card_x
        rect_y = card_y
        rect_w = card_w
        rect_h = card_h
        border_rect = render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)
        grad_coords = 'x1="0%" y1="0%" x2="100%" y2="0%"'
        bar_x = "-26"
        geo_pos_x, geo_pos_y = min(text_x, 560), title_y
    elif layout in ("bottom", "card-bottom"):
        grad_coords = 'x1="0%" y1="100%" x2="0%" y2="0%"'
        rect_x, rect_y, rect_w, rect_h = 0, 650, 1080, 700
        title_y = 760
        title_transform = f'translate(140, {title_y})'
        divider_transform = f'translate(140, {title_y + bar_height + 55})'
        support_transform = f'translate(140, {title_y + bar_height + 110})'
        card_x, card_y, card_w, card_h = 80, 690, 920, min(540, bar_height + 260 + (len(support_lines) - 1) * 44)
        border_rect = render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)
        bar_x = "-26"
        geo_pos_x, geo_pos_y = 140, 660
    elif layout == "left":
        grad_coords = 'x1="0%" y1="0%" x2="100%" y2="0%"'
        rect_x, rect_y, rect_w, rect_h = 0, 0, 720, 1350
        title_y = 310
        title_transform = f'translate(100, {title_y})'
        divider_transform = f'translate(100, {title_y + bar_height + 55})'
        support_transform = f'translate(100, {title_y + bar_height + 110})'
        card_x, card_y, card_w, card_h = 40, 230, 660, min(900, bar_height + 260 + (len(support_lines) - 1) * 44)
        border_rect = render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)
        bar_x = "-26"
        geo_pos_x, geo_pos_y = 100, 210
    elif layout == "right":
        grad_coords = 'x1="100%" y1="0%" x2="0%" y2="0%"'
        rect_x, rect_y, rect_w, rect_h = 360, 0, 720, 1350
        title_y = 310
        title_transform = f'translate(410, {title_y})'
        divider_transform = f'translate(410, {title_y + bar_height + 55})'
        support_transform = f'translate(410, {title_y + bar_height + 110})'
        card_x, card_y, card_w, card_h = 370, 230, 660, min(900, bar_height + 260 + (len(support_lines) - 1) * 44)
        border_rect = render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)
        bar_x = "-26"
        geo_pos_x, geo_pos_y = 410, 210
    elif layout == "center":
        grad_coords = 'x1="50%" y1="100%" x2="50%" y2="0%"'
        rect_x, rect_y, rect_w, rect_h = 60, 450, 960, 840
        title_y = 520
        title_transform = f'translate(120, {title_y})'
        divider_transform = f'translate(120, {title_y + bar_height + 55})'
        support_transform = f'translate(120, {title_y + bar_height + 110})'
        card_x, card_y, card_w, card_h = 80, 440, 920, min(750, bar_height + 260 + (len(support_lines) - 1) * 44)
        border_rect = render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)
        bar_x = "-26"
        geo_pos_x, geo_pos_y = 120, 420
    elif layout == "top-left":
        grad_coords = 'x1="0%" y1="0%" x2="0%" y2="100%"'
        rect_x, rect_y, rect_w, rect_h = 0, 0, 720, 750
        title_y = 180
        title_transform = f'translate(100, {title_y})'
        divider_transform = f'translate(100, {title_y + bar_height + 55})'
        support_transform = f'translate(100, {title_y + bar_height + 110})'
        card_x, card_y, card_w, card_h = 40, 110, 660, min(600, bar_height + 260 + (len(support_lines) - 1) * 44)
        border_rect = render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)
        bar_x = "-26"
        geo_pos_x, geo_pos_y = 100, 90
    else:  # right (default)
        grad_coords = 'x1="100%" y1="0%" x2="0%" y2="0%"'
        rect_x, rect_y, rect_w, rect_h = 360, 0, 720, 1350
        title_y = 310
        title_transform = f'translate(410, {title_y})'
        divider_transform = f'translate(410, {title_y + bar_height + 55})'
        support_transform = f'translate(410, {title_y + bar_height + 110})'
        card_x, card_y, card_w, card_h = 370, 230, 660, min(900, bar_height + 260 + (len(support_lines) - 1) * 44)
        border_rect = render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)
        bar_x = "-26"
        geo_pos_x, geo_pos_y = 410, 210

    # Aplicação do modo de contraste (Gradient ou Solid Block)
    if geo_style == "card" or custom_coords or text_box_style not in ("no-box",):
        grad_rect = ""
    elif overlay_mode == "solid":
        grad_rect = f'<rect x="{rect_x}" y="{rect_y}" width="{rect_w}" height="{rect_h}" fill="{overlay_color}" fill-opacity="0.90" />'
    else:  # gradient
        grad_rect = f'<rect x="{rect_x}" y="{rect_y}" width="{rect_w}" height="{rect_h}" fill="url(#mainGradient)" />'

    # Elementos decorativos geométricos de fundo (passando por trás da imagem recortada) e primeiro plano
    bg_geo_elements = ""
    fg_geo_elements = ""

    if remove_bg:
        if geo_style == "tech-hex":
            bg_geo_elements = f'''
    <!-- Fundo base com padrão Hexagonal Técnico -->
    <rect x="0" y="0" width="1080" height="1350" fill="{overlay_color}" />
    <g opacity="0.4">
      <polygon points="540,320 840,495 840,845 540,1020 240,845 240,495" fill="none" stroke="#eb8316" stroke-width="2" stroke-dasharray="16 8" />
      <circle cx="540" cy="670" r="280" fill="none" stroke="#414240" stroke-width="1.5" />
      <line x1="540" y1="150" x2="540" y2="1200" stroke="#eb8316" stroke-width="1" stroke-dasharray="4 8" opacity="0.5" />
      <rect x="120" y="240" width="840" height="870" fill="url(#dotGrid)" opacity="0.25" />
    </g>'''
        elif geo_style == "minimal-dots":
            bg_geo_elements = f'''
    <!-- Fundo base com Matriz de Pontos Expandida -->
    <rect x="0" y="0" width="1080" height="1350" fill="{overlay_color}" />
    <g opacity="0.5">
      <rect x="60" y="60" width="960" height="1230" fill="url(#dotGrid)" opacity="0.4" />
      <circle cx="200" cy="300" r="160" fill="none" stroke="#eb8316" stroke-width="2" opacity="0.3" />
      <circle cx="880" cy="950" r="220" fill="none" stroke="#eb8316" stroke-width="1.5" opacity="0.35" />
      <polygon points="880,250 900,280 860,280" fill="#eb8316" opacity="0.6" />
      <polygon points="200,1050 220,1080 180,1080" fill="#eb8316" opacity="0.6" />
    </g>'''
        elif geo_style == "frame":
            bg_geo_elements = f'''
    <!-- Fundo base com Moldura Estrutural -->
    <rect x="0" y="0" width="1080" height="1350" fill="{overlay_color}" />
    <g opacity="0.45">
      <rect x="80" y="80" width="920" height="1190" fill="none" stroke="#414240" stroke-width="2" />
      <line x1="80" y1="200" x2="1000" y2="200" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="8 6" />
      <line x1="80" y1="1150" x2="1000" y2="1150" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="8 6" />
      <circle cx="540" cy="675" r="300" fill="none" stroke="#eb8316" stroke-width="2" opacity="0.35" />
    </g>'''
        else:  # precision / default
            bg_geo_elements = f'''
    <!-- Fundo base quando o fundo da foto é recortado -->
    <rect x="0" y="0" width="1080" height="1350" fill="{overlay_color}" />
    <g opacity="0.45">
      <rect x="80" y="180" width="920" height="990" fill="url(#dotGrid)" opacity="0.35" opacity="0.35" />
      <circle cx="540" cy="720" r="380" fill="none" stroke="#eb8316" stroke-width="2" stroke-dasharray="12 10" opacity="0.4" />
      <circle cx="540" cy="720" r="260" fill="none" stroke="#414240" stroke-width="1.5" opacity="0.5" />
      <line x1="540" y1="200" x2="540" y2="1240" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="6 6" opacity="0.35" />
      <line x1="100" y1="720" x2="980" y2="720" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="6 6" opacity="0.35" />
      <polygon points="540,300 555,320 540,340 525,320" fill="#eb8316" opacity="0.6" />
      <polygon points="540,1100 555,1120 540,1140 525,1120" fill="#eb8316" opacity="0.6" />
    </g>'''

    if geo_style == "precision":
        fg_geo_elements = f'''
    <!-- Elementos Geométricos: Estilo Precision -->
    <g opacity="0.45">
      <rect x="{geo_pos_x}" y="{geo_pos_y - 20}" width="240" height="40" fill="url(#dotGrid)" />
      <circle cx="{geo_pos_x + 450}" cy="{geo_pos_y + 120}" r="120" fill="none" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="6 8" />
      <circle cx="{geo_pos_x + 450}" cy="{geo_pos_y + 120}" r="80" fill="none" stroke="#414240" stroke-width="1" />
      <path d="M {geo_pos_x + 450} {geo_pos_y - 10} L {geo_pos_x + 450} {geo_pos_y + 250} M {geo_pos_x + 320} {geo_pos_y + 120} L {geo_pos_x + 580} {geo_pos_y + 120}" stroke="#eb8316" stroke-width="1" opacity="0.5" stroke-dasharray="2 4" />
      <polygon points="{geo_pos_x}, {geo_pos_y - 35} {geo_pos_x + 10}, {geo_pos_y - 45} {geo_pos_x + 20}, {geo_pos_y - 35} {geo_pos_x + 10}, {geo_pos_y - 25}" fill="#eb8316" />
    </g>'''
    elif geo_style == "frame":
        fg_geo_elements = f'''
    <!-- Elementos Geométricos: Estilo Frame -->
    <g opacity="0.6">
      <path d="M 60 100 L 60 60 L 100 60" stroke="#eb8316" stroke-width="3" fill="none" />
      <path d="M 1020 100 L 1020 60 L 980 60" stroke="#eb8316" stroke-width="3" fill="none" />
      <path d="M 60 1250 L 60 1290 L 100 1290" stroke="#eb8316" stroke-width="3" fill="none" />
      <path d="M 1020 1250 L 1020 1290 L 980 1290" stroke="#eb8316" stroke-width="3" fill="none" />
      <rect x="{geo_pos_x}" y="{geo_pos_y - 30}" width="180" height="20" fill="url(#dotGrid)" opacity="0.7" />
    </g>'''
    elif geo_style == "card":
        dot_x = int(card_x + 30)
        dot_y = int(card_y + 30)
        fg_geo_elements = f'''
    <!-- Elementos Geométricos: Estilo Glass Card Dots -->
    <g>
      <circle cx="{dot_x}" cy="{dot_y}" r="5" fill="#eb8316" opacity="0.9" />
      <circle cx="{dot_x + 22}" cy="{dot_y}" r="5" fill="#414240" opacity="0.8" />
      <circle cx="{dot_x + 44}" cy="{dot_y}" r="5" fill="#414240" opacity="0.8" />
    </g>'''
    elif geo_style == "tech-hex":
        fg_geo_elements = f'''
    <!-- Elementos Geométricos: Estilo Tech Hex -->
    <g opacity="0.55">
      <polygon points="{geo_pos_x},{geo_pos_y - 35} {geo_pos_x + 25},{geo_pos_y - 20} {geo_pos_x + 25},{geo_pos_y + 10} {geo_pos_x},{geo_pos_y + 25} {geo_pos_x - 25},{geo_pos_y + 10} {geo_pos_x - 25},{geo_pos_y - 20}" fill="none" stroke="#eb8316" stroke-width="2" />
      <line x1="{geo_pos_x + 35}" y1="{geo_pos_y - 5}" x2="{geo_pos_x + 320}" y2="{geo_pos_y - 5}" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="8 6" />
    </g>'''
    elif geo_style == "minimal-dots":
        fg_geo_elements = f'''
    <!-- Elementos Geométricos: Estilo Minimal Dots -->
    <g opacity="0.6">
      <rect x="{geo_pos_x}" y="{geo_pos_y - 30}" width="220" height="24" fill="url(#dotGrid)" opacity="0.8" />
      <polygon points="{geo_pos_x + 240},{geo_pos_y - 30} {geo_pos_x + 255},{geo_pos_y - 15} {geo_pos_x + 240},{geo_pos_y}" fill="#eb8316" />
    </g>'''
    else:  # lines / default
        fg_geo_elements = f'''
    <!-- Elementos Geométricos: Estilo Minimal Lines -->
    <g opacity="0.5">
      <line x1="{geo_pos_x}" y1="{geo_pos_y - 20}" x2="{geo_pos_x + 300}" y2="{geo_pos_y - 20}" stroke="#eb8316" stroke-width="2" stroke-dasharray="12 6" />
      <line x1="{geo_pos_x}" y1="{geo_pos_y - 12}" x2="{geo_pos_x + 180}" y2="{geo_pos_y - 12}" stroke="#414240" stroke-width="1.5" />
      <rect x="{geo_pos_x + 310}" y="{geo_pos_y - 23}" width="6" height="6" fill="#eb8316" />
    </g>'''

    main_text_color = "#111111" if box_fill_mode == "grad-white-trans" else "#dcdcdc"

    svg_template = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1350" width="100%" height="100%">
  <defs>
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800;900&amp;display=swap');
      
      .title-text {{
        font-family: 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 52px;
        font-weight: 800;
        line-height: 1.15;
        fill: {main_text_color};
      }}
      
      .title-accent {{
        fill: #eb8316;
      }}
      
      .support-text {{
        font-family: 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 34px;
        font-weight: 500;
        line-height: 1.42;
        fill: {main_text_color};
      }}
    </style>
    
    <pattern id="dotGrid" x="0" y="0" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="3" cy="3" r="1.5" fill="#eb8316" opacity="0.4" />
    </pattern>

    <linearGradient id="mainGradient" {grad_coords}>
      <stop offset="0%" stop-color="{overlay_color}" stop-opacity="0.98" />
      <stop offset="50%" stop-color="{overlay_color}" stop-opacity="0.92" />
      <stop offset="75%" stop-color="{overlay_color}" stop-opacity="0.75" />
      <stop offset="90%" stop-color="{overlay_color}" stop-opacity="0.35" />
      <stop offset="100%" stop-color="{overlay_color}" stop-opacity="0.0" />
    </linearGradient>

    <filter id="dropShadow" x="-10%" y="-10%" width="130%" height="130%">
      <feDropShadow dx="0" dy="4" stdDeviation="12" flood-color="#000000" flood-opacity="0.65" />
    </filter>
  </defs>

  {bg_geo_elements}

  <image href="{b64_data}" xlink:href="{b64_data}" x="{img_x_offset}" y="0" width="1080" height="1350" preserveAspectRatio="{img_preserve_aspect}" />
  {grad_rect}
  {border_rect}
  {fg_geo_elements}


  <g filter="url(#dropShadow)">
    <g transform="{title_transform}">
      <rect x="{bar_x}" y="10" width="6" height="{bar_height}" fill="#eb8316" rx="3" />
      <text x="0" y="56" class="title-text">
        {title_markup}
      </text>
    </g>

    <g transform="{divider_transform}">
      <line x1="0" y1="0" x2="560" y2="0" stroke="#414240" stroke-width="2" opacity="0.8" />
      <line x1="0" y1="0" x2="120" y2="0" stroke="#eb8316" stroke-width="4" stroke-linecap="round" />
      <polygon points="120,-4 128,0 120,4 112,0" fill="#eb8316" />
    </g>

    <g transform="{support_transform}">
      <text x="0" y="0" class="support-text">
        {support_markup}
      </text>
    </g>
  </g>
</svg>'''

    with open(svg_filename, 'w', encoding='utf-8') as f:
        f.write(svg_template)
    print(f"[OK] SVG salvo com sucesso: {svg_filename}")
    
    # 5. Renderiza o PNG apenas se explicitamente solicitado
    if render_png:
        render_svg_to_png(svg_filename, png_filename)
    return {
        "svg_filename": svg_filename,
        "png_filename": png_filename,
        "selected_img": img_path,
        "layout": str(layout) if not custom_coords else (f"{custom_coords[0]},{custom_coords[1]},{custom_box[0]},{custom_box[1]}" if custom_box else f"{custom_coords[0]},{custom_coords[1]}"),
        "overlay_color": overlay_color,
        "geo_style": geo_style,
        "text_box_style": text_box_style,
        "overlay_mode": overlay_mode,
        "box_fill_mode": box_fill_mode,
        "box_grad_dir": box_grad_dir,
        "remove_bg": remove_bg,
        "pos_x": pos_x if pos_x is not None else (custom_coords[0] if custom_coords else None),
        "pos_y": pos_y if pos_y is not None else (custom_coords[1] if custom_coords else None),
        "pos_w": pos_w if pos_w is not None else (custom_box[0] if custom_box else None),
        "pos_h": pos_h if pos_h is not None else (custom_box[1] if custom_box else None),
        "title_top": title_top,
        "support_text": support_text
    }

if __name__ == "__main__":
    if len(sys.argv) > 3:
        folder_or_img = sys.argv[1]
        title = sys.argv[2]
        support = sys.argv[3]
        layout = sys.argv[4] if len(sys.argv) > 4 else "auto"
        overlay_color = sys.argv[5] if len(sys.argv) > 5 else "auto"
        geo_style = sys.argv[6] if len(sys.argv) > 6 else "auto"
        remove_bg_str = sys.argv[7] if len(sys.argv) > 7 else "false"
        remove_bg = remove_bg_str.lower() in ("true", "1", "yes", "sim", "rembg", "cutout")
        pos_x = sys.argv[8] if len(sys.argv) > 8 else None
        pos_y = sys.argv[9] if len(sys.argv) > 9 else None
        build_post(folder_or_img, title, support, layout, overlay_color, geo_style, remove_bg, pos_x, pos_y)
    else:
        print("Uso: python scripts/post_generator.py <pasta_ou_imagem> <titulo> <texto_apoio> [layout|X,Y] [overlay_color] [geo_style] [remove_bg] [pos_x] [pos_y]")


