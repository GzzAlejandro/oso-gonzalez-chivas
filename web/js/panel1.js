(function (global) {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";

  function el(tag, attrs, text) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (attrs[k] !== null && attrs[k] !== undefined) {
          node.setAttribute(k, String(attrs[k]));
        }
      });
    }
    if (text !== undefined && text !== null) {
      node.textContent = String(text);
    }
    return node;
  }

  function svgEl(tag, attrs, text) {
    var node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (attrs[k] !== null && attrs[k] !== undefined) {
          node.setAttribute(k, String(attrs[k]));
        }
      });
    }
    if (text !== undefined && text !== null) {
      node.textContent = String(text);
    }
    return node;
  }

  function fmt(val, digits) {
    if (val === null || val === undefined) return "N/D";
    return Number(val).toFixed(digits);
  }

  function fmtInt(val) {
    if (val === null || val === undefined) return "N/D";
    return Number(val).toLocaleString("en-US");
  }

  function ratingTierColor(rating) {
    if (rating === null || rating === undefined) return "#64748B";
    if (rating >= 7.5) return "#1E7E45";
    if (rating >= 7.0) return "#00205B";
    if (rating >= 6.5) return "#B8860B";
    return "#C8102E";
  }

  function buildSidebarList(items, isWarn) {
    var ul = el("ul", { class: "fm-stat-list" });
    items.forEach(function (item) {
      var li = el("li", { class: "fm-stat-item" });
      var row = el("div", { class: "fm-stat-row" });
      row.appendChild(el("span", { class: "fm-stat-label" }, item.label));
      row.appendChild(el("span", { class: "fm-stat-val tabular" }, item.valueText));
      li.appendChild(row);

      var pct = item.pct !== null && item.pct !== undefined ? Math.max(4, Math.min(100, item.pct)) : 0;
      var track = el("div", { class: "fm-bar-track" });
      var fill = el("div", {
        class: "fm-bar-fill" + (isWarn ? " fm-bar-fill--warn" : ""),
      });
      fill.style.width = pct + "%";
      track.appendChild(fill);
      li.appendChild(track);
      ul.appendChild(li);
    });
    return ul;
  }

  function renderSidebar(sidebarEl, payload, slice) {
    sidebarEl.replaceChildren();
    var card = payload.meta.oso_card;
    var k = slice.kpis;
    var p = slice.percentiles || {};
    var ancla = slice.indice_ancla || {};

    // Cabecera Hero Full-Bleed (sin círculo ni #28 duplicado)
    var hero = el("div", { class: "hero-card" });
    hero.appendChild(el("img", {
      src: "assets/players/oso_hero_panel1.jpg",
      alt: "Fernando Oso González en acción con Chivas",
    }));
    var overlay = el("div", { class: "hero-overlay" });
    overlay.appendChild(el("h2", null, card.nombre_corto));
    overlay.appendChild(el("p", { class: "sidebar-role" }, card.dorsal + " · " + card.posicion + " | " + card.arquetipo));
    hero.appendChild(overlay);
    sidebarEl.appendChild(hero);

    // Cuadrícula Bio 3x2
    var bioGrid = el("div", { class: "bio-grid" });
    [
      { k: "Edad", v: card.edad + " años" },
      { k: "Estatura", v: card.estatura_cm + " cm" },
      { k: "Pie", v: card.pie },
      { k: "Contrato", v: "Jun 2028" },
      { k: "Valor", v: card.valor_mercado },
      { k: "País", v: card.nacionalidad },
    ].forEach(function (cell) {
      var box = el("div", { class: "bio-cell" });
      box.appendChild(el("span", { class: "bio-k" }, cell.k));
      box.appendChild(el("span", { class: "bio-v tabular" }, cell.v));
      bioGrid.appendChild(box);
    });
    sidebarEl.appendChild(bioGrid);

    // 6 Fortalezas estilo Football Manager
    var strSec = el("section", { class: "sidebar-section" });
    strSec.appendChild(el("h3", { class: "sidebar-heading" }, "FORTALEZAS (VS. TOP 50 LIGA MX)"));
    strSec.appendChild(buildSidebarList([
      {
        label: "Pases Precisos/90",
        valueText: fmt(k.pases_completados_90, 1) + " · " + fmt(k.pct_precision_pase, 1) + "%",
        pct: p.pases_precisos_90 != null ? p.pases_precisos_90 : k.pct_precision_pase,
      },
      {
        label: "Entradas/90",
        valueText: fmt(k.entradas_90, 2) + (p.entradas_90 != null ? " (P" + Math.round(p.entradas_90) + ")" : ""),
        pct: p.entradas_90 != null ? p.entradas_90 : 84,
      },
      {
        label: "Intercepciones/90",
        valueText: fmt(k.intercepciones_90, 2) + (p.intercepciones_90 != null ? " (P" + Math.round(p.intercepciones_90) + ")" : ""),
        pct: p.intercepciones_90 != null ? p.intercepciones_90 : 84,
      },
      {
        label: "Acc. Defensivas/90",
        valueText: fmt(k.acciones_defensivas_90, 2) + (p.acc_def_90 != null ? " (P" + Math.round(p.acc_def_90) + ")" : ""),
        pct: p.acc_def_90 != null ? p.acc_def_90 : 76,
      },
      {
        label: "Pases Últ. Tercio/90",
        valueText: fmt(k.pases_ultimo_tercio_90, 1),
        pct: k.pases_ultimo_tercio_90 != null ? Math.min(95, k.pases_ultimo_tercio_90 * 10) : 70,
      },
      {
        label: "Duelos Totales",
        valueText: fmt(k.duelos_totales_pct, 1) + "%",
        pct: k.duelos_totales_pct,
      },
    ], false));
    sidebarEl.appendChild(strSec);

    // 5 Debilidades / Área de Mejora
    var weakSec = el("section", { class: "sidebar-section" });
    weakSec.appendChild(el("h3", { class: "sidebar-heading" }, "DEBILIDADES / ÁREA DE MEJORA"));
    weakSec.appendChild(buildSidebarList([
      {
        label: "% Pase Largo",
        valueText: fmt(k.pct_pase_largo, 1) + "%" + (p.pct_pase_largo != null ? " (P" + Math.round(p.pct_pase_largo) + ")" : ""),
        pct: p.pct_pase_largo != null ? p.pct_pase_largo : k.pct_pase_largo,
      },
      {
        label: "Regates Exitosos/90",
        valueText: fmt(k.regates_90, 2),
        pct: p.regates_90 != null ? p.regates_90 : 12,
      },
      {
        label: "Faltas/90 (" + k.amarillas + " TA · " + k.rojas + " TR)",
        valueText: fmt(k.faltas_90, 2),
        pct: p.faltas_90 != null ? p.faltas_90 : 28,
      },
      {
        label: "Recup. Últ. Tercio/90",
        valueText: fmt(k.recup_ultimo_tercio_90, 2),
        pct: p.recup_ultimo_tercio_90 != null ? p.recup_ultimo_tercio_90 : 28,
      },
      {
        label: "Recuperaciones/90",
        valueText: fmt(k.recuperaciones_90, 2),
        pct: p.recuperaciones_90 != null ? p.recuperaciones_90 : 45,
      },
    ], true));
    sidebarEl.appendChild(weakSec);

    // Bloque nuevo: Duelos y Disciplina + volumen complementario
    var duelSec = el("section", { class: "sidebar-section" });
    duelSec.appendChild(el("h3", { class: "sidebar-heading" }, "DUELOS Y DESGASTE POR PARTIDO"));
    duelSec.appendChild(buildSidebarList([
      {
        label: "Duelos Terrestres Ganados",
        valueText: fmt(k.duelos_terrestres_pct, 1) + "%",
        pct: k.duelos_terrestres_pct,
      },
      {
        label: "Duelos Aéreos Ganados",
        valueText: fmt(k.duelos_aereos_pct, 1) + "%",
        pct: k.duelos_aereos_pct,
      },
    ], false));
    var mini2 = el("div", { class: "mini-metrics-2x2" });
    [
      { l: "Desp+Bloq/90", v: fmt(k.despejes_bloqueos_90, 2) },
      { l: "Faltas Rec/90", v: fmt(k.faltas_recibidas_90, 2) },
      { l: "Ocasiones/90", v: fmt(k.ocasiones_creadas_90, 2) },
      { l: "xA / 90", v: fmt(k.xa_90, 2) },
    ].forEach(function (mm) {
      var chip = el("div", { class: "mini-metric-chip" });
      chip.appendChild(el("span", null, mm.l));
      chip.appendChild(el("strong", { class: "tabular" }, mm.v));
      mini2.appendChild(chip);
    });
    duelSec.appendChild(mini2);
    sidebarEl.appendChild(duelSec);

    // Bloque nuevo: Lectura táctica del ciclo activo
    var readSec = el("section", { class: "sidebar-section" });
    readSec.appendChild(el("h3", { class: "sidebar-heading" }, "LECTURA TÁCTICA DEL CICLO"));
    readSec.appendChild(el("p", { class: "tactical-read tabular" },
      "Titular en el " + fmt(k.pct_titularidad, 1) + "% de sus juegos (" + k.titularidades + "/" + k.pj + " PJ). " +
      "Sostiene " + fmt(k.pases_completados_90, 1) + " pases/90 (" + fmt(k.pct_precision_pase, 1) + "%) y " +
      fmt(k.acciones_defensivas_90, 2) + " acc. defensivas/90; foco de mejora en balón largo (" + fmt(k.pct_pase_largo, 1) + "%)."
    ));
    sidebarEl.appendChild(readSec);

    // Índice Ancla con medidor visual 0-100
    var anclaSec = el("section", { class: "sidebar-section" });
    anclaSec.appendChild(el("h3", { class: "sidebar-heading" }, "ÍNDICE DE CALIDAD COMO ANCLA PURO"));
    var box = el("div", { class: "ancla-box" });
    box.appendChild(el("img", {
      class: "ancla-watermark",
      src: "assets/clubs/chivas_crest_hd.png",
      alt: "",
      "aria-hidden": "true",
    }));
    box.appendChild(el("div", { class: "ancla-score tabular" },
      ancla.valor !== null ? fmt(ancla.valor, 1) + " / 100" : "N/D"
    ));
    var subText = ancla.ranking && ancla.universo
      ? "#" + ancla.ranking + " de " + ancla.universo + " LMX (" + ancla.etiqueta + ")"
      : ancla.etiqueta || "";
    box.appendChild(el("div", { class: "ancla-sub" }, subText));
    var meter = el("div", { class: "ancla-meter", title: "Escala 0–100 (línea azul en mediana 50)" });
    var mFill = el("div", { class: "ancla-meter-fill" });
    mFill.style.width = (ancla.valor !== null ? Math.max(4, Math.min(100, ancla.valor)) : 0) + "%";
    meter.appendChild(mFill);
    meter.appendChild(el("span", { class: "ancla-meter-mid" }));
    box.appendChild(meter);
    anclaSec.appendChild(box);
    sidebarEl.appendChild(anclaSec);
  }

  function zoneHeatColor(ratio) {
    var r, g, b;
    if (ratio <= 0.35) {
      var t1 = ratio / 0.35;
      r = Math.round(245 + (252 - 245) * t1);
      g = Math.round(247 + (211 - 247) * t1);
      b = Math.round(250 + (77 - 250) * t1);
    } else if (ratio <= 0.70) {
      var t2 = (ratio - 0.35) / 0.35;
      r = Math.round(252 + (245 - 252) * t2);
      g = Math.round(211 + (115 - 211) * t2);
      b = Math.round(77 + (22 - 77) * t2);
    } else {
      var t3 = (ratio - 0.70) / 0.30;
      r = Math.round(245 + (200 - 245) * t3);
      g = Math.round(115 + (16 - 115) * t3);
      b = Math.round(22 + (46 - 22) * t3);
    }
    return "rgb(" + r + "," + g + "," + b + ")";
  }

  function drawPitchMarkings(svg, lineColor, opacity) {
    var g = svgEl("g", {
      fill: "none",
      stroke: lineColor,
      "stroke-width": "0.35",
      "stroke-opacity": String(opacity),
      "pointer-events": "none",
    });
    g.appendChild(svgEl("rect", { x: 0.2, y: 0.2, width: 104.6, height: 67.6 }));
    g.appendChild(svgEl("line", { x1: 52.5, y1: 0.2, x2: 52.5, y2: 67.8 }));
    g.appendChild(svgEl("circle", { cx: 52.5, cy: 34, r: 9.15 }));
    g.appendChild(svgEl("rect", { x: 0.2, y: 13.84, width: 16.3, height: 40.32 }));
    g.appendChild(svgEl("rect", { x: 0.2, y: 24.84, width: 5.3, height: 18.32 }));
    g.appendChild(svgEl("rect", { x: 88.5, y: 13.84, width: 16.3, height: 40.32 }));
    g.appendChild(svgEl("rect", { x: 99.5, y: 24.84, width: 5.3, height: 18.32 }));
    g.appendChild(svgEl("path", { d: "M 16.5 26.69 A 9.15 9.15 0 0 1 16.5 41.31" }));
    g.appendChild(svgEl("path", { d: "M 88.5 26.69 A 9.15 9.15 0 0 0 88.5 41.31" }));
    g.appendChild(svgEl("circle", { cx: 52.5, cy: 34, r: 0.48, fill: lineColor, stroke: "none" }));
    g.appendChild(svgEl("circle", { cx: 11, cy: 34, r: 0.42, fill: lineColor, stroke: "none" }));
    g.appendChild(svgEl("circle", { cx: 94, cy: 34, r: 0.42, fill: lineColor, stroke: "none" }));
    svg.appendChild(g);

    var arrow = svgEl("text", {
      x: 84,
      y: 64.5,
      fill: lineColor,
      "fill-opacity": "0.88",
      "font-family": "Segoe UI, sans-serif",
      "font-size": "2.4",
      "font-weight": "700",
      "text-anchor": "middle",
      "pointer-events": "none",
    }, "ATAQUE CHIVAS \u2192");
    svg.appendChild(arrow);
  }

  function renderPitch15Zones(container, slice, tooltipCtrl) {
    var svg = svgEl("svg", {
      class: "pitch-svg",
      viewBox: "0 0 105 68",
      role: "img",
      "aria-label": "Mapa táctico de 15 zonas de toques del Oso González",
    });

    var zonas = slice.zonas_15 || [];
    var maxPct = zonas.reduce(function (m, z) { return Math.max(m, z.pct || 0); }, 1);
    var rowHeights = [22.67, 22.66, 22.67];
    var rowYs = [0, 22.67, 45.33];
    var labelsLayer = svgEl("g", { "pointer-events": "none" });

    zonas.forEach(function (z) {
      var x = (z.col - 1) * 21;
      var y = rowYs[z.row - 1];
      var h = rowHeights[z.row - 1];
      var ratio = maxPct > 0 ? z.pct / maxPct : 0;
      var fill = zoneHeatColor(ratio);
      var textColor = ratio >= 0.68 ? "#FFFFFF" : "#00205B";

      var g = svgEl("g", { class: "zone-cell", tabindex: "0" });
      g.appendChild(svgEl("rect", {
        x: x.toFixed(2),
        y: y.toFixed(2),
        width: "21.00",
        height: h.toFixed(2),
        fill: fill,
        stroke: "#CBD5E1",
        "stroke-width": "0.18",
      }));

      labelsLayer.appendChild(svgEl("text", {
        x: (x + 10.5).toFixed(2),
        y: (y + h / 2 + 1.2).toFixed(2),
        fill: textColor,
        stroke: fill,
        "stroke-width": "1.55",
        "paint-order": "stroke",
        "stroke-linejoin": "round",
        "font-family": "Segoe UI, sans-serif",
        "font-size": "3.4",
        "font-weight": "700",
        "text-anchor": "middle",
      }, fmt(z.pct, 2) + "%"));

      tooltipCtrl.bind(g, function () {
        return {
          title: z.nombre + " (" + z.id + ")",
          lines: [
            fmt(z.pct, 2) + "% de los toques",
            fmtInt(z.toques) + " intervenciones con balón",
          ],
        };
      });

      svg.appendChild(g);
    });

    drawPitchMarkings(svg, "#00205B", 0.72);
    svg.appendChild(labelsLayer);
    container.appendChild(svg);
  }

  function renderHeatmapAnalitico(container, slice) {
    var frame = el("div", { class: "heatmap-frame" });
    var canvas = el("canvas", {
      class: "heatmap-canvas",
      width: "630",
      height: "408",
    });
    frame.appendChild(canvas);

    var hm = slice.mapa_calor || { points: [], centroide_x: 50, centroide_y: 34, radio_dispersion_m: 24.6 };
    var pts = hm.points || [];
    var W = 630;
    var H = 408;
    var gridW = 105;
    var gridH = 68;
    var density = new Float32Array(gridW * gridH);

    // KDE preciso (radio=5, sigma2=6.5) sobre grilla 105x68
    var radius = 5;
    var sigma2 = 6.5;
    var kernel = [];
    for (var dy = -radius; dy <= radius; dy++) {
      for (var dx = -radius; dx <= radius; dx++) {
        var d2 = dx * dx + dy * dy;
        if (d2 <= radius * radius) {
          kernel.push([dx, dy, Math.exp(-d2 / (2 * sigma2))]);
        }
      }
    }

    for (var i = 0; i < pts.length; i++) {
      var px = Math.max(0, Math.min(gridW - 1, Math.round(pts[i][0])));
      var py = Math.max(0, Math.min(gridH - 1, Math.round(pts[i][1])));
      for (var k = 0; k < kernel.length; k++) {
        var nx = px + kernel[k][0];
        var ny = py + kernel[k][1];
        if (nx >= 0 && nx < gridW && ny >= 0 && ny < gridH) {
          density[ny * gridW + nx] += kernel[k][2];
        }
      }
    }

    var maxD = 0.0001;
    for (var idx = 0; idx < density.length; idx++) {
      if (density[idx] > maxD) maxD = density[idx];
    }

    // Interpolación bilineal 210x136 + contornos topográficos estilo StatsBomb / mplsoccer
    var upW = 210;
    var upH = 136;
    var normField = new Float32Array(upW * upH);
    var off = document.createElement("canvas");
    off.width = upW;
    off.height = upH;
    var octx = off.getContext("2d");
    var img = octx.createImageData(upW, upH);

    function sampleNorm(gx, gy) {
      var x0 = Math.min(gridW - 1, Math.floor(gx));
      var y0 = Math.min(gridH - 1, Math.floor(gy));
      var x1 = Math.min(gridW - 1, x0 + 1);
      var y1 = Math.min(gridH - 1, y0 + 1);
      var tx = gx - x0;
      var ty = gy - y0;
      var d00 = density[y0 * gridW + x0];
      var d10 = density[y0 * gridW + x1];
      var d01 = density[y1 * gridW + x0];
      var d11 = density[y1 * gridW + x1];
      var val = (d00 * (1 - tx) + d10 * tx) * (1 - ty) + (d01 * (1 - tx) + d11 * tx) * ty;
      return Math.pow(Math.min(1, val / maxD), 0.78);
    }

    var levels = [0.22, 0.42, 0.62, 0.78, 0.90];
    function levelIdx(v) {
      var lv = 0;
      for (var q = 0; q < levels.length; q++) {
        if (v >= levels[q]) lv = q + 1;
      }
      return lv;
    }

    for (var uy = 0; uy < upH; uy++) {
      var gy = (uy / (upH - 1)) * (gridH - 1);
      for (var ux = 0; ux < upW; ux++) {
        var gx = (ux / (upW - 1)) * (gridW - 1);
        var norm = sampleNorm(gx, gy);
        var pIdx = uy * upW + ux;
        normField[pIdx] = norm;
        var base = pIdx * 4;
        if (norm < 0.08) {
          img.data[base + 3] = 0;
          continue;
        }
        var r, g, b, a;
        if (norm < 0.30) {
          var t1 = (norm - 0.08) / 0.22;
          r = Math.round(22 + (37 - 22) * t1);
          g = Math.round(60 + (99 - 60) * t1);
          b = Math.round(120 + (235 - 120) * t1);
          a = Math.round(70 + 115 * t1);
        } else if (norm < 0.56) {
          var t2 = (norm - 0.30) / 0.26;
          r = Math.round(159 + (200 - 159) * t2);
          g = Math.round(18 + (16 - 18) * t2);
          b = Math.round(57 + (46 - 57) * t2);
          a = Math.round(185 + 38 * t2);
        } else if (norm < 0.80) {
          var t3 = (norm - 0.56) / 0.24;
          r = Math.round(200 + (245 - 200) * t3);
          g = Math.round(16 + (158 - 16) * t3);
          b = Math.round(46 + (11 - 46) * t3);
          a = Math.round(223 + 22 * t3);
        } else {
          var t4 = (norm - 0.80) / 0.20;
          r = Math.round(245 + (254 - 245) * t4);
          g = Math.round(158 + (249 - 158) * t4);
          b = Math.round(11 + (195 - 11) * t4);
          a = Math.round(245 + 10 * t4);
        }
        img.data[base] = r;
        img.data[base + 1] = g;
        img.data[base + 2] = b;
        img.data[base + 3] = a;
      }
    }

    // Curvas de iso-densidad topográficas blancas suaves
    for (var cy2 = 1; cy2 < upH - 1; cy2++) {
      for (var cx2 = 1; cx2 < upW - 1; cx2++) {
        var idx2 = cy2 * upW + cx2;
        var lvC = levelIdx(normField[idx2]);
        if (lvC === 0) continue;
        if (
          lvC !== levelIdx(normField[idx2 - 1]) ||
          lvC !== levelIdx(normField[idx2 - upW])
        ) {
          var b2 = idx2 * 4;
          img.data[b2] = Math.round(img.data[b2] * 0.58 + 255 * 0.42);
          img.data[b2 + 1] = Math.round(img.data[b2 + 1] * 0.58 + 255 * 0.42);
          img.data[b2 + 2] = Math.round(img.data[b2 + 2] * 0.58 + 255 * 0.42);
          img.data[b2 + 3] = Math.max(img.data[b2 + 3], 180);
        }
      }
    }
    octx.putImageData(img, 0, 0);

    // 10 franjas verticales azul marino táctico
    var ctx = canvas.getContext("2d");
    var stripeW = W / 10;
    for (var s = 0; s < 10; s++) {
      ctx.fillStyle = s % 2 === 0 ? "#0D2140" : "#09162B";
      ctx.fillRect(s * stripeW, 0, stripeW + 1, H);
    }
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(off, 0, 0, W, H);

    var overlay = svgEl("svg", {
      class: "heatmap-overlay-svg",
      viewBox: "0 0 105 68",
    });
    drawPitchMarkings(overlay, "rgba(255,255,255,0.46)", 1);
    frame.appendChild(overlay);
    container.appendChild(frame);
  }

  function renderRadarSvg(container, slice, showElite, tooltipCtrl) {
    var radar = slice.radar || {};
    var oso = radar.oso || [];
    var top50 = radar.mediana_top50 || [];
    var elite = radar.elite_top5 || [];

    var svg = svgEl("svg", {
      class: "radar-svg",
      viewBox: "0 0 480 356",
      role: "img",
      "aria-label": "Radar de 8 ejes comparando Oso González contra Mediana Top 50 Liga MX",
    });

    var cx = 240;
    var cy = 180;
    var R = 108;
    var n = oso.length || 8;

    function ptFor(idx, val) {
      var angle = -Math.PI / 2 + (idx * 2 * Math.PI) / n;
      var rad = (Math.max(0, Math.min(100, val)) / 100) * R;
      return {
        x: cx + rad * Math.cos(angle),
        y: cy + rad * Math.sin(angle),
        angle: angle,
      };
    }

    [25, 50, 75, 100].forEach(function (ring) {
      var pts = [];
      for (var i = 0; i < n; i++) {
        var p = ptFor(i, ring);
        pts.push(p.x.toFixed(1) + "," + p.y.toFixed(1));
      }
      svg.appendChild(svgEl("polygon", {
        points: pts.join(" "),
        fill: "none",
        stroke: ring === 50 ? "#CBD5E1" : "#E5E7EB",
        "stroke-width": ring === 50 ? "1.1" : "0.9",
        "stroke-dasharray": ring === 50 ? "3,3" : null,
      }));
      svg.appendChild(svgEl("text", {
        x: cx + 4,
        y: (cy - (ring / 100) * R + 10).toFixed(1),
        fill: "#64748B",
        "font-family": "Segoe UI, sans-serif",
        "font-size": "9.5",
        "font-weight": "600",
      }, String(ring)));
    });

    for (var i = 0; i < n; i++) {
      var end = ptFor(i, 100);
      svg.appendChild(svgEl("line", {
        x1: cx,
        y1: cy,
        x2: end.x.toFixed(1),
        y2: end.y.toFixed(1),
        stroke: "#E2E8F0",
        "stroke-width": "1",
      }));

      var cos = Math.cos(end.angle);
      var sin = Math.sin(end.angle);
      var lblR = R + 18;
      var lx = cx + lblR * cos;
      var ly = cy + lblR * sin;
      var anchor = Math.abs(cos) < 0.2 ? "middle" : (cos > 0 ? "start" : "end");
      var dy = Math.abs(sin) < 0.2 ? 3 : (sin > 0 ? 10 : -2);
      var axisName = oso[i] ? oso[i].eje : "";
      svg.appendChild(svgEl("text", {
        x: lx.toFixed(1),
        y: (ly + dy).toFixed(1),
        fill: "#1E293B",
        "font-family": "Segoe UI, sans-serif",
        "font-size": "11",
        "font-weight": "700",
        "text-anchor": anchor,
      }, axisName));
    }

    function polyStr(series) {
      return series.map(function (d, idx) {
        var p = ptFor(idx, d.percentil || 0);
        return p.x.toFixed(1) + "," + p.y.toFixed(1);
      }).join(" ");
    }

    if (showElite && elite.length === n) {
      svg.appendChild(svgEl("polygon", {
        points: polyStr(elite),
        fill: "rgba(184, 134, 11, 0.08)",
        stroke: "#B8860B",
        "stroke-width": "1.6",
        "stroke-dasharray": "4,3",
      }));
    }

    if (top50.length === n) {
      svg.appendChild(svgEl("polygon", {
        points: polyStr(top50),
        fill: "rgba(0, 32, 91, 0.16)",
        stroke: "#00205B",
        "stroke-width": "2",
      }));
    }

    if (oso.length === n) {
      svg.appendChild(svgEl("polygon", {
        points: polyStr(oso),
        fill: "rgba(200, 16, 46, 0.24)",
        stroke: "#C8102E",
        "stroke-width": "2.4",
      }));

      oso.forEach(function (d, idx) {
        var pt = ptFor(idx, d.percentil || 0);
        var pTop = top50[idx];
        var pEl = elite[idx];
        var dot = svgEl("circle", {
          class: "radar-node",
          cx: pt.x.toFixed(1),
          cy: pt.y.toFixed(1),
          r: "4.4",
          fill: "#C8102E",
          stroke: "#FFFFFF",
          "stroke-width": "1.5",
          tabindex: "0",
        });
        tooltipCtrl.bind(dot, function () {
          var lines = [
            "Oso: " + fmt(d.valor_real, 2) + " (Percentil " + fmt(d.percentil, 1) + ")",
            "Top 50 LMX: " + fmt(pTop.valor_real, 2) + " (P" + fmt(pTop.percentil, 1) + ")",
          ];
          if (showElite && pEl) {
            lines.push("Élite Top 5: " + fmt(pEl.valor_real, 2) + " (P" + fmt(pEl.percentil, 1) + ")");
          }
          return { title: d.eje, lines: lines };
        });
        svg.appendChild(dot);
      });
    }

    container.appendChild(svg);
  }

  function renderPastelPercentiles(container, slice, tooltipCtrl) {
    var radar = slice.radar || {};
    var oso = radar.oso || [];
    var top50 = radar.mediana_top50 || [];

    var svg = svgEl("svg", {
      class: "radar-svg",
      viewBox: "0 0 520 368",
      role: "img",
      "aria-label": "Gráfica de pastel radial con percentiles Liga MX del Oso González",
    });

    var cx = 260;
    var cy = 184;
    var innerR = 26;
    var maxR = 126;
    var n = oso.length || 8;
    var sliceAngle = (2 * Math.PI) / n;
    var gap = 0.036;

    function sectorColor(eje) {
      if (eje.indexOf("Pases") !== -1 || eje.indexOf("Pase") !== -1) return "#00205B";
      if (eje.indexOf("Ocasiones") !== -1) return "#B8860B";
      return "#C8102E";
    }

    function formatUnitVal(eje, v) {
      if (v === null || v === undefined) return "N/D";
      if (eje.indexOf("%") !== -1) return fmt(v, 1) + "%";
      if (eje.indexOf("Pases Precisos") !== -1) return fmt(v, 1) + " /90";
      return fmt(v, 2) + " /90";
    }

    [25, 50, 75, 100].forEach(function (ring) {
      var r = innerR + (ring / 100) * (maxR - innerR);
      svg.appendChild(svgEl("circle", {
        cx: cx,
        cy: cy,
        r: r.toFixed(1),
        fill: "none",
        stroke: ring === 50 ? "#CBD5E1" : "#E5E7EB",
        "stroke-width": ring === 50 ? "1.1" : "0.9",
        "stroke-dasharray": ring === 50 ? "3,3" : null,
      }));
    });

    oso.forEach(function (d, idx) {
      var a0 = -Math.PI / 2 + idx * sliceAngle + gap;
      var a1 = -Math.PI / 2 + (idx + 1) * sliceAngle - gap;
      var amid = (a0 + a1) / 2;
      var pct = Math.max(4, Math.min(100, d.percentil || 0));
      var rOuter = innerR + (pct / 100) * (maxR - innerR);
      var col = sectorColor(d.eje);

      var bgPath = [
        "M", (cx + innerR * Math.cos(a0)).toFixed(2), (cy + innerR * Math.sin(a0)).toFixed(2),
        "L", (cx + maxR * Math.cos(a0)).toFixed(2), (cy + maxR * Math.sin(a0)).toFixed(2),
        "A", maxR, maxR, 0, 0, 1, (cx + maxR * Math.cos(a1)).toFixed(2), (cy + maxR * Math.sin(a1)).toFixed(2),
        "L", (cx + innerR * Math.cos(a1)).toFixed(2), (cy + innerR * Math.sin(a1)).toFixed(2),
        "A", innerR, innerR, 0, 0, 0, (cx + innerR * Math.cos(a0)).toFixed(2), (cy + innerR * Math.sin(a0)).toFixed(2),
        "Z",
      ].join(" ");

      var slicePath = [
        "M", (cx + innerR * Math.cos(a0)).toFixed(2), (cy + innerR * Math.sin(a0)).toFixed(2),
        "L", (cx + rOuter * Math.cos(a0)).toFixed(2), (cy + rOuter * Math.sin(a0)).toFixed(2),
        "A", rOuter.toFixed(2), rOuter.toFixed(2), 0, 0, 1, (cx + rOuter * Math.cos(a1)).toFixed(2), (cy + rOuter * Math.sin(a1)).toFixed(2),
        "L", (cx + innerR * Math.cos(a1)).toFixed(2), (cy + innerR * Math.sin(a1)).toFixed(2),
        "A", innerR, innerR, 0, 0, 0, (cx + innerR * Math.cos(a0)).toFixed(2), (cy + innerR * Math.sin(a0)).toFixed(2),
        "Z",
      ].join(" ");

      var group = svgEl("g", { class: "zone-cell", tabindex: "0" });
      group.appendChild(svgEl("path", { d: bgPath, fill: "#F8FAFC", stroke: "#E2E8F0", "stroke-width": "0.9" }));
      group.appendChild(svgEl("path", { d: slicePath, fill: col, "fill-opacity": "0.88", stroke: "#FFFFFF", "stroke-width": "1.6" }));

      if (pct >= 36) {
        var pRadIn = Math.max(innerR + 18, rOuter - 17);
        group.appendChild(svgEl("text", {
          x: (cx + pRadIn * Math.cos(amid)).toFixed(1),
          y: (cy + pRadIn * Math.sin(amid) + 4).toFixed(1),
          fill: "#FFFFFF",
          "font-family": "Segoe UI, sans-serif",
          "font-size": "11.5",
          "font-weight": "800",
          "text-anchor": "middle",
        }, String(Math.round(pct))));
      } else {
        var pRadOut = Math.max(innerR + 22, rOuter + 14);
        var bx = cx + pRadOut * Math.cos(amid);
        var by = cy + pRadOut * Math.sin(amid);
        group.appendChild(svgEl("circle", {
          cx: bx.toFixed(1),
          cy: by.toFixed(1),
          r: "10.5",
          fill: "#FFFFFF",
          stroke: col,
          "stroke-width": "1.6",
        }));
        group.appendChild(svgEl("text", {
          x: bx.toFixed(1),
          y: (by + 3.6).toFixed(1),
          fill: col,
          "font-family": "Segoe UI, sans-serif",
          "font-size": "10",
          "font-weight": "800",
          "text-anchor": "middle",
        }, String(Math.round(pct))));
      }

      var cos = Math.cos(amid);
      var sin = Math.sin(amid);
      var lblR = maxR + 15;
      var lx = cx + lblR * cos;
      var ly = cy + lblR * sin;
      var anchor = Math.abs(cos) < 0.18 ? "middle" : (cos > 0 ? "start" : "end");
      var baseDy = sin > 0.35 ? 4 : (sin < -0.35 ? -6 : -1);

      group.appendChild(svgEl("text", {
        x: lx.toFixed(1),
        y: (ly + baseDy).toFixed(1),
        fill: "#1E293B",
        "font-family": "Segoe UI, sans-serif",
        "font-size": "10.8",
        "font-weight": "700",
        "text-anchor": anchor,
      }, d.eje));
      group.appendChild(svgEl("text", {
        x: lx.toFixed(1),
        y: (ly + baseDy + 12).toFixed(1),
        fill: "#5F6672",
        "font-family": "Segoe UI, sans-serif",
        "font-size": "9.8",
        "font-weight": "600",
        "text-anchor": anchor,
      }, formatUnitVal(d.eje, d.valor_real)));

      var pTop = top50[idx];
      tooltipCtrl.bind(group, function () {
        return {
          title: d.eje + " · Percentil " + fmt(d.percentil, 1),
          lines: [
            "Oso: " + formatUnitVal(d.eje, d.valor_real),
            "Mediana Top 50 LMX: " + formatUnitVal(d.eje, pTop ? pTop.valor_real : null),
          ],
        };
      });

      svg.appendChild(group);
    });

    svg.appendChild(svgEl("circle", { cx: cx, cy: cy, r: innerR, fill: "#FFFFFF", stroke: "#00205B", "stroke-width": "1.6" }));
    svg.appendChild(svgEl("text", {
      x: cx,
      y: cy + 1,
      fill: "#00205B",
      "font-family": "Segoe UI, sans-serif",
      "font-size": "12",
      "font-weight": "800",
      "text-anchor": "middle",
    }, "#28"));
    svg.appendChild(svgEl("text", {
      x: cx,
      y: cy + 12,
      fill: "#C8102E",
      "font-family": "Segoe UI, sans-serif",
      "font-size": "7.5",
      "font-weight": "800",
      "text-anchor": "middle",
    }, "OSO"));

    container.appendChild(svg);
  }

  function renderMatchDetailCard(parentEl, m, touchesById, actions) {
    var detail = el("div", { class: "match-detail-panel", role: "region", "aria-label": "Estadísticas detalladas del partido" });

    var resLabel = m.resultado === "V" ? "Victoria" : (m.resultado === "E" ? "Empate" : "Derrota");
    var head = el("div", { class: "match-detail-head" });

    var leftHead = el("div");
    var teams = el("div", { class: "match-detail-teams" });
    teams.appendChild(el("img", { src: "assets/clubs/7807.png", alt: "Chivas" }));
    teams.appendChild(el("strong", null, "Chivas"));
    teams.appendChild(el("span", { class: "match-detail-score tabular" }, m.marcador + " · " + resLabel));
    if (m.rival_team_id) {
      teams.appendChild(el("img", { src: "assets/clubs/" + m.rival_team_id + ".png", alt: m.rival }));
    }
    teams.appendChild(el("strong", null, m.rival));
    leftHead.appendChild(teams);

    leftHead.appendChild(el("div", { class: "match-detail-meta tabular" },
      m.jornada + " · " + m.fecha + " · " + m.condicion + " · " + m.dt_nombre + " (" + m.formacion_chivas + ") · " + m.pareja_mediocampo +
      " · Posesión " + fmt(m.posesion_pct, 0) + "% · xG " + fmt(m.xg_favor, 2) + "–" + fmt(m.xga_contra, 2)
    ));
    head.appendChild(leftHead);

    var rightHead = el("div", { class: "match-detail-actions" });
    var rPill = el("span", { class: "match-rating-pill tabular" }, "Rating " + (m.rating !== null ? fmt(m.rating, 2) : "N/D"));
    rPill.style.backgroundColor = ratingTierColor(m.rating);
    rightHead.appendChild(rPill);
    rightHead.appendChild(el("span", { class: "kpi-chip tabular" }, m.minutos + "' · " + (m.titular ? "Titular" : "Suplente")));

    var closeBtn = el("button", { type: "button", class: "btn-close-detail" }, "\u00D7 Cerrar");
    closeBtn.addEventListener("click", function () { actions.toggleMatch(m.match_id); });
    rightHead.appendChild(closeBtn);
    head.appendChild(rightHead);
    detail.appendChild(head);

    var grid = el("div", { class: "match-detail-grid" });

    function makeKvCol(title, rows) {
      var col = el("div", { class: "detail-col" });
      col.appendChild(el("h3", { class: "detail-col-title" }, title));
      rows.forEach(function (r) {
        var row = el("div", { class: "detail-kv-row" });
        row.appendChild(el("span", null, r.k));
        row.appendChild(el("strong", { class: "tabular" }, r.v));
        col.appendChild(row);
      });
      return col;
    }

    grid.appendChild(makeKvCol("Distribución y Creación", [
      { k: "Toques totales", v: fmtInt(m.toques) },
      { k: "Pases precisos", v: m.pases_cmp + " / " + m.pases_att + " (" + fmt(m.pases_cmp_pct, 1) + "%)" },
      { k: "Pases último tercio", v: fmtInt(m.pases_ultimo_tercio) },
      { k: "Balones largos", v: m.balones_largos_cmp + " / " + m.balones_largos_att + " (" + fmt(m.balones_largos_pct, 1) + "%)" },
      { k: "Ocasiones creadas", v: fmtInt(m.ocasiones_creadas) },
      { k: "Faltas recibidas", v: fmtInt(m.faltas_recibidas) },
    ]));

    grid.appendChild(makeKvCol("Defensa, Duelos y Disciplina", [
      { k: "Entradas + Interc.", v: m.tkl_plus_int + " (" + m.tkl_total + " ent · " + m.intercepciones + " int)" },
      { k: "Acciones defensivas", v: fmtInt(m.acciones_defensivas) },
      { k: "Recuperaciones", v: fmtInt(m.recuperaciones) },
      { k: "Bloqueos + Despejes", v: (m.bloqueos + m.despejes) + " (" + m.bloqueos + " bl · " + m.despejes + " desp)" },
      { k: "Duelos terrestres", v: m.duelos_terrestres_ganados + " / " + m.duelos_terrestres_totales + " (" + fmt(m.duelos_terrestres_pct, 1) + "%)" },
      { k: "Duelos aéreos", v: m.duelos_aereos_ganados + " / " + m.duelos_aereos_totales + " (" + (m.duelos_aereos_pct !== null ? fmt(m.duelos_aereos_pct, 1) + "%" : "—") + ")" },
      { k: "Faltas / Tarjetas", v: m.faltas_cometidas + " faltas · " + m.amarillas + " TA · " + m.rojas + " TR" },
    ]));

    // Columna 3: Mini mapa de toques exactos del partido
    var mapCol = el("div", { class: "detail-col" });
    var pts = touchesById[m.match_id] || [];
    mapCol.appendChild(el("h3", { class: "detail-col-title" }, "Toques del Partido (" + pts.length + ")"));

    var pitch = svgEl("svg", {
      class: "mini-touchmap-svg",
      viewBox: "0 0 105 68",
      role: "img",
      "aria-label": "Mapa de toques del partido frente a " + m.rival,
    });
    pitch.appendChild(svgEl("rect", { x: 0, y: 0, width: 105, height: 68, fill: "#0B1B36" }));
    drawPitchMarkings(pitch, "rgba(255,255,255,0.44)", 1);

    if (pts.length > 0) {
      var sx = 0;
      var sy = 0;
      pts.forEach(function (pt) {
        sx += pt[0];
        sy += pt[1];
        pitch.appendChild(svgEl("circle", {
          cx: pt[0],
          cy: pt[1],
          r: "1.6",
          fill: "#FACC15",
          "fill-opacity": "0.38",
        }));
        pitch.appendChild(svgEl("circle", {
          cx: pt[0],
          cy: pt[1],
          r: "0.85",
          fill: "#FFFFFF",
          "fill-opacity": "0.9",
        }));
      });
      var mcx = (sx / pts.length).toFixed(1);
      var mcy = (sy / pts.length).toFixed(1);
      pitch.appendChild(svgEl("circle", {
        cx: mcx,
        cy: mcy,
        r: "2.3",
        fill: "#C8102E",
        stroke: "#FFFFFF",
        "stroke-width": "0.75",
      }));
    }
    mapCol.appendChild(pitch);
    mapCol.appendChild(el("span", { class: "detail-kv-row tabular" }, "Punto rojo = centroide del Oso en este juego"));
    grid.appendChild(mapCol);

    detail.appendChild(grid);
    parentEl.appendChild(detail);
  }

  var TORNEO_CORTOS = {
    LMX_AP24: "Ap24",
    LMX_CL25: "Cl25",
    LMX_AP25: "Ap25",
    LMX_CL26: "Cl26",
    LMX_AP26: "Ap26",
  };

  function renderFormStrip(rootEl, payload, slice, state, actions, tooltipCtrl) {
    var allLogs = slice.match_logs || [];
    if (allLogs.length === 0) return;

    // Torneos disponibles dentro de la ventana actual en orden cronológico
    var countsByT = {};
    allLogs.forEach(function (m) {
      countsByT[m.torneo_id] = (countsByT[m.torneo_id] || 0) + 1;
    });
    var torneoOrder = (payload.meta.torneos || [])
      .map(function (t) { return t.torneo_id; })
      .filter(function (tid) { return countsByT[tid] > 0; });

    var activeFilter = state.formFilter && countsByT[state.formFilter] ? state.formFilter : "ALL";
    var filteredLogs = activeFilter === "ALL"
      ? allLogs
      : allLogs.filter(function (m) { return m.torneo_id === activeFilter; });

    var windowSize = 12;
    var useSlider = activeFilter === "ALL" && filteredLogs.length > windowSize;
    var maxOffset = useSlider ? filteredLogs.length - windowSize : 0;
    var currentOffset = useSlider
      ? (state.formOffset === null || state.formOffset === undefined
        ? maxOffset
        : Math.max(0, Math.min(maxOffset, state.formOffset)))
      : 0;

    var card = el("section", { class: "form-strip-card", "aria-label": "Historial de partidos con minutos" });
    var head = el("div", { class: "form-strip-head" });
    var titles = el("div");
    titles.appendChild(el("h2", { class: "viz-title" }, "Historial de Partidos con Minutos (" + allLogs.length + " PJ)"));
    var subP = el("p", { class: "viz-sub" }, "Explora cualquier torneo o desliza la ventana temporal · ");
    subP.appendChild(el("span", { class: "form-hint" }, "Haz clic en un partido para ver sus stats completas"));
    titles.appendChild(subP);
    head.appendChild(titles);

    var leg = el("div", { class: "legend-row" });
    [
      { color: "#1E7E45", label: ">= 7.50 Élite" },
      { color: "#00205B", label: "7.00–7.49 Sólido" },
      { color: "#B8860B", label: "6.50–6.99 Regular" },
      { color: "#C8102E", label: "< 6.50 Bajo" },
    ].forEach(function (item) {
      var sp = el("span", { class: "legend-item", style: "font-size:11px;" });
      var dt = el("span", { class: "legend-dot" });
      dt.style.backgroundColor = item.color;
      sp.appendChild(dt);
      sp.appendChild(document.createTextNode(item.label));
      leg.appendChild(sp);
    });
    head.appendChild(leg);
    card.appendChild(head);

    // Barra de segmentador por torneo + barra deslizadora
    var controlsBar = el("div", { class: "form-controls-bar" });
    if (torneoOrder.length > 1) {
      var seg = el("div", { class: "seg-control", role: "group", "aria-label": "Segmentar partidos por torneo" });
      var btnAll = el("button", {
        type: "button",
        class: "seg-btn" + (activeFilter === "ALL" ? " is-active" : ""),
      }, "Todos (" + allLogs.length + ")");
      btnAll.addEventListener("click", function () { actions.setFormFilter("ALL"); });
      seg.appendChild(btnAll);

      torneoOrder.forEach(function (tid) {
        var b = el("button", {
          type: "button",
          class: "seg-btn" + (activeFilter === tid ? " is-active" : ""),
        }, (TORNEO_CORTOS[tid] || tid) + " (" + countsByT[tid] + ")");
        b.addEventListener("click", function () { actions.setFormFilter(tid); });
        seg.appendChild(b);
      });
      controlsBar.appendChild(seg);
    }

    var sliderBar = null;
    var prevBtn = null;
    var rangeInput = null;
    var nextBtn = null;
    var rangeLabel = null;
    if (useSlider) {
      sliderBar = el("div", { class: "form-slider-bar" });
      prevBtn = el("button", { type: "button", class: "slider-step-btn", "aria-label": "Partidos anteriores", title: "Partidos anteriores" }, "\u2039");
      rangeInput = el("input", {
        type: "range",
        class: "form-slider",
        min: "0",
        max: String(maxOffset),
        value: String(currentOffset),
        "aria-label": "Deslizar ventana de partidos",
      });
      nextBtn = el("button", { type: "button", class: "slider-step-btn", "aria-label": "Partidos siguientes", title: "Partidos siguientes" }, "\u203A");
      rangeLabel = el("span", { class: "slider-range-label tabular" });

      sliderBar.appendChild(prevBtn);
      sliderBar.appendChild(rangeInput);
      sliderBar.appendChild(nextBtn);
      sliderBar.appendChild(rangeLabel);
      controlsBar.appendChild(sliderBar);
    }
    if (controlsBar.childNodes.length > 0) {
      card.appendChild(controlsBar);
    }

    var contentWrap = el("div");
    card.appendChild(contentWrap);

    function drawWindow(offset) {
      var visible = useSlider
        ? filteredLogs.slice(offset, offset + windowSize)
        : filteredLogs;
      var rated = visible.filter(function (m) { return m.rating !== null && m.rating !== undefined; });
      var selectedMatch = visible.find(function (m) { return m.match_id === state.selectedMatchId; }) || null;

      if (useSlider && rangeLabel && prevBtn && nextBtn && rangeInput) {
        var firstDate = visible[0] ? visible[0].fecha : "";
        var lastDate = visible[visible.length - 1] ? visible[visible.length - 1].fecha : "";
        rangeLabel.textContent =
          "Partidos " + (offset + 1) + "–" + (offset + visible.length) + " de " + filteredLogs.length +
          " (" + firstDate.slice(2) + " → " + lastDate.slice(2) + ")";
        prevBtn.disabled = offset <= 0;
        nextBtn.disabled = offset >= maxOffset;
        rangeInput.value = String(offset);
      }

      contentWrap.replaceChildren();
      var body = el("div", { class: "form-strip-body" });

      var spBox = el("div", { class: "sparkline-box" });
      var W = 220;
      var H = 84;
      var padX = 10;
      var padTop = 16;
      var padBottom = 10;
      var minR = 5.8;
      var maxR = 8.5;
      var spSvg = svgEl("svg", {
        class: "sparkline-svg",
        viewBox: "0 0 " + W + " " + H,
        role: "img",
        "aria-label": "Tendencia de calificación partido a partido",
      });

      function yPos(val) {
        var t = (Math.max(minR, Math.min(maxR, val)) - minR) / (maxR - minR);
        return H - padBottom - t * (H - padTop - padBottom);
      }

      var y70 = yPos(7.0);
      spSvg.appendChild(svgEl("text", {
        x: padX,
        y: "9",
        fill: "#475569",
        "font-family": "Segoe UI, sans-serif",
        "font-size": "8",
        "font-weight": "700",
      }, "Tendencia rating · línea 7.00"));
      spSvg.appendChild(svgEl("line", {
        x1: padX,
        y1: y70.toFixed(1),
        x2: W - padX,
        y2: y70.toFixed(1),
        stroke: "#94A3B8",
        "stroke-width": "1",
        "stroke-dasharray": "3,3",
      }));

      if (rated.length >= 2) {
        var pts = rated.map(function (m, idx) {
          var x = padX + (idx * (W - 2 * padX)) / (rated.length - 1);
          var y = yPos(m.rating);
          return { x: x, y: y, m: m };
        });
        var pathD = pts.map(function (pt, idx) {
          return (idx === 0 ? "M " : "L ") + pt.x.toFixed(1) + " " + pt.y.toFixed(1);
        }).join(" ");
        var areaD = pathD + " L " + pts[pts.length - 1].x.toFixed(1) + " " + (H - padBottom) + " L " + pts[0].x.toFixed(1) + " " + (H - padBottom) + " Z";

        spSvg.appendChild(svgEl("path", { d: areaD, fill: "rgba(0, 32, 91, 0.08)" }));
        spSvg.appendChild(svgEl("path", {
          d: pathD,
          fill: "none",
          stroke: "#00205B",
          "stroke-width": "1.8",
          "stroke-linejoin": "round",
        }));

        pts.forEach(function (pt) {
          var isSel = pt.m.match_id === state.selectedMatchId;
          var dot = svgEl("circle", {
            class: "radar-node",
            cx: pt.x.toFixed(1),
            cy: pt.y.toFixed(1),
            r: isSel ? "4.6" : "3.2",
            fill: ratingTierColor(pt.m.rating),
            stroke: isSel ? "#E5B842" : "#FFFFFF",
            "stroke-width": isSel ? "1.8" : "1.1",
            tabindex: "0",
            role: "button",
            "aria-label": "Ver detalle de " + pt.m.jornada + " contra " + pt.m.rival,
          });
          dot.addEventListener("click", function () { actions.toggleMatch(pt.m.match_id); });
          tooltipCtrl.bind(dot, function () {
            return {
              title: pt.m.jornada + " vs " + pt.m.rival + " (" + pt.m.marcador + ")",
              lines: [
                pt.m.fecha + " · Rating " + fmt(pt.m.rating, 2),
                "Clic para abrir ficha y mapa de toques",
              ],
            };
          });
          spSvg.appendChild(dot);
        });
      }
      spBox.appendChild(spSvg);
      body.appendChild(spBox);

      var grid = el("div", { class: "form-matches-grid" });
      visible.forEach(function (m) {
        var isSel = m.match_id === state.selectedMatchId;
        var chip = el("button", {
          type: "button",
          class: "match-chip" + (isSel ? " is-selected" : ""),
          "aria-pressed": isSel ? "true" : "false",
        });
        var top = el("div", { class: "match-chip-top" });
        if (m.rival_team_id) {
          top.appendChild(el("img", {
            class: "match-crest",
            src: "assets/clubs/" + m.rival_team_id + ".png",
            alt: m.rival,
          }));
        }
        var tTag = activeFilter === "ALL" && m.torneo_id ? (TORNEO_CORTOS[m.torneo_id] || "") + " " : "";
        top.appendChild(el("span", null, tTag + (m.jornada || m.condicion_corta)));
        chip.appendChild(top);

        chip.appendChild(el("span", { class: "match-score tabular" }, m.condicion_corta + " " + m.marcador));

        var pill = el("span", { class: "match-rating-pill tabular" }, m.rating !== null ? fmt(m.rating, 2) : "—");
        pill.style.backgroundColor = ratingTierColor(m.rating);
        chip.appendChild(pill);

        chip.addEventListener("click", function () { actions.toggleMatch(m.match_id); });

        tooltipCtrl.bind(chip, function () {
          return {
            title: (TORNEO_CORTOS[m.torneo_id] || "") + " " + m.jornada + " · vs " + m.rival + " (" + m.marcador + " · " + m.resultado + ")",
            lines: [
              m.fecha + " · " + m.minutos + " min (" + (m.titular ? "Titular" : "Suplente") + ")",
              "Tkl+Int: " + m.tkl_plus_int + " · Acc.Def: " + m.acciones_defensivas + " · Pase: " + fmt(m.pases_cmp_pct, 1) + "%",
              "Clic para ver stats y mapa del partido",
            ],
          };
        });

        grid.appendChild(chip);
      });
      body.appendChild(grid);
      contentWrap.appendChild(body);

      if (selectedMatch) {
        renderMatchDetailCard(contentWrap, selectedMatch, payload.panel1_oso.match_touches_by_id || {}, actions);
      }
    }

    if (useSlider && rangeInput && prevBtn && nextBtn) {
      rangeInput.addEventListener("input", function () {
        var val = Number(rangeInput.value);
        currentOffset = val;
        state.formOffset = val;
        drawWindow(val);
      });
      rangeInput.addEventListener("change", function () {
        actions.setFormOffset(Number(rangeInput.value));
      });
      prevBtn.addEventListener("click", function () {
        actions.setFormOffset(Math.max(0, currentOffset - 6));
      });
      nextBtn.addEventListener("click", function () {
        actions.setFormOffset(Math.min(maxOffset, currentOffset + 6));
      });
    }

    drawWindow(currentOffset);
    rootEl.appendChild(card);
  }

  function formatDeltaBadge(val, digits, unit, suffix) {
    if (val === null || val === undefined) return null;
    var sign = val > 0 ? "+" : "";
    return {
      text: sign + Number(val).toFixed(digits) + unit + " " + suffix,
      positive: val > 0,
      negative: val < 0,
    };
  }

  function renderPanel1(rootEl, sidebarEl, payload, state, actions, tooltipCtrl) {
    var slice = payload.panel1_oso.slices[state.scope] || payload.panel1_oso.slices["Era Milito"];
    renderSidebar(sidebarEl, payload, slice);

    rootEl.replaceChildren();

    var ctxBar = el("div", { class: "context-bar" });
    var pill = el("span", { class: "context-pill" });
    pill.appendChild(el("span", { class: "context-dot" }));
    pill.appendChild(document.createTextNode("Ventana activa: " + slice.label + " · " + slice.partidos_chivas_totales + " PJ del equipo"));
    ctxBar.appendChild(pill);
    ctxBar.appendChild(el("span", { class: "tabular" }, "Muestra de toques analizados: " + fmtInt(slice.mapa_calor.total_toques) + " intervenciones"));
    rootEl.appendChild(ctxBar);

    var k = slice.kpis;
    var p = slice.percentiles || {};
    var dv = slice.deltas_vs || null;
    var dvSuf = dv ? dv.suffix : "";

    var ratingNum = k.rating_fotmob || 0;
    var ratingTierClass = ratingNum >= 7.5 ? "fotmob-pill--elite" : (ratingNum >= 7.0 ? "" : "fotmob-pill--mid");
    var ratingTierLabel = ratingNum >= 7.5 ? "Élite" : (ratingNum >= 7.0 ? "Sólido LMX" : "Regular LMX");

    var kpiDefs = [
      {
        label: "PJ (Con Minutos)",
        value: String(k.pj),
        foot: fmtInt(k.minutos_totales) + " min acumulados",
        chip: null,
        delta: null,
      },
      {
        label: "% Titularidad",
        value: fmt(k.pct_titularidad, 1) + "%",
        foot: k.titularidades + " de " + k.pj + " partidos",
        chip: null,
        delta: dv ? formatDeltaBadge(dv.pct_titularidad, 1, "pp", dvSuf) : null,
      },
      {
        label: "Titularidades",
        value: String(k.titularidades),
        foot: "XI inicial Liga MX",
        chip: null,
        delta: null,
      },
      {
        label: "Rating FotMob",
        value: fmt(k.rating_fotmob, 2),
        foot: "Calificación media",
        pillClass: ratingTierClass,
        pillText: ratingTierLabel,
        delta: dv ? formatDeltaBadge(dv.rating_fotmob, 2, "", dvSuf) : null,
      },
      {
        label: "Oso Tkl + Int / 90",
        value: fmt(k.tkl_int_90, 2),
        foot: "Recuperación directa",
        chip: p.tkl_int_90 != null ? "P" + Math.round(p.tkl_int_90) + " LMX" : null,
        positive: true,
        delta: dv ? formatDeltaBadge(dv.tkl_int_90, 2, "", dvSuf) : null,
      },
      {
        label: "Oso Acciones Defensivas / 90",
        value: fmt(k.acciones_defensivas_90, 2),
        foot: "Tkl + Int + Bloq + Desp",
        chip: p.acc_def_90 != null ? "P" + Math.round(p.acc_def_90) + " LMX" : null,
        positive: true,
        delta: dv ? formatDeltaBadge(dv.acciones_defensivas_90, 2, "", dvSuf) : null,
      },
      {
        label: "Oso Pases Completados / 90",
        value: fmt(k.pases_completados_90, 1),
        foot: "Volumen distribución",
        chip: p.pases_precisos_90 != null ? "P" + Math.round(p.pases_precisos_90) + " LMX" : null,
        positive: true,
        delta: dv ? formatDeltaBadge(dv.pases_completados_90, 1, "", dvSuf) : null,
      },
      {
        label: "Oso % Precisión de Pase",
        value: fmt(k.pct_precision_pase, 1) + "%",
        foot: "Largo: " + fmt(k.pct_pase_largo, 1) + "%",
        chip: p.pct_pase != null ? "P" + Math.round(p.pct_pase) + " LMX" : null,
        positive: false,
        delta: dv ? formatDeltaBadge(dv.pct_precision_pase, 1, "pp", dvSuf) : null,
      },
    ];

    var kpiGrid = el("section", { class: "kpi-grid-8", "aria-label": "Indicadores clave del Oso González" });
    kpiDefs.forEach(function (item) {
      var card = el("article", { class: "kpi-card" });
      card.appendChild(el("div", { class: "kpi-label" }, item.label));

      var main = el("div", { class: "kpi-main" });
      main.appendChild(el("div", { class: "kpi-value tabular" }, item.value));
      if (item.pillText) {
        main.appendChild(el("span", { class: "fotmob-pill " + (item.pillClass || "") }, item.pillText));
      }
      card.appendChild(main);

      var foot = el("div", { class: "kpi-meta" });
      foot.appendChild(el("span", null, item.foot));

      var badges = el("span", { class: "kpi-badges" });
      if (item.delta && item.delta.text) {
        var dCls = "kpi-chip tabular" + (item.delta.positive ? " kpi-chip--delta-up" : (item.delta.negative ? " kpi-chip--delta-down" : ""));
        badges.appendChild(el("span", { class: dCls }, item.delta.text));
      }
      if (item.chip) {
        badges.appendChild(el("span", {
          class: "kpi-chip tabular" + (item.positive ? " kpi-chip--positive" : ""),
        }, item.chip));
      }
      if (badges.childNodes.length > 0) {
        foot.appendChild(badges);
      }
      card.appendChild(foot);
      kpiGrid.appendChild(card);
    });
    rootEl.appendChild(kpiGrid);

    renderFormStrip(rootEl, payload, slice, state, actions, tooltipCtrl);

    var vizGrid = el("section", { class: "viz-grid-2" });

    var pitchCard = el("article", { class: "viz-card" });
    var pitchHead = el("div", { class: "viz-header" });
    var pitchTitles = el("div");
    pitchTitles.appendChild(el("h2", { class: "viz-title" }, "% Toques por Zona"));
    pitchTitles.appendChild(el("p", { class: "viz-sub" },
      state.pitchMode === "heatmap"
        ? "Densidad KDE con contornos topográficos sobre cancha táctica"
        : "Distribución porcentual exacta en 15 zonas tácticas"
    ));
    pitchHead.appendChild(pitchTitles);

    var segPitch = el("div", { class: "seg-control", role: "group", "aria-label": "Modo del mapa de toques" });
    [
      { id: "zones", label: "15 Zonas %" },
      { id: "heatmap", label: "Mapa de Calor" },
    ].forEach(function (opt) {
      var b = el("button", {
        type: "button",
        class: "seg-btn" + (state.pitchMode === opt.id ? " is-active" : ""),
      }, opt.label);
      b.addEventListener("click", function () { actions.setPitchMode(opt.id); });
      segPitch.appendChild(b);
    });
    pitchHead.appendChild(segPitch);
    pitchCard.appendChild(pitchHead);

    var pitchStage = el("div", { class: "pitch-stage" });
    if (state.pitchMode === "heatmap") {
      renderHeatmapAnalitico(pitchStage, slice);
    } else {
      renderPitch15Zones(pitchStage, slice, tooltipCtrl);
    }
    pitchCard.appendChild(pitchStage);

    var pitchFoot = el("div", { class: "viz-footer" });
    pitchFoot.appendChild(el("span", { class: "tabular" },
      "Centroide: (" + fmt(slice.mapa_calor.centroide_x, 1) + "m, " + fmt(slice.mapa_calor.centroide_y, 1) + "m) · Dispersión: " + fmt(slice.mapa_calor.radio_dispersion_m, 1) + "m"
    ));
    var heatScale = el("div", { class: "heat-scale", "aria-hidden": "true" });
    heatScale.appendChild(el("span", null, state.pitchMode === "heatmap" ? "Baja" : "0%"));
    heatScale.appendChild(el("span", { class: state.pitchMode === "heatmap" ? "heat-bar--kde" : "heat-bar" }));
    heatScale.appendChild(el("span", null, state.pitchMode === "heatmap" ? "Alta" : "15%+"));
    pitchFoot.appendChild(heatScale);
    pitchCard.appendChild(pitchFoot);
    vizGrid.appendChild(pitchCard);

    var radarCard = el("article", { class: "viz-card" });
    var radarHead = el("div", { class: "viz-header" });
    var radarTitles = el("div");
    radarTitles.appendChild(el("h2", { class: "viz-title" }, "Comparativa de Calidad"));
    radarTitles.appendChild(el("p", { class: "viz-sub" },
      state.radarMode === "pie"
        ? "Percentiles por eje frente a mediocentros Liga MX (0–100)"
        : "Oso González vs. Top 50 y Élite Top 5 Liga MX (" + slice.alcance_radar + ")"
    ));
    radarHead.appendChild(radarTitles);

    var segRadar = el("div", { class: "seg-control", role: "group", "aria-label": "Modo comparativo" });
    [
      { id: "radar", label: "Radar 8 Ejes" },
      { id: "pie", label: "Pastel Percentiles" },
    ].forEach(function (opt) {
      var b = el("button", {
        type: "button",
        class: "seg-btn" + (state.radarMode === opt.id ? " is-active" : ""),
      }, opt.label);
      b.addEventListener("click", function () { actions.setRadarMode(opt.id); });
      segRadar.appendChild(b);
    });
    radarHead.appendChild(segRadar);
    radarCard.appendChild(radarHead);

    var radarStage = el("div", { class: "pitch-stage" });
    if (state.radarMode === "pie") {
      renderPastelPercentiles(radarStage, slice, tooltipCtrl);
    } else {
      renderRadarSvg(radarStage, slice, state.showElite, tooltipCtrl);
    }
    radarCard.appendChild(radarStage);

    var radarFoot = el("div", { class: "viz-footer" });
    var legend = el("div", { class: "legend-row" });
    if (state.radarMode === "pie") {
      [
        { color: "#C8102E", label: "Trabajo Físico" },
        { color: "#00205B", label: "Equilibrio y Pase" },
        { color: "#B8860B", label: "Progresión" },
      ].forEach(function (lg) {
        var item = el("span", { class: "legend-item" });
        var dot = el("span", { class: "legend-dot" });
        dot.style.backgroundColor = lg.color;
        item.appendChild(dot);
        item.appendChild(document.createTextNode(lg.label));
        legend.appendChild(item);
      });
    } else {
      [
        { color: "#C8102E", label: "Oso González" },
        { color: "#00205B", label: "Top 50 Liga MX" },
      ].concat(state.showElite ? [{ color: "#B8860B", label: "Élite Top 5" }] : []).forEach(function (lg) {
        var item = el("span", { class: "legend-item" });
        var dot = el("span", { class: "legend-dot" });
        dot.style.backgroundColor = lg.color;
        item.appendChild(dot);
        item.appendChild(document.createTextNode(lg.label));
        legend.appendChild(item);
      });
    }
    radarFoot.appendChild(legend);

    if (state.radarMode === "radar") {
      var chkLabel = el("label", { class: "toggle-inline" });
      var chk = el("input", { type: "checkbox" });
      chk.checked = Boolean(state.showElite);
      chk.addEventListener("change", function () { actions.setShowElite(chk.checked); });
      chkLabel.appendChild(chk);
      chkLabel.appendChild(document.createTextNode("Ref. Élite Top 5"));
      radarFoot.appendChild(chkLabel);
    }

    radarCard.appendChild(radarFoot);
    vizGrid.appendChild(radarCard);

    rootEl.appendChild(vizGrid);
  }

  global.Panel1Module = {
    render: renderPanel1,
  };
})(window);
