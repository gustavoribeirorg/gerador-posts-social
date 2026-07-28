# Text Box Gradient Overlay Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add black-to-transparent (`grad-black-trans`) and white-to-transparent (`grad-white-trans`) gradient fill options and gradient direction controls (`top-down`, `bottom-up`, `left-right`, `right-left`) for selected text box regions in 4:5 SVG post generation.

**Architecture:** Extend SVG generation in `post_generator.py` to create dynamic `<linearGradient>` elements based on `box_fill_mode` and `box_grad_dir` for text box rects. Update `web_server.py` API handlers to pass parameters and add UI selectors in `scripts/web/index.html`.

**Tech Stack:** Python 3, SVG (Linear Gradient & Text contrast styling), HTML5/JavaScript (Vanilla Web Interface).

## Global Constraints
- Preserve existing Poppins font, brand colors (`#eb8316`, `#dcdcdc`), and current text box styles (`rect-glass`, `band-left`, `badge`, `round-pill`, `no-box`, `corner-cut`).
- Ensure dark contrast (#111111) text is used automatically when `grad-white-trans` is selected so white gradient background regions remain 100% legibile.
- Always view generated SVG files with `view_file` upon test generation.

---

### Task 1: Extend `post_generator.py` SVG Text Box Gradient & Direction Rendering

**Files:**
- Modify: `scripts/post_generator.py`

**Interfaces:**
- Produces: `render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode, box_grad_dir)`
- Produces: `build_post(..., box_fill_mode="default", box_grad_dir="top-down")`

- [ ] **Step 1: Update `render_text_box` and `build_post` parameters and gradient definition logic**

In `scripts/post_generator.py`, update `render_text_box` signature and implementation:
```python
def render_text_box(text_box_style, card_x, card_y, card_w, card_h, overlay_color, box_fill_mode="default", box_grad_dir="top-down"):
    card_x = int(card_x)
    card_y = int(card_y)
    card_w = int(card_w)
    card_h = int(card_h)
    
    fill_attr = f'fill="{overlay_color}"'
    gradient_def = ""
    
    if box_fill_mode in ("grad-black-trans", "grad-white-trans"):
        fill_attr = 'fill="url(#boxGradient)"'
        stop_color = "#000000" if box_fill_mode == "grad-black-trans" else "#ffffff"
        start_opacity = "0.92" if box_fill_mode == "grad-black-trans" else "0.95"
        
        # Determine gradient coordinates based on box_grad_dir
        if box_grad_dir == "left-right":
            g_coords = 'x1="0%" y1="0%" x2="100%" y2="0%"'
        elif box_grad_dir == "right-left":
            g_coords = 'x1="100%" y1="0%" x2="0%" y2="0%"'
        elif box_grad_dir == "bottom-up":
            g_coords = 'x1="0%" y1="100%" x2="0%" y2="0%"'
        else: # top-down (default)
            g_coords = 'x1="0%" y1="0%" x2="0%" y2="100%"'
            
        gradient_def = f'''<linearGradient id="boxGradient" {g_coords}>
      <stop offset="0%" stop-color="{stop_color}" stop-opacity="{start_opacity}" />
      <stop offset="70%" stop-color="{stop_color}" stop-opacity="0.45" />
      <stop offset="100%" stop-color="{stop_color}" stop-opacity="0.0" />
    </linearGradient>'''
    elif box_fill_mode == "solid":
        fill_attr = f'fill="{overlay_color}" fill-opacity="1.0"'

    # Render SVG rect with fill_attr and gradient_def
    # ...
```

- [ ] **Step 2: Update `build_post` function to accept `box_fill_mode` and `box_grad_dir` and adjust text color for white gradient**

When `box_fill_mode == "grad-white-trans"`, set `text_color_class` to dark fill (`fill="#111111"`).

- [ ] **Step 3: Test SVG generation via Python command**

Run: `python scripts/post_generator.py fresadora "Precisao Absoluta" "Usinagem CNC de alta performance" 100,100,600,400 auto precision false`
Expected: Successfully generates SVG file in `svg/` directory.

- [ ] **Step 4: Commit Task 1**

```bash
git add scripts/post_generator.py
git commit -m "feat: add box_fill_mode and box_grad_dir support to SVG post generator"
```

---

### Task 2: Update API Server `web_server.py` Handler

**Files:**
- Modify: `scripts/web_server.py`

- [ ] **Step 1: Parse `box_fill_mode` and `box_grad_dir` in `/api/generate_post` and `/api/update_post_live`**

In `scripts/web_server.py`:
```python
box_fill_mode = data.get("box_fill_mode", "default")
box_grad_dir = data.get("box_grad_dir", "top-down")
```
Pass `box_fill_mode=box_fill_mode` and `box_grad_dir=box_grad_dir` to `build_post(...)`.

- [ ] **Step 2: Commit Task 2**

```bash
git add scripts/web_server.py
git commit -m "feat: parse box_fill_mode and box_grad_dir in web server API endpoints"
```

---

### Task 3: Add UI Controls in `scripts/web/index.html`

**Files:**
- Modify: `scripts/web/index.html`

- [ ] **Step 1: Add Dropdowns for Preenchimento da Caixa and Direção do Degradê in Card 3**

Add `<select id="select-box-fill-mode">` with:
- Glassmorphism (Padrão) (`default`)
- Degradê Preto ➔ Transparente (`grad-black-trans`)
- Degradê Branco ➔ Transparente (`grad-white-trans`)
- Cor Sólida (`solid`)

Add `<select id="select-box-grad-dir">` with:
- De Cima para Baixo (`top-down`)
- Da Esquerda para a Direita (`left-right`)
- Da Direita para a Esquerda (`right-left`)
- De Baixo para Cima (`bottom-up`)

- [ ] **Step 2: Pass values in `generatePost()` and `updateLivePostTextAndBox()` payload**

In JavaScript payload creation:
```javascript
box_fill_mode: document.getElementById('select-box-fill-mode').value,
box_grad_dir: document.getElementById('select-box-grad-dir').value,
```

- [ ] **Step 3: Test Web Interface locally**

- [ ] **Step 4: Commit Task 3**

```bash
git add scripts/web/index.html
git commit -m "feat: add text box fill mode and gradient direction UI controls"
```
