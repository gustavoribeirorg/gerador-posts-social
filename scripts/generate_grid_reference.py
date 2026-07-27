import os
import sys
import base64

def generate_grid_svg(image_path=None, output_svg="grid_reference.svg"):
    """
    Gera um SVG de referência com grid coordenado (linhas horizontais de 100 em 100px e colunas de A a J).
    Se uma imagem for fornecida, ela é exibida ao fundo.
    """
    img_embed = ""
    if image_path and os.path.exists(image_path):
        with open(image_path, "rb") as f:
            b64_data = base64.b64encode(f.read()).decode("utf-8")
        img_embed = f'<image href="data:image/jpeg;base64,{b64_data}" width="1080" height="1350" preserveAspectRatio="xMidYMid slice" opacity="0.6" />'

    cols = [
        ('A', 100), ('B', 200), ('C', 300), ('D', 400), ('E', 500),
        ('F', 600), ('G', 700), ('H', 800), ('I', 900), ('J', 1000)
    ]
    
    rows = [
        (1, 100), (2, 200), (3, 300), (4, 400), (5, 500), (6, 600), (7, 700),
        (8, 800), (9, 900), (10, 1000), (11, 1100), (12, 1200), (13, 1300)
    ]

    v_lines = []
    col_labels_top = []
    col_labels_bot = []
    
    for label, x in cols:
        # Linha vertical principal
        v_lines.append(f'<line x1="{x}" y1="0" x2="{x}" y2="1350" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.75" />')
        # Labels topo e base
        col_labels_top.append(f'''
        <g transform="translate({x}, 40)">
          <rect x="-35" y="-20" width="70" height="30" rx="6" fill="#080c10" opacity="0.9" stroke="#eb8316" stroke-width="1" />
          <text x="0" y="0" font-family="'Poppins', sans-serif" font-size="14" font-weight="700" fill="#eb8316" text-anchor="middle" dominant-baseline="middle">{label} ({x})</text>
        </g>''')
        col_labels_bot.append(f'''
        <g transform="translate({x}, 1310)">
          <rect x="-35" y="-15" width="70" height="28" rx="6" fill="#080c10" opacity="0.9" stroke="#eb8316" stroke-width="1" />
          <text x="0" y="0" font-family="'Poppins', sans-serif" font-size="14" font-weight="700" fill="#eb8316" text-anchor="middle" dominant-baseline="middle">{label} ({x})</text>
        </g>''')

    h_lines = []
    row_labels_left = []
    row_labels_right = []
    
    for idx, y in rows:
        # Linha horizontal principal
        h_lines.append(f'<line x1="0" y1="{y}" x2="1080" y2="{y}" stroke="#00d2ff" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.75" />')
        # Labels esquerda e direita
        row_labels_left.append(f'''
        <g transform="translate(45, {y})">
          <rect x="-35" y="-14" width="70" height="28" rx="6" fill="#080c10" opacity="0.9" stroke="#00d2ff" stroke-width="1" />
          <text x="0" y="0" font-family="'Poppins', sans-serif" font-size="13" font-weight="700" fill="#00d2ff" text-anchor="middle" dominant-baseline="middle">{idx} [{y}]</text>
        </g>''')
        row_labels_right.append(f'''
        <g transform="translate(1035, {y})">
          <rect x="-35" y="-14" width="70" height="28" rx="6" fill="#080c10" opacity="0.9" stroke="#00d2ff" stroke-width="1" />
          <text x="0" y="0" font-family="'Poppins', sans-serif" font-size="13" font-weight="700" fill="#00d2ff" text-anchor="middle" dominant-baseline="middle">{idx} [{y}]</text>
        </g>''')

    # Pontos de interseção com coordenadas (X,Y)
    intersections = []
    for label, x in cols:
        for idx, y in rows:
            intersections.append(f'''
            <g transform="translate({x}, {y})">
              <circle cx="0" cy="0" r="3" fill="#ffffff" stroke="#080c10" stroke-width="1" />
            </g>''')

    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1350" width="100%" height="100%">
  <defs>
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800&amp;display=swap');
    </style>
  </defs>

  <!-- Fundo Sólido Escuro se não houver imagem -->
  <rect width="1080" height="1350" fill="#0c1017" />
  
  <!-- Imagem de Fundo (opcional) -->
  {img_embed}

  <!-- Grid de Linhas Verticais (Laranja) -->
  <g>
    {"".join(v_lines)}
  </g>

  <!-- Grid de Linhas Horizontais (Ciano) -->
  <g>
    {"".join(h_lines)}
  </g>

  <!-- Interseções -->
  <g>
    {"".join(intersections)}
  </g>

  <!-- Marcadores da Coluna (Topo) -->
  <g>
    {"".join(col_labels_top)}
  </g>

  <!-- Marcadores da Coluna (Base) -->
  <g>
    {"".join(col_labels_bot)}
  </g>

  <!-- Marcadores de Linha (Esquerda) -->
  <g>
    {"".join(row_labels_left)}
  </g>

  <!-- Marcadores de Linha (Direita) -->
  <g>
    {"".join(row_labels_right)}
  </g>

  <!-- Legenda Informativa no Topo -->
  <g transform="translate(540, 85)">
    <rect x="-260" y="-18" width="520" height="36" rx="18" fill="#080c10" opacity="0.95" stroke="#eb8316" stroke-width="1.5" />
    <text x="0" y="2" font-family="'Poppins', sans-serif" font-size="15" font-weight="700" fill="#ffffff" text-anchor="middle" dominant-baseline="middle">MAPA DE POSICIONAMENTO SVG (1080 x 1350px)</text>
  </g>
</svg>'''

    with open(output_svg, "w", encoding="utf-8") as f:
        f.write(svg_content)
        
    print(f"[OK] Mapa de referência SVG salvo com sucesso: {output_svg}")
    return output_svg

if __name__ == "__main__":
    img_arg = sys.argv[1] if len(sys.argv) > 1 else None
    out_arg = sys.argv[2] if len(sys.argv) > 2 else "grid_reference.svg"
    generate_grid_svg(img_arg, out_arg)
