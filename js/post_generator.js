/**
 * Motor Client-Side JavaScript de Geração de Posts Vetoriais 4:5 (SVG & PNG)
 * Totalmente desacoplado de dependências de servidor (Python / Node).
 */

const PostGenerator = (() => {

  const COLS_LIST = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J'];

  function escapeHTML(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function slugify(text) {
    if (!text) return 'post';
    const clean = text.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    const words = clean.toLowerCase().match(/\w+/g) || ['post'];
    return words.slice(0, 2).join('-');
  }

  function renderTextBox(textBoxStyle, cardX, cardY, cardW, cardH, overlayColor, boxFillMode = "default", boxGradDir = "top-down") {
    cardX = Math.round(cardX);
    cardY = Math.round(cardY);
    cardW = Math.round(cardW);
    cardH = Math.round(cardH);

    let gradDefs = "";
    let fillAttr = "";

    if (boxFillMode === "grad-black-trans" || boxFillMode === "grad-white-trans") {
      const stopColor = boxFillMode === "grad-black-trans" ? "#000000" : "#ffffff";
      const startOpacity = boxFillMode === "grad-black-trans" ? "0.92" : "0.95";

      let gCoords = 'x1="0%" y1="0%" x2="0%" y2="100%"';
      if (boxGradDir === "left-right") {
        gCoords = 'x1="0%" y1="0%" x2="100%" y2="0%"';
      } else if (boxGradDir === "right-left") {
        gCoords = 'x1="100%" y1="0%" x2="0%" y2="0%"';
      } else if (boxGradDir === "bottom-up") {
        gCoords = 'x1="0%" y1="100%" x2="0%" y2="0%"';
      }

      gradDefs = `<defs>
        <linearGradient id="boxGradient" ${gCoords}>
          <stop offset="0%" stop-color="${stopColor}" stop-opacity="${startOpacity}" />
          <stop offset="70%" stop-color="${stopColor}" stop-opacity="0.45" />
          <stop offset="100%" stop-color="${stopColor}" stop-opacity="0.0" />
        </linearGradient>
      </defs>`;
      fillAttr = 'fill="url(#boxGradient)"';
    } else if (boxFillMode === "solid") {
      fillAttr = `fill="${overlayColor}" fill-opacity="0.95"`;
    } else {
      fillAttr = `fill="${overlayColor}" fill-opacity="0.84"`;
    }

    if (textBoxStyle === "rect-glass") {
      return `<g>${gradDefs}<rect x="${cardX}" y="${cardY}" width="${cardW}" height="${cardH}" ${fillAttr} stroke="#eb8316" stroke-width="1.5" stroke-opacity="0.7" rx="18" /></g>`;
    } else if (textBoxStyle === "band-left") {
      const bx = 0;
      const bw = cardX + cardW + 30;
      return `<g>
        ${gradDefs}
        <rect x="${bx}" y="${cardY}" width="${bw}" height="${cardH}" ${fillAttr} />
        <line x1="${bx}" y1="${cardY}" x2="${bx}" y2="${cardY + cardH}" stroke="#eb8316" stroke-width="6" />
        <line x1="${bx}" y1="${cardY + cardH}" x2="${bx + bw}" y2="${cardY + cardH}" stroke="#eb8316" stroke-width="2" opacity="0.5" />
      </g>`;
    } else if (textBoxStyle === "badge") {
      const badgeY = cardY - 8;
      return `<g>
        ${gradDefs}
        <rect x="${cardX}" y="${cardY}" width="${cardW}" height="${cardH}" ${fillAttr} rx="14" />
        <rect x="${cardX + 24}" y="${badgeY}" width="90" height="16" fill="#eb8316" rx="8" />
      </g>`;
    } else if (textBoxStyle === "round-pill") {
      const rxVal = Math.min(Math.floor(cardH / 2), 45);
      return `<g>${gradDefs}<rect x="${cardX}" y="${cardY}" width="${cardW}" height="${cardH}" ${fillAttr} stroke="#eb8316" stroke-width="1.5" stroke-opacity="0.6" rx="${rxVal}" /></g>`;
    } else if (textBoxStyle === "no-box") {
      const bgRect = boxFillMode !== "default" ? `<rect x="${cardX}" y="${cardY}" width="${cardW}" height="${cardH}" ${fillAttr} rx="12" />` : "";
      return `<g>
        ${gradDefs}
        ${bgRect}
        <rect x="${cardX - 10}" y="${cardY - 10}" width="${cardW + 20}" height="${cardH + 20}" fill="url(#dotGrid)" opacity="0.3" />
      </g>`;
    } else { // corner-cut
      const cx2 = cardX + cardW;
      const cy2 = cardY + cardH;
      const cut = 32;
      return `<g>
        ${gradDefs}
        <polygon points="${cardX + cut},${cardY} ${cx2},${cardY} ${cx2},${cy2} ${cardX},${cy2} ${cardX},${cardY + cut}" ${fillAttr} />
        <line x1="${cardX + cut}" y1="${cardY}" x2="${cardX}" y2="${cardY + cut}" stroke="#eb8316" stroke-width="2" opacity="0.8" />
      </g>`;
    }
  }

  function generateSVG(config) {
    let {
      imageSrc = "",
      titleTop = "NOVO EQUIPAMENTO",
      supportText = "Alta precisão e eficiência para sua produção.",
      layout = "auto",
      overlayColor = "auto",
      geoStyle = "auto",
      textBoxStyle = "auto",
      overlayMode = "auto",
      boxFillMode = "default",
      boxGradDir = "top-down",
      posX = null,
      posY = null,
      posW = null,
      posH = null,
      imgOffsetX = 0,
      imgOffsetY = 0,
      imgZoom = 1.0
    } = config;

    imgOffsetX = parseFloat(imgOffsetX) || 0;
    imgOffsetY = parseFloat(imgOffsetY) || 0;
    imgZoom = parseFloat(imgZoom) || 1.0;

    // Resolução de estilo 'auto'
    if (!layout || layout === "auto") layout = "card-bottom";
    if (!geoStyle || geoStyle === "auto") geoStyle = "precision";
    if (!overlayColor || overlayColor === "auto") overlayColor = "#080c10";
    if (!overlayMode || overlayMode === "auto") overlayMode = "gradient";
    if (!textBoxStyle || textBoxStyle === "auto") textBoxStyle = "rect-glass";

    // Verifica coordenadas customizadas
    let customCoords = null;
    let customBox = null;

    if (posX !== null && posY !== null && posX !== "" && posY !== "") {
      customCoords = [parseFloat(posX), parseFloat(posY)];
      if (posW !== null && posH !== null && posW !== "" && posH !== "") {
        customBox = [parseFloat(posW), parseFloat(posH)];
      }
    } else if (layout && (layout.includes(",") || layout.includes(":"))) {
      const clean = layout.replace("pos:", "").replace("custom:", "");
      const parts = clean.split(",");
      if (parts.length >= 2) {
        customCoords = [parseFloat(parts[0]), parseFloat(parts[1])];
        if (parts.length >= 4) {
          customBox = [parseFloat(parts[2]), parseFloat(parts[3])];
        }
      }
    }

    const isLateral = (layout === "right" || layout === "left" || layout === "top-left") ||
      (customCoords && customCoords[0] > 300 && customCoords[1] < 600);
    const maxTitleChars = isLateral ? 18 : 28;

    // Processa linhas do título
    let titleMarkup = "";
    let barHeight = 55;
    const explicitLines = titleTop.split(/[\r\n|/]|<br\s*\/?>/i).map(l => l.trim()).filter(l => l);

    if (explicitLines.length > 1) {
      const tspans = explicitLines.map((line, i) => {
        const dy = i === 0 ? 0 : 62;
        const cls = i === explicitLines.length - 1 ? ' class="title-accent"' : '';
        return `<tspan x="0" dy="${dy}"${cls}>${escapeHTML(line)}</tspan>`;
      });
      titleMarkup = tspans.join('');
      barHeight = Math.max(55, explicitLines.length * 52 + (explicitLines.length - 1) * 10);
    } else {
      const words = titleTop.trim().split(/\s+/);
      if (words.length >= 4) {
        const fullLine1 = words.slice(0, -2).join(' ');
        if (fullLine1.length <= maxTitleChars) {
          const line1 = fullLine1;
          const line2 = words.slice(-2).join(' ');
          titleMarkup = `<tspan x="0" dy="0">${escapeHTML(line1)}</tspan><tspan x="0" dy="62" class="title-accent">${escapeHTML(line2)}</tspan>`;
          barHeight = 110;
        } else {
          const mid = Math.floor((words.length - 2) / 2);
          const line1 = words.slice(0, mid).join(' ');
          const line2 = words.slice(mid, -2).join(' ');
          const line3 = words.slice(-2).join(' ');
          titleMarkup = `<tspan x="0" dy="0">${escapeHTML(line1)}</tspan><tspan x="0" dy="62">${escapeHTML(line2)}</tspan><tspan x="0" dy="62" class="title-accent">${escapeHTML(line3)}</tspan>`;
          barHeight = 160;
        }
      } else if (words.length === 3) {
        const line1 = words[0];
        const line2 = `${words[1]} ${words[2]}`;
        titleMarkup = `<tspan x="0" dy="0">${escapeHTML(line1)}</tspan><tspan x="0" dy="62" class="title-accent">${escapeHTML(line2)}</tspan>`;
        barHeight = 110;
      } else if (words.length === 2) {
        titleMarkup = `<tspan x="0" dy="0">${escapeHTML(words[0])}</tspan><tspan x="0" dy="62" class="title-accent">${escapeHTML(words[1])}</tspan>`;
        barHeight = 110;
      } else {
        titleMarkup = `<tspan x="0" dy="0" class="title-accent">${escapeHTML(titleTop)}</tspan>`;
        barHeight = 55;
      }
    }

    // Processa texto de apoio (permite quebra por barra /, pipe |, Enter ou <br>)
    let supportLines = [];
    if (/[\r\n|/]|<br\s*\/?>/i.test(supportText)) {
      supportLines = supportText.split(/[\r\n|/]|<br\s*\/?>/i).map(l => l.trim()).filter(l => l);
    } else {
      const supportWords = supportText.trim().split(/\s+/);
      let currLine = [];
      const maxChars = isLateral ? 22 : 36;
      for (const w of supportWords) {
        if ([...currLine, w].join(' ').length <= maxChars) {
          currLine.push(w);
        } else {
          if (currLine.length) supportLines.push(currLine.join(' '));
          currLine = [w];
        }
      }
      if (currLine.length) supportLines.push(currLine.join(' '));
    }

    const supportMarkup = supportLines.map((line, i) =>
      `<tspan x="0" dy="${i === 0 ? 38 : 44}">${escapeHTML(line)}</tspan>`
    ).join('');

    // Ajuste da imagem de fundo
    let imgPreserveAspect = "xMidYMid slice";
    let imgXOffset = "0";
    if (layout === "left" || layout === "top-left") {
      imgPreserveAspect = "xMaxYMid slice";
    } else if (layout === "right") {
      imgPreserveAspect = "xMinYMid slice";
    }

    // Coordenadas da caixa de texto
    let cardX = 80, cardY = 690, cardW = 920, cardH = 340;
    let titleY = 760, titleTransform = "", dividerTransform = "", supportTransform = "";
    let rectX = 0, rectY = 650, rectW = 1080, rectH = 700;
    let gradCoords = 'x1="0%" y1="100%" x2="0%" y2="0%"';
    let barX = "-26";
    let geoPosX = 140, geoPosY = 660;

    const borderH = barHeight + 210 + (supportLines.length - 1) * 44;

    if (customCoords) {
      const [cxVal, cyVal] = customCoords;
      if (customBox) {
        cardW = customBox[0];
        cardH = Math.max(borderH, customBox[1]);
        cardX = cxVal;
        cardY = cyVal;
      } else {
        cardW = Math.min(1080 - cxVal, 680);
        cardX = cxVal;
        cardY = cyVal;
        cardH = borderH;
      }
      const textX = cardX + 40;
      titleY = cardY + 50;
      titleTransform = `translate(${textX}, ${titleY})`;
      dividerTransform = `translate(${textX}, ${titleY + barHeight + 25})`;
      supportTransform = `translate(${textX}, ${titleY + barHeight + 65})`;
      rectX = cardX; rectY = cardY; rectW = cardW; rectH = cardH;
      gradCoords = 'x1="0%" y1="0%" x2="100%" y2="0%"';
      geoPosX = Math.min(textX, 560); geoPosY = titleY;
    } else if (layout === "bottom" || layout === "card-bottom") {
      gradCoords = 'x1="0%" y1="100%" x2="0%" y2="0%"';
      rectX = 0; rectY = 650; rectW = 1080; rectH = 700;
      titleY = 760;
      titleTransform = `translate(140, ${titleY})`;
      dividerTransform = `translate(140, ${titleY + barHeight + 55})`;
      supportTransform = `translate(140, ${titleY + barHeight + 110})`;
      cardX = 80; cardY = 690; cardW = 920; cardH = Math.min(540, borderH + 50);
      geoPosX = 140; geoPosY = 660;
    } else if (layout === "left") {
      gradCoords = 'x1="0%" y1="0%" x2="100%" y2="0%"';
      rectX = 0; rectY = 0; rectW = 720; rectH = 1350;
      titleY = 310;
      titleTransform = `translate(100, ${titleY})`;
      dividerTransform = `translate(100, ${titleY + barHeight + 55})`;
      supportTransform = `translate(100, ${titleY + barHeight + 110})`;
      cardX = 40; cardY = 230; cardW = 660; cardH = Math.min(900, borderH + 50);
      geoPosX = 100; geoPosY = 210;
    } else if (layout === "right") {
      gradCoords = 'x1="100%" y1="0%" x2="0%" y2="0%"';
      rectX = 360; rectY = 0; rectW = 720; rectH = 1350;
      titleY = 310;
      titleTransform = `translate(410, ${titleY})`;
      dividerTransform = `translate(410, ${titleY + barHeight + 55})`;
      supportTransform = `translate(410, ${titleY + barHeight + 110})`;
      cardX = 370; cardY = 230; cardW = 660; cardH = Math.min(900, borderH + 50);
      geoPosX = 410; geoPosY = 210;
    } else if (layout === "center") {
      gradCoords = 'x1="50%" y1="100%" x2="50%" y2="0%"';
      rectX = 60; rectY = 450; rectW = 960; rectH = 840;
      titleY = 520;
      titleTransform = `translate(120, ${titleY})`;
      dividerTransform = `translate(120, ${titleY + barHeight + 55})`;
      supportTransform = `translate(120, ${titleY + barHeight + 110})`;
      cardX = 80; cardY = 440; cardW = 920; cardH = Math.min(750, borderH + 50);
      geoPosX = 120; geoPosY = 420;
    } else if (layout === "top-left") {
      gradCoords = 'x1="0%" y1="0%" x2="0%" y2="100%"';
      rectX = 0; rectY = 0; rectW = 720; rectH = 750;
      titleY = 180;
      titleTransform = `translate(100, ${titleY})`;
      dividerTransform = `translate(100, ${titleY + barHeight + 55})`;
      supportTransform = `translate(100, ${titleY + barHeight + 110})`;
      cardX = 40; cardY = 110; cardW = 660; cardH = Math.min(600, borderH + 50);
      geoPosX = 100; geoPosY = 90;
    }

    const borderRect = renderTextBox(textBoxStyle, cardX, cardY, cardW, cardH, overlayColor, boxFillMode, boxGradDir);

    let gradRect = "";
    if (geoStyle === "card" || customCoords || textBoxStyle !== "no-box") {
      gradRect = "";
    } else if (overlayMode === "solid") {
      gradRect = `<rect x="${rectX}" y="${rectY}" width="${rectW}" height="${rectH}" fill="${overlayColor}" fill-opacity="0.90" />`;
    } else {
      gradRect = `<rect x="${rectX}" y="${rectY}" width="${rectW}" height="${rectH}" fill="url(#mainGradient)" />`;
    }

    // Elementos Geométricos Decorativos (Foreground)
    let fgGeoElements = "";
    if (geoStyle === "precision") {
      fgGeoElements = `
      <!-- Estilo Precision -->
      <g opacity="0.45">
        <rect x="${geoPosX}" y="${geoPosY - 20}" width="240" height="40" fill="url(#dotGrid)" />
        <circle cx="${geoPosX + 450}" cy="${geoPosY + 120}" r="120" fill="none" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="6 8" />
        <circle cx="${geoPosX + 450}" cy="${geoPosY + 120}" r="80" fill="none" stroke="#414240" stroke-width="1" />
        <path d="M ${geoPosX + 450} ${geoPosY - 10} L ${geoPosX + 450} ${geoPosY + 250} M ${geoPosX + 320} ${geoPosY + 120} L ${geoPosX + 580} ${geoPosY + 120}" stroke="#eb8316" stroke-width="1" opacity="0.5" stroke-dasharray="2 4" />
        <polygon points="${geoPosX}, ${geoPosY - 35} ${geoPosX + 10}, ${geoPosY - 45} ${geoPosX + 20}, ${geoPosY - 35} ${geoPosX + 10}, ${geoPosY - 25}" fill="#eb8316" />
      </g>`;
    } else if (geoStyle === "frame") {
      fgGeoElements = `
      <!-- Estilo Frame -->
      <g opacity="0.6">
        <path d="M 60 100 L 60 60 L 100 60" stroke="#eb8316" stroke-width="3" fill="none" />
        <path d="M 1020 100 L 1020 60 L 980 60" stroke="#eb8316" stroke-width="3" fill="none" />
        <path d="M 60 1250 L 60 1290 L 100 1290" stroke="#eb8316" stroke-width="3" fill="none" />
        <path d="M 1020 1250 L 1020 1290 L 980 1290" stroke="#eb8316" stroke-width="3" fill="none" />
        <rect x="${geoPosX}" y="${geoPosY - 30}" width="180" height="20" fill="url(#dotGrid)" opacity="0.7" />
      </g>`;
    } else if (geoStyle === "card") {
      const dotX = Math.floor(cardX + 30);
      const dotY = Math.floor(cardY + 30);
      fgGeoElements = `
      <!-- Estilo Glass Card Dots -->
      <g>
        <circle cx="${dotX}" cy="${dotY}" r="5" fill="#eb8316" opacity="0.9" />
        <circle cx="${dotX + 22}" cy="${dotY}" r="5" fill="#414240" opacity="0.8" />
        <circle cx="${dotX + 44}" cy="${dotY}" r="5" fill="#414240" opacity="0.8" />
      </g>`;
    } else if (geoStyle === "tech-hex") {
      fgGeoElements = `
      <!-- Estilo Tech Hex -->
      <g opacity="0.55">
        <polygon points="${geoPosX},${geoPosY - 35} ${geoPosX + 25},${geoPosY - 20} ${geoPosX + 25},${geoPosY + 10} ${geoPosX},${geoPosY + 25} ${geoPosX - 25},${geoPosY + 10} ${geoPosX - 25},${geoPosY - 20}" fill="none" stroke="#eb8316" stroke-width="2" />
        <line x1="${geoPosX + 35}" y1="${geoPosY - 5}" x2="${geoPosX + 320}" y2="${geoPosY - 5}" stroke="#eb8316" stroke-width="1.5" stroke-dasharray="8 6" />
      </g>`;
    } else if (geoStyle === "minimal-dots") {
      fgGeoElements = `
      <!-- Estilo Minimal Dots -->
      <g opacity="0.6">
        <rect x="${geoPosX}" y="${geoPosY - 30}" width="220" height="24" fill="url(#dotGrid)" opacity="0.8" />
        <polygon points="${geoPosX + 240},${geoPosY - 30} ${geoPosX + 255},${geoPosY - 15} ${geoPosX + 240},${geoPosY}" fill="#eb8316" />
      </g>`;
    } else { // lines / default
      fgGeoElements = `
      <!-- Estilo Minimal Lines -->
      <g opacity="0.5">
        <line x1="${geoPosX}" y1="${geoPosY - 20}" x2="${geoPosX + 300}" y2="${geoPosY - 20}" stroke="#eb8316" stroke-width="2" stroke-dasharray="12 6" />
        <line x1="${geoPosX}" y1="${geoPosY - 12}" x2="${geoPosX + 180}" y2="${geoPosY - 12}" stroke="#414240" stroke-width="1.5" />
        <rect x="${geoPosX + 310}" y="${geoPosY - 23}" width="6" height="6" fill="#eb8316" />
      </g>`;
    }

    const mainTextColor = boxFillMode === "grad-white-trans" ? "#111111" : "#dcdcdc";

    const imageElement = imageSrc ? `<g clip-path="url(#bgFrameClip)">
    <g transform="translate(${imgOffsetX}, ${imgOffsetY}) scale(${imgZoom})" transform-origin="540 675">
      <image href="${imageSrc}" x="${imgXOffset}" y="0" width="1080" height="1350" preserveAspectRatio="${imgPreserveAspect}" />
    </g>
  </g>` : `<rect width="1080" height="1350" fill="#121822" />`;

    return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1350" width="100%" height="100%">
  <defs>
    <clipPath id="bgFrameClip">
      <rect x="0" y="0" width="1080" height="1350" />
    </clipPath>

    <style>
      @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800;900&amp;display=swap');
      
      .title-text {
        font-family: 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 52px;
        font-weight: 800;
        line-height: 1.15;
        fill: ${mainTextColor};
      }
      
      .title-accent {
        fill: #eb8316;
      }
      
      .support-text {
        font-family: 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 34px;
        font-weight: 500;
        line-height: 1.42;
        fill: ${mainTextColor};
      }
    </style>
    
    <pattern id="dotGrid" x="0" y="0" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="3" cy="3" r="1.5" fill="#eb8316" opacity="0.4" />
    </pattern>

    <linearGradient id="mainGradient" ${gradCoords}>
      <stop offset="0%" stop-color="${overlayColor}" stop-opacity="0.98" />
      <stop offset="50%" stop-color="${overlayColor}" stop-opacity="0.92" />
      <stop offset="75%" stop-color="${overlayColor}" stop-opacity="0.75" />
      <stop offset="90%" stop-color="${overlayColor}" stop-opacity="0.35" />
      <stop offset="100%" stop-color="${overlayColor}" stop-opacity="0.0" />
    </linearGradient>

    <filter id="dropShadow" x="-10%" y="-10%" width="130%" height="130%">
      <feDropShadow dx="0" dy="4" stdDeviation="12" flood-color="#000000" flood-opacity="0.65" />
    </filter>
  </defs>

  ${imageElement}
  ${gradRect}
  ${borderRect}
  ${fgGeoElements}

  <g filter="url(#dropShadow)">
    <g transform="${titleTransform}">
      <rect x="${barX}" y="10" width="6" height="${barHeight}" fill="#eb8316" rx="3" />
      <text x="0" y="56" class="title-text">
        ${titleMarkup}
      </text>
    </g>

    <g transform="${dividerTransform}">
      <line x1="0" y1="0" x2="560" y2="0" stroke="#414240" stroke-width="2" opacity="0.8" />
      <line x1="0" y1="0" x2="120" y2="0" stroke="#eb8316" stroke-width="4" stroke-linecap="round" />
      <polygon points="120,-4 128,0 120,4 112,0" fill="#eb8316" />
    </g>

    <g transform="${supportTransform}">
      <text x="0" y="0" class="support-text">
        ${supportMarkup}
      </text>
    </g>
  </g>
</svg>`;
  }

  /**
   * Garante que a fonte Poppins seja completamente baixada e renderizada pelo navegador
   * antes de realizar a exportação para o Canvas PNG.
   */
  async function ensureFontsLoaded() {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    if (document.fonts && document.fonts.load) {
      try {
        await Promise.all([
          document.fonts.load('500 34px Poppins'),
          document.fonts.load('800 52px Poppins')
        ]);
      } catch (e) {
        console.warn('[Aviso] Checagem de carregamento da fonte Poppins:', e);
      }
    }
    // Tempo adicional de buffer (500ms) para rasterização completa no canvas
    await new Promise(r => setTimeout(r, 500));
  }

  /**
   * Exporta a string SVG diretamente para um arquivo PNG em alta definição (1080x1350)
   * sem necessitar de backend Playwright/Node.
   */
  async function exportSVGToPNG(svgString, titleText = "post") {
    await ensureFontsLoaded();

    const fileName = `${new Date().toISOString().slice(0, 10)}-${slugify(titleText)}.png`;
    const blob = new Blob([svgString], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(blob);

    return new Promise((resolve, reject) => {
      const img = new Image();
      img.crossOrigin = 'anonymous';

      img.onload = () => {
        const canvas = document.createElement('canvas');
        canvas.width = 1080;
        canvas.height = 1350;
        const ctx = canvas.getContext('2d');

        ctx.imageSmoothingEnabled = true;
        ctx.imageSmoothingQuality = 'high';

        ctx.drawImage(img, 0, 0, 1080, 1350);
        URL.revokeObjectURL(url);

        canvas.toBlob((pngBlob) => {
          if (!pngBlob) {
            reject(new Error('Falha ao gerar blob do Canvas'));
            return;
          }
          const pngUrl = URL.createObjectURL(pngBlob);
          const a = document.createElement('a');
          a.href = pngUrl;
          a.download = fileName;
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          setTimeout(() => URL.revokeObjectURL(pngUrl), 1000);
          resolve();
        }, 'image/png', 1.0);
      };

      img.onerror = (err) => {
        URL.revokeObjectURL(url);
        reject(err);
      };

      img.src = url;
    });
  }

  return {
    COLS_LIST,
    generateSVG,
    exportSVGToPNG,
    ensureFontsLoaded,
    slugify
  };
})();
