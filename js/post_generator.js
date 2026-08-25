/**
 * Motor Client-Side JavaScript de Geração de Posts Vetoriais 4:5 (SVG & PNG)
 * Totalmente desacoplado de dependências de servidor (Python / Node).
 */

const PostGenerator = (() => {

  const COLS_LIST = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T'];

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

  function renderTextBox(textBoxStyle, cardX, cardY, cardW, cardH, overlayColor, boxFillMode = "default", boxGradDir = "top-down", accentColor = "#eb8316") {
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
      return `<g>${gradDefs}<rect x="${cardX}" y="${cardY}" width="${cardW}" height="${cardH}" ${fillAttr} stroke="${accentColor}" stroke-width="1.5" stroke-opacity="0.7" rx="18" /></g>`;
    } else if (textBoxStyle === "band-left") {
      const bx = cardX;
      const bw = cardW;
      return `<g>
        ${gradDefs}
        <rect x="${bx}" y="${cardY}" width="${bw}" height="${cardH}" ${fillAttr} />
        <line x1="${bx}" y1="${cardY}" x2="${bx}" y2="${cardY + cardH}" stroke="${accentColor}" stroke-width="6" />
        <line x1="${bx}" y1="${cardY + cardH}" x2="${bx + bw}" y2="${cardY + cardH}" stroke="${accentColor}" stroke-width="2" opacity="0.5" />
      </g>`;
    } else if (textBoxStyle === "badge") {
      const badgeY = cardY - 8;
      return `<g>
        ${gradDefs}
        <rect x="${cardX}" y="${cardY}" width="${cardW}" height="${cardH}" ${fillAttr} rx="14" />
        <rect x="${cardX + 24}" y="${badgeY}" width="90" height="16" fill="${accentColor}" rx="8" />
      </g>`;
    } else if (textBoxStyle === "round-pill") {
      const rxVal = Math.min(Math.floor(cardH / 2), 45);
      return `<g>${gradDefs}<rect x="${cardX}" y="${cardY}" width="${cardW}" height="${cardH}" ${fillAttr} stroke="${accentColor}" stroke-width="1.5" stroke-opacity="0.6" rx="${rxVal}" /></g>`;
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
        <line x1="${cardX + cut}" y1="${cardY}" x2="${cardX}" y2="${cardY + cut}" stroke="${accentColor}" stroke-width="2" opacity="0.8" />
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
      accentColor = "#eb8316",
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
    if (!accentColor || accentColor === "auto") accentColor = "#eb8316";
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

    const dividerWidth = Math.max(100, Math.min(560, Math.round(cardW - 80)));
    const accentLineWidth = Math.min(120, Math.max(40, Math.round(dividerWidth * 0.25)));

    const borderRect = renderTextBox(textBoxStyle, cardX, cardY, cardW, cardH, overlayColor, boxFillMode, boxGradDir, accentColor);

    let gradRect = "";
    if (textBoxStyle !== "no-box") {
      gradRect = "";
    } else if (overlayMode === "solid") {
      gradRect = `<rect x="${rectX}" y="${rectY}" width="${rectW}" height="${rectH}" fill="${overlayColor}" fill-opacity="0.90" />`;
    } else if (overlayMode === "card-glass") {
      gradRect = `<g>
        <rect x="${rectX}" y="${rectY}" width="${rectW}" height="${rectH}" fill="${overlayColor}" fill-opacity="0.62" stroke="rgba(255, 255, 255, 0.20)" stroke-width="1.5" rx="16" />
        <rect x="${rectX + 2}" y="${rectY + 2}" width="${rectW - 4}" height="${rectH - 4}" fill="none" stroke="rgba(255, 255, 255, 0.08)" rx="14" />
      </g>`;
    } else {
      gradRect = `<rect x="${rectX}" y="${rectY}" width="${rectW}" height="${rectH}" fill="url(#mainGradient)" />`;
    }

    // Elementos Geométricos Decorativos (Foreground: Cantos Opostos Dentro do Container de Texto)
    let fgGeoElements = "";

    const tlX = Math.round(cardX);
    const tlY = Math.round(cardY);
    const brX = Math.round(cardX + cardW);
    const brY = Math.round(cardY + cardH);

    if (geoStyle === "precision") {
      fgGeoElements = `
      <!-- Estilo Precision (Container de Texto) -->
      <g opacity="0.7">
        <!-- Topo Esquerdo da Caixa -->
        <g transform="translate(${tlX + 25}, ${tlY + 25})">
          <circle cx="0" cy="0" r="18" fill="none" stroke="${accentColor}" stroke-width="1.5" stroke-dasharray="3 3" />
          <circle cx="0" cy="0" r="10" fill="none" stroke="rgba(255,255,255,0.3)" stroke-width="1" />
          <circle cx="0" cy="0" r="2.5" fill="${accentColor}" />
          <line x1="0" y1="-26" x2="0" y2="26" stroke="${accentColor}" stroke-width="1" opacity="0.6" />
          <line x1="-26" y1="0" x2="26" y2="0" stroke="${accentColor}" stroke-width="1" opacity="0.6" />
        </g>
        <!-- Base Direita da Caixa -->
        <g transform="translate(${brX - 25}, ${brY - 25})">
          <circle cx="0" cy="0" r="18" fill="none" stroke="${accentColor}" stroke-width="1.5" stroke-dasharray="3 3" />
          <circle cx="0" cy="0" r="10" fill="none" stroke="rgba(255,255,255,0.3)" stroke-width="1" />
          <circle cx="0" cy="0" r="2.5" fill="${accentColor}" />
          <line x1="0" y1="-26" x2="0" y2="26" stroke="${accentColor}" stroke-width="1" opacity="0.6" />
          <line x1="-26" y1="0" x2="26" y2="0" stroke="${accentColor}" stroke-width="1" opacity="0.6" />
        </g>
      </g>`;
    } else if (geoStyle === "frame") {
      fgGeoElements = `
      <!-- Estilo Frame (Container de Texto) -->
      <g opacity="0.8">
        <!-- Topo Esquerdo da Caixa -->
        <g transform="translate(${tlX + 10}, ${tlY + 10})">
          <path d="M 0 30 L 0 0 L 30 0" stroke="${accentColor}" stroke-width="3" fill="none" />
          <path d="M 6 36 L 6 6 L 36 6" stroke="rgba(255,255,255,0.3)" stroke-width="1.5" fill="none" />
          <circle cx="0" cy="0" r="3" fill="${accentColor}" />
          <line x1="45" y1="0" x2="110" y2="0" stroke="${accentColor}" stroke-width="1.5" />
          <line x1="45" y1="0" x2="45" y2="5" stroke="${accentColor}" stroke-width="1.5" />
          <line x1="77" y1="0" x2="77" y2="4" stroke="${accentColor}" stroke-width="1" />
          <line x1="110" y1="0" x2="110" y2="5" stroke="${accentColor}" stroke-width="1.5" />
        </g>
        <!-- Base Direita da Caixa -->
        <g transform="translate(${brX - 10}, ${brY - 10})">
          <path d="M 0 -30 L 0 0 L -30 0" stroke="${accentColor}" stroke-width="3" fill="none" />
          <path d="M -6 -36 L -6 -6 L -36 -6" stroke="rgba(255,255,255,0.3)" stroke-width="1.5" fill="none" />
          <circle cx="0" cy="0" r="3" fill="${accentColor}" />
          <line x1="-45" y1="0" x2="-110" y2="0" stroke="${accentColor}" stroke-width="1.5" />
          <line x1="-45" y1="0" x2="-45" y2="-5" stroke="${accentColor}" stroke-width="1.5" />
          <line x1="-77" y1="0" x2="-77" y2="-4" stroke="${accentColor}" stroke-width="1" />
          <line x1="-110" y1="0" x2="-110" y2="-5" stroke="${accentColor}" stroke-width="1.5" />
        </g>
      </g>`;
    } else if (geoStyle === "card") {
      fgGeoElements = `
      <!-- Estilo Glass Card (Container de Texto) -->
      <g opacity="0.85">
        <!-- Topo Esquerdo da Caixa -->
        <g transform="translate(${tlX + 16}, ${tlY + 16})">
          <rect x="0" y="0" width="85" height="22" rx="11" fill="rgba(235, 131, 22, 0.18)" stroke="${accentColor}" stroke-width="1.2" />
          <circle cx="12" cy="11" r="3.5" fill="${accentColor}" />
          <text x="22" y="14" font-family="'Poppins', sans-serif" font-size="9" font-weight="700" fill="#ffffff" letter-spacing="0.5">dOne3D</text>
          <line x1="85" y1="11" x2="130" y2="11" stroke="${accentColor}" stroke-width="1" stroke-dasharray="2 2" />
          <circle cx="130" cy="11" r="2.5" fill="${accentColor}" />
        </g>
        <!-- Base Direita da Caixa -->
        <g transform="translate(${brX - 16}, ${brY - 16})">
          <line x1="-60" y1="-11" x2="-15" y2="-11" stroke="${accentColor}" stroke-width="1" stroke-dasharray="2 2" />
          <circle cx="-60" cy="-11" r="2.5" fill="${accentColor}" />
          <rect x="-15" y="-22" width="15" height="22" rx="7" fill="rgba(0, 210, 255, 0.18)" stroke="#00d2ff" stroke-width="1.2" />
          <circle cx="-7.5" cy="-11" r="3" fill="#00d2ff" />
        </g>
      </g>`;
    } else if (geoStyle === "tech-hex") {
      fgGeoElements = `
      <!-- Estilo Tech Hex (Container de Texto) -->
      <g opacity="0.75">
        <!-- Topo Esquerdo da Caixa -->
        <g transform="translate(${tlX + 18}, ${tlY + 18})">
          <polygon points="16,0 30,8 30,24 16,32 2,24 2,8" fill="rgba(235,131,22,0.12)" stroke="${accentColor}" stroke-width="1.5" />
          <circle cx="16" cy="16" r="3" fill="${accentColor}" />
          <line x1="30" y1="16" x2="90" y2="16" stroke="${accentColor}" stroke-width="1.2" stroke-dasharray="4 3" />
        </g>
        <!-- Base Direita da Caixa -->
        <g transform="translate(${brX - 18}, ${brY - 18})">
          <line x1="-90" y1="-16" x2="-30" y2="-16" stroke="${accentColor}" stroke-width="1.2" stroke-dasharray="4 3" />
          <polygon points="-16,-32 -2,-24 -2,-8 -16,0 -30,-8 -30,-24" fill="rgba(235,131,22,0.12)" stroke="${accentColor}" stroke-width="1.5" />
          <circle cx="-16" cy="-16" r="3" fill="${accentColor}" />
        </g>
      </g>`;
    } else if (geoStyle === "minimal-dots") {
      fgGeoElements = `
      <!-- Estilo Minimal Dots (Container de Texto) -->
      <g opacity="0.75">
        <!-- Topo Esquerdo da Caixa -->
        <g transform="translate(${tlX + 16}, ${tlY + 16})">
          <rect x="-4" y="-4" width="48" height="48" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="1" rx="4" />
          <rect x="-4" y="-4" width="10" height="10" fill="none" stroke="${accentColor}" stroke-width="1.2" />
          <g fill="${accentColor}">
            <circle cx="0" cy="0" r="2" opacity="0.9" /><circle cx="13" cy="0" r="1.8" opacity="0.5" /><circle cx="26" cy="0" r="1.8" opacity="0.5" /><circle cx="39" cy="0" r="1.8" opacity="0.5" />
            <circle cx="0" cy="13" r="1.8" opacity="0.5" /><circle cx="13" cy="13" r="2" opacity="0.9" /><circle cx="26" cy="13" r="1.8" opacity="0.5" /><circle cx="39" cy="13" r="1.8" opacity="0.5" />
            <circle cx="0" cy="26" r="1.8" opacity="0.5" /><circle cx="13" cy="26" r="1.8" opacity="0.5" /><circle cx="26" cy="26" r="2" opacity="0.9" /><circle cx="39" cy="26" r="1.8" opacity="0.5" />
            <circle cx="0" cy="39" r="1.8" opacity="0.5" /><circle cx="13" cy="39" r="1.8" opacity="0.5" /><circle cx="26" cy="39" r="1.8" opacity="0.5" /><circle cx="39" cy="39" r="2" opacity="0.9" />
          </g>
        </g>
        <!-- Base Direita da Caixa -->
        <g transform="translate(${brX - 16}, ${brY - 16})">
          <rect x="-44" y="-44" width="48" height="48" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="1" rx="4" />
          <rect x="-6" y="-6" width="10" height="10" fill="none" stroke="${accentColor}" stroke-width="1.2" />
          <g fill="${accentColor}">
            <circle cx="-39" cy="-39" r="2" opacity="0.9" /><circle cx="-26" cy="-39" r="1.8" opacity="0.5" /><circle cx="-13" cy="-39" r="1.8" opacity="0.5" /><circle cx="0" cy="-39" r="1.8" opacity="0.5" />
            <circle cx="-39" cy="-26" r="1.8" opacity="0.5" /><circle cx="-26" cy="-26" r="2" opacity="0.9" /><circle cx="-13" cy="-26" r="1.8" opacity="0.5" /><circle cx="0" cy="-26" r="1.8" opacity="0.5" />
            <circle cx="-39" cy="-13" r="1.8" opacity="0.5" /><circle cx="-26" cy="-13" r="1.8" opacity="0.5" /><circle cx="-13" cy="-13" r="2" opacity="0.9" /><circle cx="0" cy="-13" r="1.8" opacity="0.5" />
            <circle cx="-39" cy="0" r="1.8" opacity="0.5" /><circle cx="-26" cy="0" r="1.8" opacity="0.5" /><circle cx="-13" cy="0" r="1.8" opacity="0.5" /><circle cx="0" cy="0" r="2" opacity="0.9" />
          </g>
        </g>
      </g>`;
    } else { // lines / default
      fgGeoElements = `
      <!-- Estilo Minimal Lines (Container de Texto) -->
      <g opacity="0.75">
        <!-- Topo Esquerdo da Caixa -->
        <g transform="translate(${tlX + 16}, ${tlY + 16})">
          <path d="M 0 0 L 80 0 L 100 20 L 140 20" stroke="${accentColor}" stroke-width="1.8" fill="none" />
          <path d="M 0 6 L 70 6 L 88 24 L 120 24" stroke="rgba(255,255,255,0.3)" stroke-width="1.2" fill="none" />
          <circle cx="140" cy="20" r="2.5" fill="${accentColor}" />
        </g>
        <!-- Base Direita da Caixa -->
        <g transform="translate(${brX - 16}, ${brY - 16})">
          <path d="M 0 0 L -80 0 L -100 -20 L -140 -20" stroke="${accentColor}" stroke-width="1.8" fill="none" />
          <path d="M 0 -6 L -70 -6 L -88 -24 L -120 -24" stroke="rgba(255,255,255,0.3)" stroke-width="1.2" fill="none" />
          <circle cx="-140" cy="-20" r="2.5" fill="${accentColor}" />
        </g>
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
        fill: ${accentColor};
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
      <circle cx="3" cy="3" r="1.5" fill="${accentColor}" opacity="0.4" />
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
      <rect x="${barX}" y="10" width="6" height="${barHeight}" fill="${accentColor}" rx="3" />
      <text x="0" y="56" class="title-text">
        ${titleMarkup}
      </text>
    </g>

    <g transform="${dividerTransform}">
      <line x1="0" y1="0" x2="${dividerWidth}" y2="0" stroke="#414240" stroke-width="2" opacity="0.8" />
      <line x1="0" y1="0" x2="${accentLineWidth}" y2="0" stroke="${accentColor}" stroke-width="4" stroke-linecap="round" />
      <polygon points="${accentLineWidth},-4 ${accentLineWidth + 8},0 ${accentLineWidth},4 ${accentLineWidth - 8},0" fill="${accentColor}" />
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
