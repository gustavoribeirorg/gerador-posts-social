# Technical Design Spec: Text Box Gradient Overlay Options

**Date**: 2026-07-28  
**Topic**: Text Box Gradient Overlay (Black to Transparent / White to Transparent) & Direction Options  
**Status**: Approved by User  

---

## 1. Overview
This specification details the addition of a custom gradient background overlay feature for text box containers in 4:5 SVG social media post generation. Users can select either a **Black-to-Transparent** (`grad-black-trans`) or **White-to-Transparent** (`grad-white-trans`) gradient fill for any chosen text box style (`rect-glass`, `band-left`, `badge`, `round-pill`, `no-box`, `corner-cut`), along with a directional flow (`top-down`, `bottom-up`, `left-right`, `right-left`).

---

## 2. Requirements & Behavior

### 2.1 Backend Options (`post_generator.py`)
- New parameter `box_fill_mode`:
  - `default`: Semi-transparent dark overlay (original glassmorphism behavior).
  - `grad-black-trans`: Linear gradient from `#000000` (opacity 0.92) to `#000000` (opacity 0.0).
  - `grad-white-trans`: Linear gradient from `#ffffff` (opacity 0.95) to `#ffffff` (opacity 0.0).
  - `solid`: Solid opaque background fill using `overlay_color`.
- New parameter `box_grad_dir`:
  - `top-down` (default): Gradient flows vertically from top (high opacity) to bottom (transparent).
  - `bottom-up`: Gradient flows vertically from bottom (high opacity) to top (transparent).
  - `left-right`: Gradient flows horizontally from left (high opacity) to right (transparent).
  - `right-left`: Gradient flows horizontally from right (high opacity) to left (transparent).

### 2.2 Text Legibility & Contrast Adjustment
- When `box_fill_mode` is `grad-white-trans`, text color defaults to dark `#111111` for title and body text to maintain high contrast legibility over white gradient regions.
- When `box_fill_mode` is `grad-black-trans` or `default` / `solid`, text color retains platinum grey `#dcdcdc` with orange `#eb8316` accents.

### 2.3 SVG Generation Logic
- In `render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)`:
  - Generates SVG `<defs>` entry `<linearGradient id="boxGradient" ...>` mapping gradient coordinates `(x1, y1, x2, y2)` based on `box_grad_dir`.
  - Replaces `fill="{overlay_color}"` with `fill="url(#boxGradient)"` when a gradient fill mode is active.

### 2.4 Web Server & API Updates (`web_server.py`)
- Endpoints `/api/generate_post` and `/api/update_post_live` will parse `box_fill_mode` and `box_grad_dir` from request payload and pass them to `post_generator.py`.

### 2.5 Web Interface UI (`scripts/web/index.html`)
- In **Card 3: Estilo da Caixa de Texto & Decorações**:
  - Add **Preenchimento da Caixa de Texto (Fundo)** dropdown (`#select-box-fill-mode`) with options:
    - Glassmorphism (Padrão)
    - Degradê Preto ➔ Transparente (`grad-black-trans`)
    - Degradê Branco ➔ Transparente (`grad-white-trans`)
    - Cor Sólida (`solid`)
  - Add **Direção do Degradê** dropdown (`#select-box-grad-dir`) with options:
    - De Cima para Baixo (`top-down`)
    - Da Esquerda para a Direita (`left-right`)
    - Da Direita para a Esquerda (`right-left`)
    - De Baixo para Cima (`bottom-up`)
- Include the selected values in both live preview updates and full post generation requests.

---

## 3. Verification Plan
1. Test post generation via python CLI with `box_fill_mode="grad-black-trans"` and `box_fill_mode="grad-white-trans"`.
2. Test live SVG update endpoint via Web UI with custom coordinates and gradient fill modes.
3. Open generated SVG files in the IDE editor via `view_file` to visually verify contrast and smooth gradient rendering.
