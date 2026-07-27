import os
import base64
import io
import asyncio
from PIL import Image
from playwright.async_api import async_playwright

img = Image.open('resinas/_MG_8937.jpg')
target_w = 1080
target_h = int(img.height * (1080 / img.width))
img_resized = img.resize((target_w, target_h), Image.Resampling.LANCZOS)

buf = io.BytesIO()
img_resized.save(buf, format='JPEG', quality=88)
b64_data = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode('utf-8')

svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1350" width="100%" height="100%">
  <defs>
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&amp;display=swap');
      
      .badge-text {{
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        font-size: 15px;
        font-weight: 700;
        letter-spacing: 2px;
        fill: #eb8316;
      }}
      
      .title-text {{
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        font-size: 56px;
        font-weight: 800;
        line-height: 1.15;
        fill: #dcdcdc;
      }}
      
      .title-accent {{
        fill: #eb8316;
      }}
      
      .support-text {{
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        font-size: 24px;
        font-weight: 400;
        line-height: 1.6;
        fill: #dcdcdc;
      }}
      
      .card-title {{
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        font-size: 18px;
        font-weight: 700;
        fill: #dcdcdc;
      }}

      .card-sub {{
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        font-size: 14px;
        font-weight: 400;
        fill: #dcdcdc;
        opacity: 0.75;
      }}
    </style>
    
    <linearGradient id="rightToLeftGradient" x1="100%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.94" />
      <stop offset="35%" stop-color="#000000" stop-opacity="0.82" />
      <stop offset="60%" stop-color="#000000" stop-opacity="0.55" />
      <stop offset="85%" stop-color="#000000" stop-opacity="0.20" />
      <stop offset="100%" stop-color="#000000" stop-opacity="0.0" />
    </linearGradient>

    <linearGradient id="verticalVignette" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.35" />
      <stop offset="25%" stop-color="#000000" stop-opacity="0.0" />
      <stop offset="75%" stop-color="#000000" stop-opacity="0.0" />
      <stop offset="100%" stop-color="#000000" stop-opacity="0.45" />
    </linearGradient>

    <filter id="dropShadow" x="-10%" y="-10%" width="130%" height="130%">
      <feDropShadow dx="0" dy="4" stdDeviation="10" flood-color="#000000" flood-opacity="0.6" />
    </filter>
    
    <filter id="orangeGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="2" stdDeviation="6" flood-color="#eb8316" flood-opacity="0.4" />
    </filter>
  </defs>

  <image href="{b64_data}" xlink:href="{b64_data}" x="0" y="0" width="1080" height="1350" preserveAspectRatio="xMidYMid slice" />
  <rect x="0" y="0" width="1080" height="1350" fill="url(#verticalVignette)" />
  <rect x="0" y="0" width="1080" height="1350" fill="url(#rightToLeftGradient)" />
  <rect x="1040" y="120" width="4" height="1110" fill="#eb8316" rx="2" opacity="0.85" />

  <g filter="url(#dropShadow)">
    <g transform="translate(480, 160)">
      <rect x="0" y="0" width="290" height="42" rx="21" fill="#414240" opacity="0.9" />
      <circle cx="22" cy="21" r="5" fill="#eb8316" filter="url(#orangeGlow)" />
      <text x="38" y="26" class="badge-text">CONTROLE DE QUALIDADE</text>
    </g>

    <g transform="translate(480, 290)">
      <rect x="-24" y="10" width="6" height="160" fill="#eb8316" rx="3" />
      <text x="0" y="48" class="title-text">
        <tspan x="0" dy="0">Fabricação</tspan>
        <tspan x="0" dy="64">própria de</tspan>
        <tspan x="0" dy="64" class="title-accent">resinas</tspan>
      </text>
    </g>

    <g transform="translate(480, 550)">
      <line x1="0" y1="0" x2="480" y2="0" stroke="#414240" stroke-width="2" opacity="0.8" />
      <line x1="0" y1="0" x2="100" y2="0" stroke="#eb8316" stroke-width="4" stroke-linecap="round" />
    </g>

    <g transform="translate(480, 610)">
      <text x="0" y="0" class="support-text">
        <tspan x="0" dy="28">O controle total sobre a</tspan>
        <tspan x="0" dy="40">produção garante lotes</tspan>
        <tspan x="0" dy="40">consistentes e</tspan>
        <tspan x="0" dy="40">repetibilidade na</tspan>
        <tspan x="0" dy="40">impressão.</tspan>
      </text>
    </g>

    <g transform="translate(480, 910)">
      <g transform="translate(0, 0)">
        <rect x="0" y="0" width="460" height="90" rx="16" fill="#414240" opacity="0.82" />
        <rect x="0" y="0" width="460" height="90" rx="16" fill="none" stroke="#eb8316" stroke-width="1.5" opacity="0.6" />
        <rect x="20" y="20" width="50" height="50" rx="12" fill="#eb8316" opacity="0.15" />
        <circle cx="45" cy="45" r="7" fill="#eb8316" />
        <circle cx="45" cy="45" r="14" fill="none" stroke="#eb8316" stroke-width="2" opacity="0.8" />
        <text x="88" y="42" class="card-title">Lotes Consistentes</text>
        <text x="88" y="64" class="card-sub">Formulação técnica e homogênea</text>
      </g>

      <g transform="translate(0, 110)">
        <rect x="0" y="0" width="460" height="90" rx="16" fill="#414240" opacity="0.82" />
        <rect x="0" y="0" width="460" height="90" rx="16" fill="none" stroke="#dcdcdc" stroke-width="1" opacity="0.25" />
        <rect x="20" y="20" width="50" height="50" rx="12" fill="#eb8316" opacity="0.15" />
        <path d="M35 48L45 53L55 48M35 43L45 48L55 43M45 37L55 42L45 47L35 42Z" fill="none" stroke="#eb8316" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
        <text x="88" y="42" class="card-title">Alta Repetibilidade</text>
        <text x="88" y="64" class="card-sub">Resultados precisos a cada impressão</text>
      </g>
    </g>
  </g>
</svg>'''

svg_file = '2026-07-23-fabricacao-propria.svg'
png_file = '2026-07-23-fabricacao-propria.png'

with open(svg_file, 'w', encoding='utf-8') as f:
    f.write(svg_content)

async def render():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        await pg.goto(f'file:///' + os.path.abspath(svg_file))
        await pg.screenshot(path=png_file)
        await b.close()

asyncio.run(render())
print('Reverted SVG and PNG to original version successfully!')
