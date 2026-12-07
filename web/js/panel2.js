(function () {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";

  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (attrs[k] === null || attrs[k] === undefined) return;
        if (k === "class") node.className = attrs[k];
        else node.setAttribute(k, String(attrs[k]));
      });
    }
    if (children !== undefined && children !== null) {
      if (Array.isArray(children)) {
        children.forEach(function (ch) {
          if (ch !== null && ch !== undefined) {
            node.appendChild(typeof ch === "string" ? document.createTextNode(ch) : ch);
          }
        });
      } else if (typeof children === "string") {
        node.textContent = children;
      } else {
        node.appendChild(children);
      }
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
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function fmt(val, digits) {
    if (val === null || val === undefined || Number.isNaN(val)) return "N/D";
    return Number(val).toFixed(digits === undefined ? 2 : digits);
  }

  function fmtInt(val) {
    if (val === null || val === undefined) return "0";
    return Number(val).toLocaleString("en-US");
  }

  function shortTorneoLabel(tid) {
    var m = { LMX_AP24: "Ap24", LMX_CL25: "Cl25", LMX_AP25: "Ap25", LMX_CL26: "Cl26", LMX_AP26: "Ap26" };
    return m[tid] || tid;
  }

  function shortPlayerName(name) {
    var m = {
      'Fernando "Oso" González': "Oso #28",
      "Omar Govea": "Govea #6",
      "Luis Romo": "Romo",
      "Diego Campillo": "Campillo",
      "Daniel Aguirre": "Aguirre",
      "Efraín Álvarez": "Efraín Á.",
      "Brian Gutiérrez": "B. Gutiérrez",
      "Kevin Castañeda": "Castañeda",
      "Érick Gutiérrez": "Gutiérrez",
      "Fernando Beltrán": "Beltrán",
      "Roberto Alvarado": "Alvarado",
      "Bryan González": "B. González",
      "Víctor Guzmán": "Guzmán",
    };
    return m[name] || name.split(" ").slice(-1)[0];
  }

  function sitGroupMatches(sit, group) {
    if (group === "ALL") return true;
    if (group === "RegularPlay") return sit === "RegularPlay" || sit === "IndividualPlay";
    if (group === "FastBreak") return sit === "FastBreak";
    if (group === "SetPiece") {
      return sit === "FromCorner" || sit === "SetPiece" || sit === "FreeKick" || sit === "ThrowInSetPiece" || sit === "Penalty";
    }
    return true;
  }

  function sitSpanish(sit) {
    var m = {
      RegularPlay: "Juego Abierto",
      FromCorner: "Tiro de Esquina",
      FastBreak: "Contragolpe",
      SetPiece: "Balón Parado",
      FreeKick: "Tiro Libre",
      Penalty: "Penal",
      ThrowInSetPiece: "Saque de Banda",
      IndividualPlay: "Jugada Individual",
    };
    return m[sit] || sit;
  }

  function makeFmItem(label, valueText, pct, warn) {
    var li = el("li", { class: "fm-stat-item" });
    var row = el("div", { class: "fm-stat-row" });
    row.appendChild(el("span", { class: "fm-stat-label" }, label));
    row.appendChild(el("span", { class: "fm-stat-val tabular" }, valueText));
    var track = el("div", { class: "fm-bar-track" });
    var clamped = Math.max(4, Math.min(100, Number(pct) || 0));
    track.appendChild(el("div", {
      class: "fm-bar-fill" + (warn ? " fm-bar-fill--warn" : ""),
      style: "width:" + clamped + "%",
    }));
    li.appendChild(row);
    li.appendChild(track);
    return li;
  }

  function addDeltaChip(wrap, deltaVal, suffix, digits, invertBetter, unit) {
    if (deltaVal === null || deltaVal === undefined) return;
    var sign = deltaVal > 0 ? "+" : "";
    var good = invertBetter ? deltaVal < 0 : deltaVal > 0;
    var cls = deltaVal === 0 ? "kpi-chip" : good ? "kpi-chip kpi-chip--delta-up" : "kpi-chip kpi-chip--delta-down";
    wrap.appendChild(el("span", { class: cls + " tabular" }, sign + Number(deltaVal).toFixed(digits) + (unit || "") + " " + suffix));
  }

  function makeVizTabs(options, activeId, ariaLabel, onSelect) {
    var wrap = el("div", { class: "viz-tabs", role: "tablist", "aria-label": ariaLabel });
    options.forEach(function (opt) {
      var isAct = opt[0] === activeId;
      var btn = el("button", {
        type: "button",
        role: "tab",
        "aria-selected": isAct ? "true" : "false",
        class: "viz-tab" + (isAct ? " is-active" : ""),
      }, opt[1]);
      btn.addEventListener("click", function () { onSelect(opt[0]); });
      wrap.appendChild(btn);
    });
    return wrap;
  }

  function makeFilterGroup(labelText, options, activeId, onSelect) {
    var grp = el("div", { class: "filter-group" });
    if (labelText) grp.appendChild(el("span", { class: "filter-label" }, labelText));
    options.forEach(function (opt) {
      var btn = el("button", {
        type: "button",
        class: "filter-chip" + (opt[0] === activeId ? " is-active" : ""),
      }, opt[1]);
      btn.addEventListener("click", function () { onSelect(opt[0]); });
      grp.appendChild(btn);
    });
    return grp;
  }

  function makeSpotlight(title, statsPairs, onClear) {
    var box = el("div", { class: "p2-spotlight" });
    var info = el("div", { class: "p2-spotlight-info" });
    info.appendChild(el("div", { class: "p2-spotlight-title" }, title));
    var row = el("div", { class: "p2-spotlight-stats tabular" });
    statsPairs.forEach(function (pair) {
      var sp = el("span");
      sp.appendChild(document.createTextNode(pair[0] + ": "));
      sp.appendChild(el("strong", null, pair[1]));
      row.appendChild(sp);
    });
    info.appendChild(row);
    box.appendChild(info);
    var clr = el("button", { type: "button", class: "p2-clear-btn" }, "✕ Limpiar");
    clr.addEventListener("click", onClear);
    box.appendChild(clr);
    return box;
  }

  /* ==================== SIDEBAR PANEL 02 (100% APROVECHADA) ==================== */
  function renderSidebar(sidebarEl, slice) {
    sidebarEl.replaceChildren();
    var sr = slice.sidebar_resumen || {};
    var k = slice.kpis;
    var z14 = slice.zona14_resumen || {};
    var extra = slice.perfil_colectivo_extra || {};
    var lv = slice.local_visitante || {};
    var forms = slice.formaciones || [];
    var chivasDup = (slice.duplas_lmx || []).find(function (d) { return d.es_chivas; }) || {};

    // Split-Hero Broadcast con 2 fotos reales claras (#28 Oso + #6 Govea)
    var hero = el("div", { class: "hero-split-card" });
    var hLeft = el("div", { class: "hero-split-half hero-split-half--oso" });
    hLeft.appendChild(el("img", { src: "assets/players/oso_hero_panel1.jpg", alt: "Fernando Oso González #28" }));
    var hRight = el("div", { class: "hero-split-half hero-split-half--govea" });
    hRight.appendChild(el("img", { src: "assets/players/govea_hero_panel2.jpg", alt: "Omar Govea #6" }));
    hero.appendChild(hLeft);
    hero.appendChild(hRight);

    hero.appendChild(el("span", { class: "hero-dorsal-pill hero-dorsal-pill--left tabular" }, "#28 OSO"));
    hero.appendChild(el("span", { class: "hero-dorsal-pill hero-dorsal-pill--right tabular" }, "#6 GOVEA"));

    var overlay = el("div", { class: "hero-split-overlay" });
    overlay.appendChild(el("h2", null, "EL ANCLA Y EL BLOQUE"));
    overlay.appendChild(el("p", { class: "sidebar-role" }, "#28 Oso González + #6 Omar Govea"));
    hero.appendChild(overlay);
    sidebarEl.appendChild(hero);

    // Bio Grid 3x2
    var bioSec = el("section", { class: "sidebar-section" });
    var bio = el("div", { class: "bio-grid" });
    [
      ["BALANCE", sr.record_ved || "N/D"],
      ["MUESTRA", (k.pj || 0) + " PJ"],
      ["POSESIÓN", sr.posesion_media !== null && sr.posesion_media !== undefined ? fmt(sr.posesion_media, 1) + "%" : "N/D"],
      ["xG DIFF / PJ", sr.xg_diff_partido !== null && sr.xg_diff_partido !== undefined ? (sr.xg_diff_partido >= 0 ? "+" : "") + fmt(sr.xg_diff_partido, 2) : "N/D"],
      ["DUPLA BASE", (sr.oso_govea_pj || 0) + " PJ"],
      ["MIN. DUPLA", chivasDup.minutos_combinados ? fmtInt(chivasDup.minutos_combinados) + "'" : "N/D"],
    ].forEach(function (pair) {
      var cell = el("div", { class: "bio-cell" });
      cell.appendChild(el("span", { class: "bio-k" }, pair[0]));
      cell.appendChild(el("span", { class: "bio-v tabular" }, pair[1]));
      bio.appendChild(cell);
    });
    bioSec.appendChild(bio);
    sidebarEl.appendChild(bioSec);

    // Vs. Otros Dúos en Chivas
    var duosSec = el("section", { class: "sidebar-section" });
    duosSec.appendChild(el("h3", { class: "sidebar-heading" }, "VS. OTROS DÚOS EN CHIVAS"));
    var ulDuos = el("ul", { class: "fm-stat-list" });
    var toBarPct = function (ppp) { return ppp !== null && ppp !== undefined ? Math.min(100, (ppp / 3.0) * 100) : 0; };
    ulDuos.appendChild(makeFmItem("Oso + Govea (" + (sr.oso_govea_pj || 0) + " PJ)", fmt(sr.oso_govea_ppp, 2) + " PPP", toBarPct(sr.oso_govea_ppp), false));
    ulDuos.appendChild(makeFmItem("Otros socios (" + (sr.otros_socios_pj || 0) + " PJ)", fmt(sr.otros_socios_ppp, 2) + " PPP", toBarPct(sr.otros_socios_ppp), false));
    ulDuos.appendChild(makeFmItem("Oso + Luis Romo (" + (sr.oso_romo_pj || 0) + " PJ)", fmt(sr.oso_romo_ppp, 2) + " PPP", toBarPct(sr.oso_romo_ppp), true));
    ulDuos.appendChild(makeFmItem("Sin Oso Titular (" + (sr.sin_oso_pj || 0) + " PJ)", fmt(sr.sin_oso_ppp, 2) + " PPP", toBarPct(sr.sin_oso_ppp), false));
    duosSec.appendChild(ulDuos);

    if (sr.ventaja_govea_vs_otros !== null && sr.ventaja_govea_vs_otros !== undefined) {
      var v = sr.ventaja_govea_vs_otros;
      var hl = el("div", { class: "sidebar-highlight-pill" });
      hl.appendChild(el("span", null, "Ventaja Govea vs otros socios"));
      hl.appendChild(el("strong", { class: "tabular" }, (v >= 0 ? "+" : "") + fmt(v, 2) + " PPP"));
      duosSec.appendChild(hl);
    }
    sidebarEl.appendChild(duosSec);

    // Vs. Dobles Pivotes Liga MX
    var lmxSec = el("section", { class: "sidebar-section" });
    lmxSec.appendChild(el("h3", { class: "sidebar-heading" }, "VS. DOBLES PIVOTES LIGA MX"));
    var ulLmx = el("ul", { class: "fm-stat-list" });
    var dupLabel = chivasDup.dupla_corta ? chivasDup.dupla_corta.replace("Chivas ", "") : "(Oso + Govea)";
    ulLmx.appendChild(makeFmItem("Índice Ancla " + dupLabel, fmt(chivasDup.indice_ancla, 1) + " (#" + (chivasDup.ranking_ancla || "?") + "/19)", chivasDup.indice_ancla || 0, false));
    ulLmx.appendChild(makeFmItem("Pases Precisos/90", fmt(chivasDup.pases_precisos_90, 1) + " (#" + (chivasDup.ranking_pases || "?") + " LMX)", Math.min(100, ((chivasDup.pases_precisos_90 || 0) / 112) * 100), false));
    ulLmx.appendChild(makeFmItem("% Precisión Pase", fmt(chivasDup.pases_cmp_pct, 1) + "%", chivasDup.pases_cmp_pct || 0, false));
    ulLmx.appendChild(makeFmItem("Tkl + Int / 90", fmt(chivasDup.tkl_plus_int_90, 2) + " (#" + (chivasDup.ranking_tkl || "?") + "/19)", Math.min(100, ((chivasDup.tkl_plus_int_90 || 0) / 9.0) * 100), false));
    lmxSec.appendChild(ulLmx);
    sidebarEl.appendChild(lmxSec);

    // Volumen y Dominio Colectivo (Nuevo bloque web)
    var volSec = el("section", { class: "sidebar-section" });
    volSec.appendChild(el("h3", { class: "sidebar-heading" }, "VOLUMEN Y DOMINIO COLECTIVO"));
    var ulVol = el("ul", { class: "fm-stat-list" });
    ulVol.appendChild(makeFmItem("Precisión Pase Equipo", fmt(extra.pases_cmp_pct_equipo, 1) + "%", extra.pases_cmp_pct_equipo || 0, false));
    ulVol.appendChild(makeFmItem("Tiros a Favor / Contra", fmt(extra.tiros_favor_p, 1) + " vs " + fmt(extra.tiros_contra_p, 1), Math.min(100, ((extra.tiros_favor_p || 0) / 20) * 100), false));
    volSec.appendChild(ulVol);

    var chips2x2 = el("div", { class: "mini-metrics-2x2" });
    [
      ["Goles F / C", fmt(extra.goles_favor_p, 2) + " · " + fmt(extra.goles_contra_p, 2)],
      ["Big Ch. F/C", fmt(extra.big_chances_favor_p, 2) + " · " + fmt(extra.big_chances_contra_p, 2)],
      ["Tiros Área/PJ", fmt(extra.tiros_contra_area_p, 1) + " rec."],
      ["Dist. Pivotes", sr.distancia_oso_govea_m !== null && sr.distancia_oso_govea_m !== undefined ? fmt(sr.distancia_oso_govea_m, 1) + " m" : "N/D"],
    ].forEach(function (pair) {
      var ch = el("div", { class: "mini-metric-chip" });
      ch.appendChild(el("span", null, pair[0]));
      ch.appendChild(el("strong", { class: "tabular" }, pair[1]));
      chips2x2.appendChild(ch);
    });
    volSec.appendChild(chips2x2);
    sidebarEl.appendChild(volSec);

    // Sistemas Tácticos / Formaciones (Nuevo bloque web)
    if (forms.length) {
      var fmSec = el("section", { class: "sidebar-section" });
      fmSec.appendChild(el("h3", { class: "sidebar-heading" }, "SISTEMAS TÁCTICOS (FORMACIONES)"));
      var fList = el("div", { class: "form-bars-compact" });
      var maxPj = Math.max(1, forms[0].pj || 1);
      forms.slice(0, 4).forEach(function (fm) {
        var r = el("div", { class: "p2-form-row" });
        r.appendChild(el("span", { class: "p2-form-sys tabular" }, fm.formacion));
        var tr = el("div", { class: "p2-form-track" });
        tr.appendChild(el("div", { class: "p2-form-fill", style: "width:" + Math.max(8, (fm.pj / maxPj) * 100).toFixed(0) + "%" }));
        r.appendChild(tr);
        r.appendChild(el("span", { class: "p2-form-stat tabular" }, fm.pj + " PJ · " + fmt(fm.ppp, 2)));
        fList.appendChild(r);
      });
      fmSec.appendChild(fList);
      sidebarEl.appendChild(fmSec);
    }

    // Local (Akron) vs Visitante (Nuevo bloque web)
    if (lv.local && lv.visitante) {
      var haSec = el("section", { class: "sidebar-section" });
      haSec.appendChild(el("h3", { class: "sidebar-heading" }, "LOCAL (AKRON) VS. VISITANTE"));
      var haGrid = el("div", { class: "sidebar-home-away" });
      [
        ["LOCAL (" + lv.local.pj + " PJ)", lv.local],
        ["VISITA (" + lv.visitante.pj + " PJ)", lv.visitante],
      ].forEach(function (item) {
        var card = el("div", { class: "ha-card" });
        card.appendChild(el("span", { class: "ha-title" }, item[0]));
        card.appendChild(el("span", { class: "ha-main tabular" }, fmt(item[1].ppp, 2) + " PPP"));
        card.appendChild(el("span", { class: "ha-sub tabular" }, item[1].record_ved + " · " + fmt(item[1].cs_pct, 0) + "% CS"));
        card.appendChild(el("span", { class: "ha-sub tabular" }, "xG " + fmt(item[1].xg, 2) + " · xGA " + fmt(item[1].xga, 2)));
        haGrid.appendChild(card);
      });
      haSec.appendChild(haGrid);
      sidebarEl.appendChild(haSec);
    }

    // Rendimiento vs Top 6 Liga MX (Sidebar)
    var sinData = slice.sinergia_oso_govea || {};
    var top6 = sinData.vs_top6 || {};
    if (top6.con_duo || top6.otros) {
      var b6Sec = el("section", { class: "sidebar-section" });
      b6Sec.appendChild(el("h3", { class: "sidebar-heading" }, "RENDIMIENTO VS. TOP 6 LIGA MX"));
      var b6Grid = el("div", { class: "sidebar-home-away" });
      [
        ["OSO + GOVEA", top6.con_duo],
        ["OTROS / SIN OSO", top6.otros],
      ].forEach(function (pair) {
        var box6 = el("div", { class: "ha-card" });
        box6.appendChild(el("span", { class: "ha-title" }, pair[0]));
        if (pair[1]) {
          box6.appendChild(el("span", { class: "ha-main tabular" }, fmt(pair[1].ppp, 2) + " PPP"));
          box6.appendChild(el("span", { class: "ha-sub tabular" }, pair[1].pj + " PJ · " + pair[1].record_ved));
          box6.appendChild(el("span", { class: "ha-sub tabular" }, fmt(pair[1].cs_pct, 1) + "% CS"));
        } else {
          box6.appendChild(el("span", { class: "ha-main tabular" }, "0 PJ"));
          box6.appendChild(el("span", { class: "ha-sub" }, "Sin muestra"));
        }
        b6Grid.appendChild(box6);
      });
      b6Sec.appendChild(b6Grid);
      sidebarEl.appendChild(b6Sec);
    }

    // Lectura Táctica Colectiva + Blindaje Zona 14
    var tacSec = el("section", { class: "sidebar-section" });
    tacSec.appendChild(el("h3", { class: "sidebar-heading" }, "LECTURA TÁCTICA COLECTIVA"));
    var tacMsg = chivasDup.club
      ? "Con " + (chivasDup.dupla_corta || "Oso + Govea") + " (#" + chivasDup.ranking_pases + " en pases/90 LMX), Chivas sube a " + fmt(extra.pases_cmp_pct_equipo, 1) + "% de precisión colectiva y reduce " + fmt(Math.abs(z14.reduccion_pct || 0), 1) + "% los tiros en Zona 14."
      : "Resumen colectivo en " + slice.label + ".";
    tacSec.appendChild(el("p", { class: "tactical-read" }, tacMsg));
    sidebarEl.appendChild(tacSec);

    var zSec = el("section", { class: "sidebar-section" });
    zSec.appendChild(el("h3", { class: "sidebar-heading" }, "BLINDAJE EN ZONA 14 (ON VS OFF)"));
    var box = el("div", { class: "ancla-box" });
    box.appendChild(el("img", { class: "ancla-watermark", src: "assets/clubs/chivas_crest_hd.png", alt: "", "aria-hidden": "true" }));
    var redStr = z14.reduccion_pct !== null && z14.reduccion_pct !== undefined
      ? (z14.reduccion_pct > 0 ? "+" : "") + fmt(z14.reduccion_pct, 1) + "%"
      : "N/D";
    box.appendChild(el("div", { class: "ancla-score tabular" }, redStr + " tiros Z14"));
    box.appendChild(el("div", { class: "ancla-rank tabular" },
      "ON: " + fmt(z14.tiros_z14_p90_on, 2) + "/90  vs  OFF: " + fmt(z14.tiros_z14_p90_off, 2) + "/90"
    ));

    var meterTrack = el("div", { class: "ancla-meter-track" });
    var onRatio = z14.tiros_z14_p90_on && z14.tiros_z14_p90_off
      ? Math.min(100, (z14.tiros_z14_p90_on / Math.max(z14.tiros_z14_p90_on, z14.tiros_z14_p90_off)) * 100)
      : 50;
    meterTrack.appendChild(el("div", { class: "ancla-meter-fill", style: "width:" + onRatio.toFixed(1) + "%" }));
    box.appendChild(meterTrack);

    var duoComp = el("div", { class: "ancla-duo-compare" });
    var onChip = el("div", { class: "ancla-duo-chip" });
    onChip.appendChild(el("span", null, "xGA/90 CON OSO"));
    onChip.appendChild(el("strong", { class: "tabular" }, z14.on ? fmt(z14.on.xga_p90, 2) : "N/D"));
    var offChip = el("div", { class: "ancla-duo-chip" });
    offChip.appendChild(el("span", null, "xGA/90 SIN OSO"));
    offChip.appendChild(el("strong", { class: "tabular" }, z14.off ? fmt(z14.off.xga_p90, 2) : "N/D"));
    duoComp.appendChild(onChip);
    duoComp.appendChild(offChip);
    box.appendChild(duoComp);

    zSec.appendChild(box);
    sidebarEl.appendChild(zSec);
  }

  /* ==================== KPIS COLECTIVOS 1x4 ==================== */
  function renderCollectiveKpis(slice) {
    var k = slice.kpis;
    var deltas = slice.deltas_vs || null;
    var sr = slice.sidebar_resumen || {};
    var z14 = slice.zona14_resumen || {};
    var grid = el("section", { class: "kpi-grid-4", "aria-label": "Indicadores colectivos de Chivas" });

    var specs = [
      {
        label: "Puntos por Partido (PPP)",
        val: fmt(k.ppp, 2),
        sub: sr.record_ved || "",
        deltaKey: "ppp",
        digits: 2,
        unit: "",
        invert: false,
        pillText: "Oso+Govea " + fmt(k.ppp_oso_govea, 2),
        pillClass: (k.ppp_oso_govea || 0) >= 1.8 ? "fotmob-pill fotmob-pill--elite" : "fotmob-pill",
      },
      {
        label: "xG / Partido (Liga MX)",
        val: fmt(k.xg_partido, 2),
        sub: "Producción ofensiva",
        deltaKey: "xg_partido",
        digits: 2,
        unit: "",
        invert: false,
        chipText: "Diff " + (k.xg_diff_partido >= 0 ? "+" : "") + fmt(k.xg_diff_partido, 2) + "/PJ",
        chipPos: (k.xg_diff_partido || 0) >= 0,
      },
      {
        label: "xGA / Partido (Liga MX)",
        val: fmt(k.xga_partido, 2),
        sub: "ON " + fmt(z14.on ? z14.on.xga_p90 : null, 2) + " · OFF " + fmt(z14.off ? z14.off.xga_p90 : null, 2),
        deltaKey: "xga_partido",
        digits: 2,
        unit: "",
        invert: true,
        chipText: z14.delta_xga_p90_pct !== null && z14.delta_xga_p90_pct !== undefined
          ? (z14.delta_xga_p90_pct > 0 ? "+" : "") + fmt(z14.delta_xga_p90_pct, 1) + "% xGA ON"
          : null,
        chipPos: (z14.delta_xga_p90_pct || 0) < 0,
      },
      {
        label: "% Porterías a Cero",
        val: fmt(k.pct_porterias_cero, 1) + "%",
        sub: (k.pj_porteria_cero || 0) + " de " + (k.pj || 0) + " partidos",
        deltaKey: "pct_porterias_cero",
        digits: 1,
        unit: "pp",
        invert: false,
        chipText: "Pos. " + fmt(k.posesion_pct, 1) + "%",
        chipPos: true,
      },
    ];

    specs.forEach(function (sp) {
      var card = el("article", { class: "kpi-card" });
      card.appendChild(el("div", { class: "kpi-label" }, sp.label));
      var main = el("div", { class: "kpi-main" });
      main.appendChild(el("div", { class: "kpi-value tabular" }, sp.val));
      if (sp.pillText) main.appendChild(el("span", { class: sp.pillClass + " tabular" }, sp.pillText));
      card.appendChild(main);

      var meta = el("div", { class: "kpi-meta" });
      meta.appendChild(el("span", { class: "tabular" }, sp.sub));
      var badges = el("div", { class: "kpi-badges" });
      if (deltas && sp.deltaKey && deltas[sp.deltaKey] !== undefined) {
        addDeltaChip(badges, deltas[sp.deltaKey], deltas.suffix, sp.digits, sp.invert, sp.unit);
      }
      if (sp.chipText) {
        badges.appendChild(el("span", { class: "kpi-chip" + (sp.chipPos ? " kpi-chip--positive" : "") + " tabular" }, sp.chipText));
      }
      meta.appendChild(badges);
      card.appendChild(meta);
      grid.appendChild(card);
    });

    return grid;
  }

  /* ==================== FRANJA WEB: BALANCE xG vs xGA + CLICK HIGHLIGHT ==================== */
  function renderXgTimeline(slice, state, actions, tooltipCtrl) {
    var allMatches = slice.partidos_colectivos || [];
    var card = el("section", { class: "form-strip-card" });

    var head = el("div", { class: "form-strip-head" });
    var titleWrap = el("div");
    titleWrap.appendChild(el("h3", { class: "viz-title" }, "Evolución Colectiva · Balance xG vs xGA Partido a Partido (" + allMatches.length + " PJ)"));
    titleWrap.appendChild(el("p", { class: "viz-sub" }, "Media móvil 5 PJ en dorado · Haz clic en cualquier barra para destacar y fijar la ficha del partido"));
    head.appendChild(titleWrap);

    var legend = el("div", { class: "legend-row" });
    [
      ["#00205B", "xG ≥ xGA (Oso+Govea)"],
      ["#3B82F6", "xG ≥ xGA (Otros)"],
      ["#C8102E", "xG < xGA"],
      ["#D97706", "Tendencia 5 PJ"],
    ].forEach(function (it) {
      var li = el("span", { class: "legend-item" });
      li.appendChild(el("span", { class: "legend-dot", style: "background:" + it[0] }));
      li.appendChild(document.createTextNode(it[1]));
      legend.appendChild(li);
    });
    head.appendChild(legend);
    card.appendChild(head);

    var tCounts = {};
    var tOrder = [];
    allMatches.forEach(function (m) {
      if (!tCounts[m.torneo_id]) {
        tCounts[m.torneo_id] = 0;
        tOrder.push(m.torneo_id);
      }
      tCounts[m.torneo_id] += 1;
    });

    var toolbar = el("div", { class: "p2-toolbar" });
    if (tOrder.length > 1) {
      var activeT = tOrder.indexOf(state.p2FormFilter) >= 0 ? state.p2FormFilter : "ALL";
      var tOpts = [["ALL", "Todos (" + allMatches.length + ")"]];
      tOrder.forEach(function (tid) { tOpts.push([tid, shortTorneoLabel(tid) + " (" + tCounts[tid] + ")"]); });
      toolbar.appendChild(makeFilterGroup("Torneo:", tOpts, activeT, actions.setP2FormFilter));
    }

    toolbar.appendChild(makeFilterGroup("Pareja:", [
      ["ALL", "Todos"],
      ["GOVEA", "Oso + Govea"],
      ["OTROS", "Otros / Sin Oso"],
    ], state.p2PartnerFilter, actions.setP2PartnerFilter));

    var filtered = allMatches.filter(function (m) {
      var passT = state.p2FormFilter === "ALL" || tOrder.indexOf(state.p2FormFilter) < 0 || m.torneo_id === state.p2FormFilter;
      var isGov = m.pareja_mediocampo === "Oso + Omar Govea";
      var passP = state.p2PartnerFilter === "ALL" || (state.p2PartnerFilter === "GOVEA" ? isGov : !isGov);
      return passT && passP;
    });

    var avgDiff = filtered.length
      ? filtered.reduce(function (acc, m) { return acc + (m.xg_diff || 0); }, 0) / filtered.length
      : 0;
    var domPct = filtered.length
      ? (filtered.filter(function (m) { return (m.xg_diff || 0) >= 0; }).length * 100) / filtered.length
      : 0;
    toolbar.appendChild(el("span", { class: "slider-range-label tabular" },
      filtered.length + " PJ · Balance " + (avgDiff >= 0 ? "+" : "") + fmt(avgDiff, 2) + "/PJ · Dominio xG " + fmt(domPct, 0) + "%"
    ));
    card.appendChild(toolbar);

    // SVG Barras Divergentes con escala recortada [-2.2, +2.2] para legibilidad + línea móvil 5 PJ
    var W = 940;
    var H = 138;
    var padL = 34;
    var padR = 12;
    var baseLineY = 70;
    var halfH = 48;
    var scaleMax = 2.2;
    var selectedMatch = filtered.find(function (m) { return m.match_id === state.p2SelectedMatchId; }) || null;

    var svgWrap = el("div", { class: "xg-timeline-wrap" });
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, class: "xg-timeline-svg", role: "img", "aria-label": "Balance xG menos xGA por partido" });

    [1.5, 0, -1.5].forEach(function (val) {
      var yy = baseLineY - (val / scaleMax) * halfH;
      svg.appendChild(svgEl("line", {
        x1: padL, y1: yy, x2: W - padR, y2: yy,
        stroke: val === 0 ? "#64748B" : "#E5E9F0",
        "stroke-width": val === 0 ? "1.3" : "1",
        "stroke-dasharray": val === 0 ? null : "3 3",
      }));
      svg.appendChild(svgEl("text", {
        x: padL - 5, y: yy + 3.5, "text-anchor": "end",
        fill: "#64748B", "font-size": "9.5", "font-weight": "700",
      }, (val > 0 ? "+" : "") + val.toFixed(1)));
    });

    var plotW = W - padL - padR;
    var step = filtered.length ? plotW / filtered.length : plotW;
    var barW = Math.max(5, Math.min(20, step * 0.72));
    var rollingPts = [];

    filtered.forEach(function (m, idx) {
      var cx = padL + step * (idx + 0.5);
      var diff = m.xg_diff || 0;
      var clamped = Math.max(-scaleMax, Math.min(scaleMax, diff));
      var barH = Math.max(3, (Math.abs(clamped) / scaleMax) * halfH);
      var barY = diff >= 0 ? baseLineY - barH : baseLineY;
      var isGov = m.pareja_mediocampo === "Oso + Omar Govea";
      var fill = diff >= 0 ? (isGov ? "#00205B" : "#3B82F6") : "#C8102E";
      var resColor = m.resultado === "V" ? "#1E7E45" : (m.resultado === "E" ? "#B8860B" : "#C8102E");
      var isSel = selectedMatch && selectedMatch.match_id === m.match_id;
      var op = selectedMatch ? (isSel ? "1" : "0.34") : "0.92";

      // Media móvil 5 PJ
      var wStart = Math.max(0, idx - 4);
      var wSub = filtered.slice(wStart, idx + 1);
      var rollAvg = wSub.reduce(function (a, x) { return a + (x.xg_diff || 0); }, 0) / wSub.length;
      var ry = baseLineY - (Math.max(-scaleMax, Math.min(scaleMax, rollAvg)) / scaleMax) * halfH;
      rollingPts.push(cx.toFixed(1) + "," + ry.toFixed(1));

      var g = svgEl("g", { class: "xg-bar-col", tabindex: "0" });
      g.appendChild(svgEl("rect", { class: "xg-col-bg", x: padL + step * idx, y: 8, width: step, height: H - 22, fill: isSel ? "rgba(229,184,66,0.14)" : "transparent" }));
      g.appendChild(svgEl("rect", {
        x: cx - barW / 2, y: barY, width: barW, height: barH,
        rx: 2, fill: fill, opacity: op,
        stroke: isSel ? "#FACC15" : null,
        "stroke-width": isSel ? "2" : null,
      }));
      if (Math.abs(diff) > scaleMax) {
        g.appendChild(svgEl("circle", { cx: cx, cy: diff >= 0 ? barY - 3 : barY + barH + 3, r: 2.2, fill: "#D97706" }));
      }
      g.appendChild(svgEl("circle", { cx: cx, cy: H - 10, r: Math.min(3.6, step * 0.26), fill: resColor, opacity: op }));

      g.addEventListener("click", function () { actions.toggleP2Match(m.match_id); });
      tooltipCtrl.bind(g, function () {
        return {
          title: shortTorneoLabel(m.torneo_id) + " " + m.jornada + " · vs " + m.rival + " (" + m.condicion_corta + ")",
          lines: [
            "Marcador: " + m.goles_favor + "-" + m.goles_contra + " (" + m.resultado + ") · " + m.fecha,
            "xG Favor: " + fmt(m.xg_favor, 2) + " vs xGA: " + fmt(m.xga_contra, 2) + " (Diff " + (diff >= 0 ? "+" : "") + fmt(diff, 2) + ")",
            "Pareja: " + m.pareja_mediocampo + " · " + (m.formacion_chivas || ""),
            "Posesión: " + fmt(m.posesion_pct, 1) + "% · Tiros " + m.tiros_favor + "-" + m.tiros_contra,
          ],
        };
      });
      svg.appendChild(g);
    });

    if (rollingPts.length > 1) {
      svg.appendChild(svgEl("polyline", {
        points: rollingPts.join(" "),
        fill: "none",
        stroke: "#D97706",
        "stroke-width": "1.8",
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
        opacity: selectedMatch ? "0.45" : "0.95",
        style: "pointer-events:none",
      }));
    }

    svgWrap.appendChild(svg);
    card.appendChild(svgWrap);

    if (selectedMatch) {
      card.appendChild(makeSpotlight(
        shortTorneoLabel(selectedMatch.torneo_id) + " " + selectedMatch.jornada + " · Chivas " + selectedMatch.goles_favor + "-" + selectedMatch.goles_contra + " " + selectedMatch.rival + " (" + selectedMatch.condicion_corta + ")",
        [
          ["Fecha", selectedMatch.fecha],
          ["xG / xGA", fmt(selectedMatch.xg_favor, 2) + " / " + fmt(selectedMatch.xga_contra, 2) + " (Diff " + (selectedMatch.xg_diff >= 0 ? "+" : "") + fmt(selectedMatch.xg_diff, 2) + ")"],
          ["Pareja MC", selectedMatch.pareja_mediocampo],
          ["Sistema", selectedMatch.formacion_chivas || "N/D"],
          ["Posesión", fmt(selectedMatch.posesion_pct, 1) + "% · Tiros " + selectedMatch.tiros_favor + "-" + selectedMatch.tiros_contra],
        ],
        function () { actions.toggleP2Match(null); }
      ));
    }

    return card;
  }

  /* ==================== FILA MEDIA IZQ: RENDIMIENTO POR PAREJA ==================== */
  function renderParejasCard(slice, state, actions, tooltipCtrl) {
    var card = el("article", { class: "viz-card" });
    var header = el("div", { class: "viz-header" });
    var titles = el("div");
    titles.appendChild(el("h3", { class: "viz-title" }, "Rendimiento por Pareja de Mediocampo"));
    titles.appendChild(el("p", { class: "viz-sub" }, "Puntos por partido (PPP), balance xG/xGA y detalle táctico en " + slice.label));
    header.appendChild(titles);
    header.appendChild(makeVizTabs([
      ["ppp", "Barras PPP"],
      ["xg", "xG vs xGA"],
      ["table", "Tabla"],
    ], state.p2ParejaMode, "Vista rendimiento por pareja", actions.setP2ParejaMode));
    card.appendChild(header);

    var toolbar = el("div", { class: "p2-toolbar" });
    var chkLbl = el("label", { class: "toggle-inline" });
    var chk = el("input", { type: "checkbox" });
    chk.checked = !!state.p2MinSamples;
    chk.addEventListener("change", function () { actions.setP2MinSamples(chk.checked); });
    chkLbl.appendChild(chk);
    chkLbl.appendChild(document.createTextNode("Solo ≥ 2 PJ"));
    toolbar.appendChild(chkLbl);
    toolbar.appendChild(el("span", { style: "font-size:10.8px;color:#5F6672;font-weight:600" }, "Clic en barra para fijar pareja"));
    card.appendChild(toolbar);

    var allDuos = slice.parejas || [];
    var filteredDuos = state.p2MinSamples ? allDuos.filter(function (d) { return d.pj >= 2; }) : allDuos;
    if (!filteredDuos.length) filteredDuos = allDuos;
    var selectedDuo = filteredDuos.find(function (d) { return d.pareja === state.p2SelectedPareja; }) || null;

    if (state.p2ParejaMode === "ppp") {
      var list = el("div", { class: "p2-bars-list" });
      var maxPpp = Math.max.apply(null, filteredDuos.map(function (d) { return d.ppp || 0; }));
      var axisMax = maxPpp > 2.05 ? 3.0 : 2.1;

      filteredDuos.forEach(function (d) {
        var isSel = selectedDuo && selectedDuo.pareja === d.pareja;
        var rowCls = "p2-bar-row" + (selectedDuo ? (isSel ? " is-selected" : " is-dimmed") : "");
        var row = el("div", { class: rowCls, tabindex: "0" });
        var lbl = el("div", { class: "p2-bar-label" });
        lbl.appendChild(el("span", { class: "p2-bar-name" }, d.pareja));
        var meta = el("span", { class: "p2-bar-meta tabular" });
        if (d.pareja === "Oso + Omar Govea") meta.appendChild(el("span", { class: "p2-duo-tag" }, "Base"));
        meta.appendChild(document.createTextNode(d.pj + " PJ · " + fmt(d.porteria_cero_pct, 0) + "% CS"));
        lbl.appendChild(meta);
        row.appendChild(lbl);

        var track = el("div", { class: "p2-bar-track" });
        var wPct = Math.max(12, Math.min(100, ((d.ppp || 0) / axisMax) * 100));
        track.appendChild(el("div", {
          class: "p2-bar-fill tabular",
          style: "width:" + wPct.toFixed(1) + "%;background:" + d.color,
        }, fmt(d.ppp, 2)));
        if (wPct < 74) {
          track.appendChild(el("span", { class: "p2-bar-right-note tabular" },
            "xG " + fmt(d.xg_favor, 2) + " · xGA " + fmt(d.xga_contra, 2)
          ));
        }
        row.appendChild(track);
        row.addEventListener("click", function () { actions.toggleP2Pareja(d.pareja); });

        tooltipCtrl.bind(row, function () {
          return {
            title: d.pareja + " (" + d.pj + " PJ)",
            lines: [
              "Balance: " + d.victorias + "V-" + d.empates + "E-" + d.derrotas + "D · PPP: " + fmt(d.ppp, 2),
              "xG Favor: " + fmt(d.xg_favor, 2) + " | xGA: " + fmt(d.xga_contra, 2) + " (Diff " + (d.xg_diff >= 0 ? "+" : "") + fmt(d.xg_diff, 2) + ")",
              "Posesión: " + fmt(d.posesion_pct, 1) + "% · Portería a cero: " + fmt(d.porteria_cero_pct, 1) + "%",
            ],
          };
        });
        list.appendChild(row);
      });

      var scale = el("div", { class: "p2-axis-scale" });
      scale.appendChild(el("span"));
      var ticks = el("div", { class: "p2-axis-ticks tabular" });
      (axisMax === 3.0 ? ["0.0", "0.75", "1.5", "2.25", "3.0"] : ["0.0", "0.5", "1.0", "1.5", "2.0"]).forEach(function (tv) {
        ticks.appendChild(el("span", null, tv));
      });
      scale.appendChild(ticks);
      list.appendChild(scale);
      card.appendChild(list);

      // Franja resumen inferior para balancear altura vertical con el Cuadrante 19 Clubes
      var focusDuo = selectedDuo || filteredDuos.find(function (d) { return d.pareja === "Oso + Omar Govea"; }) || filteredDuos[0];
      if (focusDuo) {
        var strip = el("div", { class: "p2-duo-compare-strip" });
        [
          ["Pareja en Foco", focusDuo.victorias + "V-" + focusDuo.empates + "E-" + focusDuo.derrotas + "D", focusDuo.pareja + " (" + focusDuo.pj + " PJ)"],
          ["Big Chances / PJ", fmt(focusDuo.big_chances_favor_p, 2) + " F · " + fmt(focusDuo.big_chances_contra_p, 2) + " C", "Balance neto " + (focusDuo.xg_diff >= 0 ? "+" : "") + fmt(focusDuo.xg_diff, 2) + " xG"],
          ["Control de Juego", fmt(focusDuo.posesion_pct, 1) + "% Pos.", "Recibe " + fmt(focusDuo.tiros_contra_p, 1) + " tiros/PJ"],
        ].forEach(function (st) {
          var box = el("div", { class: "p2-mini-stat" });
          box.appendChild(el("span", null, st[0]));
          box.appendChild(el("strong", { class: "tabular" }, st[1]));
          box.appendChild(el("small", null, st[2]));
          strip.appendChild(box);
        });
        card.appendChild(strip);
      }
    } else if (state.p2ParejaMode === "xg") {
      var xgList = el("div", { class: "p2-bars-list" });
      var maxXg = Math.max(2.2, Math.max.apply(null, filteredDuos.map(function (d) { return Math.max(d.xg_favor || 0, d.xga_contra || 0); })));

      filteredDuos.forEach(function (d) {
        var box = el("div", { class: "p2-xg-row" + (d.pareja === "Oso + Omar Govea" ? " is-base" : ""), tabindex: "0" });
        var rh = el("div", { class: "p2-xg-row-head" });
        rh.appendChild(el("span", null, d.pareja + " (" + d.pj + " PJ · " + fmt(d.ppp, 2) + " PPP)"));
        var diffCls = (d.xg_diff || 0) >= 0 ? "kpi-chip kpi-chip--delta-up" : "kpi-chip kpi-chip--delta-down";
        rh.appendChild(el("span", { class: diffCls + " tabular" }, (d.xg_diff >= 0 ? "+" : "") + fmt(d.xg_diff, 2) + " xG Diff"));
        box.appendChild(rh);

        var bars = el("div", { class: "p2-xg-bars" });
        [
          ["xG", d.xg_favor, "p2-xg-fill p2-xg-fill--favor"],
          ["xGA", d.xga_contra, "p2-xg-fill p2-xg-fill--contra"],
        ].forEach(function (pair) {
          var line = el("div", { class: "p2-xg-line" });
          line.appendChild(el("span", null, pair[0]));
          var tr = el("div", { class: "p2-xg-track" });
          tr.appendChild(el("div", { class: pair[2], style: "width:" + Math.min(100, ((pair[1] || 0) / maxXg) * 100).toFixed(1) + "%" }));
          line.appendChild(tr);
          line.appendChild(el("span", { class: "tabular", style: "text-align:right" }, fmt(pair[1], 2)));
          bars.appendChild(line);
        });
        box.appendChild(bars);
        tooltipCtrl.bind(box, function () {
          return {
            title: d.pareja,
            lines: [
              "Goles favor/PJ: " + fmt(d.goles_favor_p, 2) + " vs xG " + fmt(d.xg_favor, 2),
              "Goles contra/PJ: " + fmt(d.goles_contra_p, 2) + " vs xGA " + fmt(d.xga_contra, 2),
            ],
          };
        });
        xgList.appendChild(box);
      });
      card.appendChild(xgList);
    } else {
      var wrap = el("div", { class: "p2-table-wrap" });
      var tbl = el("table", { class: "p2-table" });
      var thead = el("thead");
      var thr = el("tr");
      [["Pareja", false], ["PJ", true], ["V-E-D", true], ["PPP", true], ["xG", true], ["xGA", true], ["Diff", true], ["% CS", true]].forEach(function (h) {
        thr.appendChild(el("th", { class: h[1] ? "is-num" : null }, h[0]));
      });
      thead.appendChild(thr);
      tbl.appendChild(thead);

      var tbody = el("tbody");
      filteredDuos.forEach(function (d) {
        var tr = el("tr", { class: d.pareja === "Oso + Omar Govea" ? "is-chivas" : null });
        tr.appendChild(el("td", null, d.pareja));
        tr.appendChild(el("td", { class: "is-num tabular" }, String(d.pj)));
        tr.appendChild(el("td", { class: "is-num tabular" }, d.victorias + "-" + d.empates + "-" + d.derrotas));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.ppp, 2)));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.xg_favor, 2)));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.xga_contra, 2)));
        tr.appendChild(el("td", { class: "is-num tabular" }, (d.xg_diff >= 0 ? "+" : "") + fmt(d.xg_diff, 2)));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.porteria_cero_pct, 1) + "%"));
        tbody.appendChild(tr);
      });
      tbl.appendChild(tbody);
      wrap.appendChild(tbl);
      card.appendChild(wrap);
    }

    var footer = el("div", { class: "viz-footer" });
    var hiddenCount = allDuos.length - filteredDuos.length;
    footer.appendChild(el("span", null, "Muestra: " + filteredDuos.length + " configuraciones" + (hiddenCount > 0 ? " (" + hiddenCount + " con 1 PJ oculta)" : "")));
    footer.appendChild(el("span", { class: "tabular" }, "Puntos por Partido (PPP) · Liga MX"));
    card.appendChild(footer);
    return card;
  }

  /* ==================== FILA MEDIA DER: DUPLAS LIGA MX + CLICK HIGHLIGHT ==================== */
  function medianOf(arr) {
    if (!arr.length) return 0;
    var s = arr.slice().sort(function (a, b) { return a - b; });
    var mid = Math.floor(s.length / 2);
    return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
  }

  function renderDuplasCard(slice, state, actions, tooltipCtrl) {
    var duplas = slice.duplas_lmx || [];
    var chivasDup = duplas.find(function (d) { return d.es_chivas; }) || null;
    var selectedClub = duplas.find(function (d) { return d.club === state.p2SelectedClub; }) || null;
    var card = el("article", { class: "viz-card" });

    var header = el("div", { class: "viz-header" });
    var titles = el("div");
    titles.appendChild(el("h3", { class: "viz-title" }, "Duplas Liga MX (" + duplas.length + " Clubes)"));
    titles.appendChild(el("p", { class: "viz-sub" }, "Haz clic en un escudo para comparar H2H vs Chivas · " + slice.alcance_duplas));
    header.appendChild(titles);
    header.appendChild(makeVizTabs([
      ["scatter", "Cuadrante Escudos"],
      ["ranking", "Ranking " + duplas.length + " Clubes"],
    ], state.p2DuplasMode, "Vista benchmarking duplas Liga MX", actions.setP2DuplasMode));
    card.appendChild(header);

    if (state.p2DuplasMode === "scatter") {
      var W = 540;
      var H = 334;
      var ml = 50;
      var mr = 22;
      var mt = 20;
      var mb = 40;
      var pw = W - ml - mr;
      var ph = H - mt - mb;

      var xs = duplas.map(function (d) { return d.pases_precisos_90 || 0; });
      var ys = duplas.map(function (d) { return d.tkl_plus_int_90 || 0; });
      var xMin = Math.floor((Math.min.apply(null, xs) - 6) / 5) * 5;
      var xMax = Math.ceil((Math.max.apply(null, xs) + 7) / 5) * 5;
      var yMin = Math.floor((Math.min.apply(null, ys) - 0.5) * 2) / 2;
      var yMax = Math.ceil((Math.max.apply(null, ys) + 0.6) * 2) / 2;
      var medX = medianOf(xs);
      var medY = medianOf(ys);

      var mapX = function (v) { return ml + ((v - xMin) / Math.max(1, xMax - xMin)) * pw; };
      var mapY = function (v) { return mt + ph - ((v - yMin) / Math.max(0.5, yMax - yMin)) * ph; };

      var nodes = duplas.map(function (d) {
        var tx = mapX(d.pases_precisos_90 || 0);
        var ty = mapY(d.tkl_plus_int_90 || 0);
        return { d: d, ox: tx, oy: ty, px: tx, py: ty };
      });
      for (var iter = 0; iter < 10; iter++) {
        for (var i = 0; i < nodes.length; i++) {
          for (var j = i + 1; j < nodes.length; j++) {
            var a = nodes[i];
            var b = nodes[j];
            var minDist = (a.d.es_chivas || b.d.es_chivas) ? 34 : 26;
            var dx = b.px - a.px;
            var dy = b.py - a.py;
            var dist = Math.hypot(dx, dy) || 0.1;
            if (dist < minDist) {
              var push = (minDist - dist) * 0.45;
              var ux = dx / dist;
              var uy = dy / dist;
              if (!a.d.es_chivas) { a.px -= ux * push; a.py -= uy * push; }
              if (!b.d.es_chivas) { b.px += ux * push; b.py += uy * push; }
            }
          }
        }
        nodes.forEach(function (n) {
          var disp = Math.hypot(n.px - n.ox, n.py - n.oy);
          if (disp > 13) {
            n.px = n.ox + ((n.px - n.ox) / disp) * 13;
            n.py = n.oy + ((n.py - n.oy) / disp) * 13;
          }
          n.px = Math.max(ml + 14, Math.min(ml + pw - 14, n.px));
          n.py = Math.max(mt + 14, Math.min(mt + ph - 14, n.py));
        });
      }

      var box = el("div", { class: "p2-svg-box" });
      var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, class: "p2-svg-full", role: "img", "aria-label": "Cuadrante de duplas Liga MX con escudos" });

      var mxPx = mapX(medX);
      var myPx = mapY(medY);
      svg.appendChild(svgEl("rect", { x: mxPx, y: mt, width: (ml + pw) - mxPx, height: myPx - mt, fill: "#ECFDF5", opacity: "0.75" }));
      svg.appendChild(svgEl("text", { x: ml + pw - 6, y: mt + 13, "text-anchor": "end", fill: "#1E7E45", "font-size": "9.5", "font-weight": "800" }, "ÉLITE CONTROL + RECUPERACIÓN"));

      for (var xv = Math.ceil(xMin / 10) * 10; xv <= xMax; xv += 20) {
        var gx = mapX(xv);
        svg.appendChild(svgEl("line", { x1: gx, y1: mt, x2: gx, y2: mt + ph, stroke: "#EEF2F6", "stroke-width": "1" }));
        svg.appendChild(svgEl("text", { x: gx, y: mt + ph + 15, "text-anchor": "middle", fill: "#5F6672", "font-size": "10.5", "font-weight": "600" }, String(xv)));
      }
      for (var yv = Math.ceil(yMin); yv <= yMax; yv += 2) {
        var gy = mapY(yv);
        svg.appendChild(svgEl("line", { x1: ml, y1: gy, x2: ml + pw, y2: gy, stroke: "#EEF2F6", "stroke-width": "1" }));
        svg.appendChild(svgEl("text", { x: ml - 7, y: gy + 3.5, "text-anchor": "end", fill: "#5F6672", "font-size": "10.5", "font-weight": "600" }, String(yv)));
      }

      svg.appendChild(svgEl("line", { x1: mxPx, y1: mt, x2: mxPx, y2: mt + ph, stroke: "#C8102E", "stroke-width": "1.3", "stroke-dasharray": "4 4", opacity: "0.7" }));
      svg.appendChild(svgEl("line", { x1: ml, y1: myPx, x2: ml + pw, y2: myPx, stroke: "#00205B", "stroke-width": "1.3", "stroke-dasharray": "4 4", opacity: "0.7" }));
      svg.appendChild(svgEl("text", { x: mxPx + 4, y: mt + ph - 5, fill: "#C8102E", "font-size": "9", "font-weight": "700" }, "Mediana " + fmt(medX, 1)));
      svg.appendChild(svgEl("text", { x: ml + 5, y: myPx - 4, fill: "#00205B", "font-size": "9", "font-weight": "700" }, "Mediana " + fmt(medY, 2)));
      svg.appendChild(svgEl("text", { x: ml + pw / 2, y: H - 6, "text-anchor": "middle", fill: "#1A1D24", "font-size": "11", "font-weight": "700" }, "Dupla LMX · Pases Precisos / 90"));
      svg.appendChild(svgEl("text", { x: 14, y: mt + ph / 2, "text-anchor": "middle", fill: "#1A1D24", "font-size": "11", "font-weight": "700", transform: "rotate(-90 14 " + (mt + ph / 2) + ")" }, "Dupla LMX · Tkl + Int / 90"));

      // Pintar seleccionados + Chivas encima al final
      nodes.sort(function (a, b) {
        var pa = (selectedClub && a.d.club === selectedClub.club) ? 3 : (a.d.es_chivas ? 2 : 0);
        var pb = (selectedClub && b.d.club === selectedClub.club) ? 3 : (b.d.es_chivas ? 2 : 0);
        return pa - pb;
      });

      nodes.forEach(function (n) {
        var d = n.d;
        var isSel = selectedClub && selectedClub.club === d.club;
        var op = selectedClub ? (isSel || d.es_chivas ? "1" : "0.28") : "1";
        var g = svgEl("g", { class: "quad-node", tabindex: "0", opacity: op });

        if (isSel) {
          g.appendChild(svgEl("line", { x1: n.px, y1: n.py, x2: n.px, y2: mt + ph, stroke: "#B8860B", "stroke-width": "1.2", "stroke-dasharray": "3 3" }));
          g.appendChild(svgEl("line", { x1: ml, y1: n.py, x2: n.px, y2: n.py, stroke: "#B8860B", "stroke-width": "1.2", "stroke-dasharray": "3 3" }));
          g.appendChild(svgEl("circle", { cx: n.px, cy: n.py, r: 22, fill: "rgba(229,184,66,0.22)", stroke: "#B8860B", "stroke-width": "2.4" }));
        } else if (d.es_chivas) {
          g.appendChild(svgEl("circle", { cx: n.px, cy: n.py, r: 20, fill: "rgba(200,16,46,0.12)", stroke: "#C8102E", "stroke-width": "2" }));
        } else {
          g.appendChild(svgEl("circle", { cx: n.px, cy: n.py, r: 13, fill: "#FFFFFF", opacity: "0.86" }));
        }

        if (Math.hypot(n.px - n.ox, n.py - n.oy) > 4.5) {
          g.appendChild(svgEl("line", { x1: n.ox, y1: n.oy, x2: n.px, y2: n.py, stroke: "#94A3B8", "stroke-width": "1", "stroke-dasharray": "2 2" }));
        }

        var size = (d.es_chivas || isSel) ? 32 : 23;
        if (d.team_id) {
          g.appendChild(svgEl("image", {
            href: "assets/clubs/" + d.team_id + ".png",
            x: n.px - size / 2,
            y: n.py - size / 2,
            width: size,
            height: size,
          }));
        }
        if (d.es_chivas) {
          var badgeX = Math.min(ml + pw - 42, n.px);
          g.appendChild(svgEl("rect", { x: badgeX - 42, y: n.py + 22, width: 84, height: 15, rx: 7, fill: "#C8102E" }));
          g.appendChild(svgEl("text", { x: badgeX, y: n.py + 32.5, "text-anchor": "middle", fill: "#FFFFFF", "font-size": "9", "font-weight": "800" }, "Chivas · #" + d.ranking_ancla + " Ancla"));
        }

        g.addEventListener("click", function () { actions.toggleP2Club(d.club); });
        tooltipCtrl.bind(g, function () {
          return {
            title: d.club + " · #" + d.ranking_ancla + " Índice Ancla (" + fmt(d.indice_ancla, 1) + ")",
            lines: [
              "Dupla: " + d.dupla_nombre,
              "Pases Prec./90: " + fmt(d.pases_precisos_90, 1) + " (#" + d.ranking_pases + ") · Prec. " + fmt(d.pases_cmp_pct, 1) + "%",
              "Tkl + Int/90: " + fmt(d.tkl_plus_int_90, 2) + " (#" + d.ranking_tkl + ") · Acc.Def " + fmt(d.acciones_defensivas_90, 2),
              "Ocasiones/90: " + fmt(d.ocasiones_creadas_90, 2) + " · Minutos: " + fmtInt(d.minutos_combinados) + "'",
            ],
          };
        });
        svg.appendChild(g);
      });

      box.appendChild(svg);
      card.appendChild(box);

      if (selectedClub) {
        var h2hStats = [
          ["Dupla", selectedClub.dupla_nombre],
          ["Ancla", fmt(selectedClub.indice_ancla, 1) + " (#" + selectedClub.ranking_ancla + ")" + (chivasDup ? " vs " + fmt(chivasDup.indice_ancla, 1) : "")],
          ["Pases/90", fmt(selectedClub.pases_precisos_90, 1) + " (" + fmt(selectedClub.pases_cmp_pct, 1) + "%)"],
          ["Tkl+Int/90", fmt(selectedClub.tkl_plus_int_90, 2) + " · Ocas. " + fmt(selectedClub.ocasiones_creadas_90, 2)],
        ];
        card.appendChild(makeSpotlight(selectedClub.club + " · H2H vs Chivas", h2hStats, function () { actions.toggleP2Club(null); }));
      }
    } else {
      var sortKey = state.p2DuplasSort || "indice_ancla";
      var sorted = duplas.slice().sort(function (a, b) { return (b[sortKey] || 0) - (a[sortKey] || 0); });
      var wrap = el("div", { class: "p2-table-wrap" });
      var tbl = el("table", { class: "p2-table" });
      var thead = el("thead");
      var thr = el("tr");
      thr.appendChild(el("th", null, "#"));
      thr.appendChild(el("th", null, "Club / Dupla"));
      [
        ["indice_ancla", "Ancla"],
        ["pases_precisos_90", "Pases/90"],
        ["pases_cmp_pct", "% Pase"],
        ["tkl_plus_int_90", "Tkl+Int"],
        ["acciones_defensivas_90", "Acc.Def"],
        ["ocasiones_creadas_90", "Ocas."],
      ].forEach(function (col) {
        var th = el("th", { class: "is-num" });
        var b = el("button", { type: "button", class: "sort-btn" + (sortKey === col[0] ? " is-active" : "") }, col[1] + (sortKey === col[0] ? " ▼" : ""));
        b.addEventListener("click", function () { actions.setP2DuplasSort(col[0]); });
        th.appendChild(b);
        thr.appendChild(th);
      });
      thead.appendChild(thr);
      tbl.appendChild(thead);

      var tbody = el("tbody");
      sorted.forEach(function (d, idx) {
        var tr = el("tr", { class: d.es_chivas ? "is-chivas" : null });
        tr.appendChild(el("td", { class: "tabular" }, String(idx + 1)));
        var clubTd = el("td");
        var cell = el("div", { class: "p2-club-cell" });
        if (d.team_id) cell.appendChild(el("img", { src: "assets/clubs/" + d.team_id + ".png", alt: d.club }));
        var txt = el("div");
        txt.appendChild(el("div", null, d.club));
        txt.appendChild(el("div", { style: "font-size:10px;color:#5F6672;font-weight:500" }, (d.jugador_1 || "").split(" ").slice(-1)[0] + " + " + (d.jugador_2 || "").split(" ").slice(-1)[0]));
        cell.appendChild(txt);
        clubTd.appendChild(cell);
        tr.appendChild(clubTd);
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.indice_ancla, 1)));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.pases_precisos_90, 1)));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.pases_cmp_pct, 1) + "%"));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.tkl_plus_int_90, 2)));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.acciones_defensivas_90, 2)));
        tr.appendChild(el("td", { class: "is-num tabular" }, fmt(d.ocasiones_creadas_90, 2)));
        tbody.appendChild(tr);
      });
      tbl.appendChild(tbody);
      wrap.appendChild(tbl);
      card.appendChild(wrap);
    }

    var footer = el("div", { class: "viz-footer" });
    footer.appendChild(el("span", null, chivasDup ? chivasDup.dupla_corta + " · " + fmt(chivasDup.pases_precisos_90, 1) + " pases/90 · " + fmt(chivasDup.tkl_plus_int_90, 2) + " Tkl+Int" : "Escudos oficiales Liga MX"));
    footer.appendChild(el("span", { class: "tabular" }, duplas.length + " clubes calificados"));
    card.appendChild(footer);
    return card;
  }

  /* ==================== FILA INFERIOR IZQ: MAPA POSICIONAL DESCONGESTIONADO + CLICK ==================== */
  function renderPositionalCard(slice, state, actions, tooltipCtrl) {
    var players = slice.mapa_posicional || [];
    var sr = slice.sidebar_resumen || {};
    var card = el("article", { class: "viz-card" });

    var header = el("div", { class: "viz-header" });
    var titles = el("div");
    titles.appendChild(el("h3", { class: "viz-title" }, "Mapa Posicional del Mediocampo de Chivas"));
    titles.appendChild(el("p", { class: "viz-sub" }, "Zoom carril medular (" + fmtInt(sr.total_toques_mc || 0) + " toques) · Clic en nodo o ficha para resaltar encima"));
    header.appendChild(titles);
    header.appendChild(makeVizTabs([
      ["pitch", "Cancha Posicional"],
      ["compare", "Comparativa Socios"],
    ], state.p2PosMode, "Vista posicional del mediocampo", actions.setP2PosMode));
    card.appendChild(header);

    if (state.p2PosMode === "pitch") {
      var corePlayers = players.filter(function (p) {
        return p.toques >= 200 || p.jugador.indexOf("Oso") >= 0 || p.jugador === "Omar Govea" || p.jugador === "Luis Romo";
      });
      if (!corePlayers.length) corePlayers = players;

      var posFilter = state.p2PosFilter || "CORE";
      var toolbar = el("div", { class: "p2-toolbar" });
      toolbar.appendChild(makeFilterGroup("Grupo:", [
        ["CORE", "Núcleo (" + corePlayers.length + ")"],
        ["PIVOT", "Doble Pivote"],
        ["ALL", "Todos (" + players.length + ")"],
      ], posFilter, actions.setP2PosFilter));

      if (sr.distancia_oso_govea_m !== null && sr.distancia_oso_govea_m !== undefined) {
        toolbar.appendChild(el("span", { class: "kpi-chip kpi-chip--positive tabular" },
          "Oso–Govea: " + fmt(sr.distancia_oso_govea_m, 1) + " m"
        ));
      }
      card.appendChild(toolbar);

      var visible = corePlayers;
      if (posFilter === "PIVOT") {
        visible = players.filter(function (p) { return p.jugador.indexOf("Oso") >= 0 || p.jugador === "Omar Govea" || p.jugador === "Luis Romo"; });
      } else if (posFilter === "ALL") {
        visible = players;
      }

      var selPlayer = visible.find(function (p) { return p.jugador === state.p2SelectedPlayer; }) || null;
      var osoNode = visible.find(function (p) { return p.jugador.indexOf("Oso") >= 0; }) || null;

      // Encuadre zoom dinámico seguro para no cortar jugadores en torneos individuales
      var xsV = visible.map(function (p) { return p.x; });
      var ysV = visible.map(function (p) { return p.y; });
      var domX0 = Math.max(0, Math.min(26, (Math.min.apply(null, xsV) || 35) - 8));
      var domX1 = Math.min(105, Math.max(76, (Math.max.apply(null, xsV) || 65) + 8));
      var domY0 = Math.max(0, Math.min(8, (Math.min.apply(null, ysV) || 20) - 7));
      var domY1 = Math.min(68, Math.max(60, (Math.max.apply(null, ysV) || 52) + 7));

      var W = 540;
      var H = 312;
      var px = 18;
      var py = 14;
      var pw = W - px * 2;
      var ph = H - py * 2;
      var sx = function (x) { return px + ((x - domX0) / Math.max(10, domX1 - domX0)) * pw; };
      var sy = function (y) { return py + ((y - domY0) / Math.max(10, domY1 - domY0)) * ph; };

      var frame = el("div", { class: "pitch-dark-frame" });
      var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, class: "p2-svg-full", role: "img", "aria-label": "Mapa posicional con zoom táctico del mediocampo" });

      svg.appendChild(svgEl("rect", { x: 0, y: 0, width: W, height: H, fill: "#0D1B2A" }));
      svg.appendChild(svgEl("rect", { x: px, y: py, width: pw, height: ph, fill: "#11253B", stroke: "rgba(255,255,255,0.28)", "stroke-width": "1.2", rx: 4 }));

      // Marcas reglamentarias visibles dentro del zoom
      if (domX0 <= 52.5 && domX1 >= 52.5) {
        svg.appendChild(svgEl("line", { x1: sx(52.5), y1: py, x2: sx(52.5), y2: py + ph, stroke: "rgba(255,255,255,0.34)", "stroke-width": "1.4" }));
        svg.appendChild(svgEl("ellipse", {
          cx: sx(52.5), cy: sy(34),
          rx: (9.15 / (domX1 - domX0)) * pw,
          ry: (9.15 / (domY1 - domY0)) * ph,
          fill: "none", stroke: "rgba(255,255,255,0.30)", "stroke-width": "1.3",
        }));
      }
      if (domX0 < 16.5) {
        svg.appendChild(svgEl("line", { x1: sx(16.5), y1: Math.max(py, sy(13.84)), x2: sx(16.5), y2: Math.min(py + ph, sy(54.16)), stroke: "rgba(255,255,255,0.26)", "stroke-width": "1.2" }));
      }
      if (domX1 > 88.5) {
        svg.appendChild(svgEl("line", { x1: sx(88.5), y1: Math.max(py, sy(13.84)), x2: sx(88.5), y2: Math.min(py + ph, sy(54.16)), stroke: "rgba(255,255,255,0.26)", "stroke-width": "1.2" }));
      }
      svg.appendChild(svgEl("text", { x: px + 8, y: py + 14, fill: "rgba(255,255,255,0.48)", "font-size": "9", "font-weight": "700" }, "SALIDA PROPIA"));
      svg.appendChild(svgEl("text", { x: px + pw - 8, y: py + ph - 7, "text-anchor": "end", fill: "rgba(229,184,66,0.92)", "font-size": "9.5", "font-weight": "800" }, "ATAQUE CHIVAS →"));

      // Línea táctica dorada: hacia jugador seleccionado (vs Oso) o Oso <-> Govea por defecto
      if (selPlayer && osoNode && selPlayer.jugador !== osoNode.jugador) {
        svg.appendChild(svgEl("line", {
          x1: sx(osoNode.x), y1: sy(osoNode.y), x2: sx(selPlayer.x), y2: sy(selPlayer.y),
          stroke: "#FACC15", "stroke-width": "2.2", "stroke-dasharray": "5 3",
        }));
      } else {
        var govN = visible.find(function (p) { return p.jugador === "Omar Govea"; });
        if (osoNode && govN) {
          svg.appendChild(svgEl("line", {
            x1: sx(osoNode.x), y1: sy(osoNode.y), x2: sx(govN.x), y2: sy(govN.y),
            stroke: "#E5B842", "stroke-width": "2", "stroke-dasharray": "4 3", opacity: "0.85",
          }));
        }
      }

      var maxToq = Math.max(1, Math.max.apply(null, visible.map(function (p) { return p.toques || 1; })));
      var ordered = visible.slice().sort(function (a, b) {
        var pa = (selPlayer && a.jugador === selPlayer.jugador) ? 10 : (a.jugador.indexOf("Oso") >= 0 ? 4 : a.jugador === "Omar Govea" ? 3 : 1);
        var pb = (selPlayer && b.jugador === selPlayer.jugador) ? 10 : (b.jugador.indexOf("Oso") >= 0 ? 4 : b.jugador === "Omar Govea" ? 3 : 1);
        return pa - pb;
      });

      ordered.forEach(function (p) {
        var cx = sx(p.x);
        var cy = sy(p.y);
        var isSel = selPlayer && selPlayer.jugador === p.jugador;
        var isOso = p.jugador.indexOf("Oso") >= 0;
        var isGov = p.jugador === "Omar Govea";
        var isRomo = p.jugador === "Luis Romo";
        var fill = isOso ? "#E11D48" : (isGov ? "#38BDF8" : (isRomo ? "#F59E0B" : "#94A3B8"));
        var r = 8.5 + (p.toques / maxToq) * 12;
        var nodeOp = selPlayer ? (isSel ? "1" : "0.24") : "0.94";

        var g = svgEl("g", { class: "pitch-mc-node", tabindex: "0", opacity: nodeOp });
        if (isSel) {
          g.appendChild(svgEl("circle", { cx: cx, cy: cy, r: r + 8, fill: "rgba(250,204,21,0.22)", stroke: "#FACC15", "stroke-width": "2.2" }));
        } else if (isOso || isGov) {
          g.appendChild(svgEl("circle", { cx: cx, cy: cy, r: r + 4.5, fill: fill, opacity: "0.20" }));
        }
        g.appendChild(svgEl("circle", {
          cx: cx, cy: cy, r: isSel ? r + 2 : r, fill: fill,
          stroke: isSel ? "#FACC15" : "#FFFFFF", "stroke-width": isSel ? "2.6" : ((isOso || isGov) ? "2" : "1.3"),
        }));

        g.addEventListener("click", function () { actions.toggleP2Player(p.jugador); });
        tooltipCtrl.bind(g, function () {
          return {
            title: p.jugador + " · " + p.rol,
            lines: [
              "Toques analizados: " + fmtInt(p.toques) + (p.toques_90 ? " (" + fmt(p.toques_90, 1) + "/90)" : ""),
              "Centroide cancha: (" + fmt(p.x, 1) + "m, " + fmt(p.y, 1) + "m)",
              "Muestra: " + (p.pj || 0) + " PJ (" + fmtInt(p.minutos || 0) + " min) · Rating " + fmt(p.rating_medio, 2),
              "Pases/90: " + fmt(p.pases_cmp_90, 1) + " (" + fmt(p.pases_cmp_pct, 1) + "%) · Tkl+Int/90: " + fmt(p.tkl_int_90, 2),
            ],
          };
        });
        svg.appendChild(g);
      });

      // Etiquetas sin colisión para jugadores núcleo (y siempre encima el seleccionado)
      var labelBoxes = [];
      var labelList = visible.filter(function (p) {
        return (selPlayer && p.jugador === selPlayer.jugador) || p.toques >= 200 || visible.length <= 6;
      });
      // Poner primero el seleccionado para darle su mejor posición libre
      labelList.sort(function (a, b) {
        var sa = (selPlayer && a.jugador === selPlayer.jugador) ? 1 : 0;
        var sb = (selPlayer && b.jugador === selPlayer.jugador) ? 1 : 0;
        if (sa !== sb) return sb - sa;
        return (b.toques || 0) - (a.toques || 0);
      });

      labelList.forEach(function (p) {
        var cx = sx(p.x);
        var cy = sy(p.y);
        var isSel = selPlayer && selPlayer.jugador === p.jugador;
        var isOso = p.jugador.indexOf("Oso") >= 0;
        var isGov = p.jugador === "Omar Govea";
        var isRomo = p.jugador === "Luis Romo";
        var fill = isOso ? "#E11D48" : (isGov ? "#38BDF8" : (isRomo ? "#F59E0B" : "#94A3B8"));
        var r = 8.5 + (p.toques / maxToq) * 12;
        var lblTxt = shortPlayerName(p.jugador);
        var pillW = Math.max(48, lblTxt.length * 6.4 + 12);
        var dimLbl = selPlayer && !isSel ? "0.28" : "1";

        var cands = [[0, -(r + 12)], [0, r + 15], [34, 0], [-34, 0], [28, -(r + 10)], [-28, r + 13], [0, -(r + 27)], [0, r + 29]];
        var chosen = cands[0];
        for (var ci = 0; ci < cands.length; ci++) {
          var cand = cands[ci];
          var bx = Math.max(px + pillW / 2 + 2, Math.min(px + pw - pillW / 2 - 2, cx + cand[0]));
          var by = Math.max(py + 12, Math.min(py + ph - 6, cy + cand[1]));
          var collides = labelBoxes.some(function (lb) {
            return Math.abs(bx - lb.x) < (pillW / 2 + lb.w / 2 + 5) && Math.abs(by - lb.y) < 17;
          });
          if (!collides) {
            chosen = [bx - cx, by - cy];
            break;
          }
        }
        var lx = Math.max(px + pillW / 2 + 2, Math.min(px + pw - pillW / 2 - 2, cx + chosen[0]));
        var ly = Math.max(py + 12, Math.min(py + ph - 6, cy + chosen[1]));
        labelBoxes.push({ x: lx, y: ly, w: pillW });

        var lg = svgEl("g", { opacity: dimLbl, style: "pointer-events:none" });
        lg.appendChild(svgEl("rect", {
          x: lx - pillW / 2, y: ly - 10, width: pillW, height: 15, rx: 4,
          fill: isSel ? "#00205B" : "rgba(10, 20, 36, 0.92)",
          stroke: isSel ? "#FACC15" : fill,
          "stroke-width": isSel ? "1.6" : "1",
        }));
        lg.appendChild(svgEl("text", {
          x: lx, y: ly + 1, "text-anchor": "middle",
          fill: "#FFFFFF", "font-size": "9.2", "font-weight": "700",
        }, lblTxt));
        svg.appendChild(lg);
      });

      frame.appendChild(svg);
      card.appendChild(frame);

      // Píldoras rápidas clicables para seleccionar sin adivinar puntos cercanos
      var pillsBar = el("div", { class: "p2-player-chips" });
      visible.slice(0, 8).forEach(function (p) {
        var isOso = p.jugador.indexOf("Oso") >= 0;
        var isGov = p.jugador === "Omar Govea";
        var isRomo = p.jugador === "Luis Romo";
        var dotCol = isOso ? "#E11D48" : (isGov ? "#38BDF8" : (isRomo ? "#F59E0B" : "#94A3B8"));
        var pb = el("button", {
          type: "button",
          class: "p2-player-pill" + (selPlayer && selPlayer.jugador === p.jugador ? " is-active" : ""),
        });
        pb.appendChild(el("span", { class: "p2-player-dot", style: "background:" + dotCol }));
        pb.appendChild(document.createTextNode(shortPlayerName(p.jugador)));
        pb.addEventListener("click", function () { actions.toggleP2Player(p.jugador); });
        pillsBar.appendChild(pb);
      });
      card.appendChild(pillsBar);

      if (selPlayer) {
        var distOso = osoNode && selPlayer.jugador !== osoNode.jugador
          ? fmt(Math.hypot(selPlayer.x - osoNode.x, selPlayer.y - osoNode.y), 1) + " m de Oso"
          : "Eje Ancla";
        card.appendChild(makeSpotlight(
          selPlayer.jugador + " · " + selPlayer.rol,
          [
            ["Muestra", (selPlayer.pj || 0) + " PJ (" + fmtInt(selPlayer.minutos || 0) + "')"],
            ["Toques", fmtInt(selPlayer.toques) + " (" + fmt(selPlayer.toques_90, 1) + "/90)"],
            ["Pases/90", fmt(selPlayer.pases_cmp_90, 1) + " (" + fmt(selPlayer.pases_cmp_pct, 1) + "%)"],
            ["Tkl+Int/90", fmt(selPlayer.tkl_int_90, 2) + " · Rating " + fmt(selPlayer.rating_medio, 2)],
            ["Posición", distOso],
          ],
          function () { actions.toggleP2Player(null); }
        ));
      }
    } else {
      var metricOpts = [
        ["pases_cmp_90", "Pases/90"],
        ["tkl_int_90", "Tkl+Int/90"],
        ["acc_def_90", "Acc.Def/90"],
        ["rating_medio", "Rating"],
        ["toques_90", "Toques/90"],
      ];
      var mKey = state.p2CompareMetric || "pases_cmp_90";
      var toolbarCmp = el("div", { class: "p2-toolbar" });
      toolbarCmp.appendChild(makeFilterGroup("Métrica:", metricOpts, mKey, actions.setP2CompareMetric));
      card.appendChild(toolbarCmp);

      var listMC = players.filter(function (p) { return (p[mKey] || 0) > 0 && (p.pj || 0) >= 3; });
      if (!listMC.length) listMC = players.filter(function (p) { return (p[mKey] || 0) > 0; });
      listMC.sort(function (a, b) { return (b[mKey] || 0) - (a[mKey] || 0); });
      var maxM = Math.max(1, Math.max.apply(null, listMC.map(function (p) { return p[mKey] || 0; })));

      var cmpWrap = el("div", { class: "p2-mc-compare-list" });
      listMC.slice(0, 8).forEach(function (p) {
        var row = el("div", { class: "p2-mc-row", tabindex: "0" });
        var nm = el("div", { class: "p2-mc-name" });
        nm.appendChild(document.createTextNode(p.jugador.replace('Fernando "Oso" González', 'Oso González')));
        nm.appendChild(el("small", null, p.pj + " PJ · " + fmtInt(p.minutos) + " min"));
        row.appendChild(nm);

        var tr = el("div", { class: "p2-mc-track" });
        var barColor = p.jugador.indexOf("Oso") >= 0 ? "#C8102E" : (p.jugador === "Omar Govea" ? "#00205B" : (p.jugador === "Luis Romo" ? "#B8860B" : "#64748B"));
        tr.appendChild(el("div", {
          class: "p2-mc-fill",
          style: "width:" + Math.min(100, ((p[mKey] || 0) / maxM) * 100).toFixed(1) + "%;background:" + barColor,
        }));
        row.appendChild(tr);

        var digits = (mKey === "pases_cmp_90" || mKey === "toques_90") ? 1 : 2;
        row.appendChild(el("div", { class: "p2-mc-val tabular" }, fmt(p[mKey], digits)));
        tooltipCtrl.bind(row, function () {
          return {
            title: p.jugador + " (" + p.rol + ")",
            lines: [
              "Pases/90: " + fmt(p.pases_cmp_90, 1) + " (" + fmt(p.pases_cmp_pct, 1) + "%)",
              "Tkl+Int/90: " + fmt(p.tkl_int_90, 2) + " · Acc.Def/90: " + fmt(p.acc_def_90, 2),
              "Recuperaciones/90: " + fmt(p.recuperaciones_90, 2) + " · Rating: " + fmt(p.rating_medio, 2),
            ],
          };
        });
        cmpWrap.appendChild(row);
      });
      card.appendChild(cmpWrap);
    }

    var footer = el("div", { class: "viz-footer" });
    var leg = el("div", { class: "legend-row" });
    [["#E11D48", "Oso #28"], ["#38BDF8", "Omar Govea"], ["#F59E0B", "Luis Romo"], ["#94A3B8", "Otros MC"]].forEach(function (it) {
      var li = el("span", { class: "legend-item" });
      li.appendChild(el("span", { class: "legend-dot", style: "background:" + it[0] }));
      li.appendChild(document.createTextNode(it[1]));
      leg.appendChild(li);
    });
    footer.appendChild(leg);
    footer.appendChild(el("span", { class: "tabular" }, "Tamaño = volumen toques"));
    card.appendChild(footer);
    return card;
  }

  /* ==================== FILA INFERIOR DER: SHOTMAP + ZONAS PELIGRO + ON/OFF ==================== */
  function renderShotmapCard(slice, state, actions, tooltipCtrl) {
    var allShots = slice.tiros_concedidos || [];
    var z14 = slice.zona14_resumen || {};
    var sits = slice.situaciones_on_off || [];
    var zonasRes = slice.zonas_tiro_resumen || [];
    var card = el("article", { class: "viz-card" });

    var header = el("div", { class: "viz-header" });
    var titles = el("div");
    titles.appendChild(el("h3", { class: "viz-title" }, "Mapa de Tiros Concedidos (Zona 14)"));
    titles.appendChild(el("p", { class: "viz-sub" }, "Blindaje central previo al área · Haz clic en cualquier disparo para trazar vector y ver ficha"));
    header.appendChild(titles);
    header.appendChild(makeVizTabs([
      ["map", "Shotmap"],
      ["zones", "Peligro Zonas"],
      ["onoff", "ON vs OFF"],
    ], state.p2ShotView, "Vista tiros concedidos Zona 14", actions.setP2ShotView));
    card.appendChild(header);

    if (state.p2ShotView === "map") {
      var sitState = state.p2ShotSituation || "ALL";
      var toolbar = el("div", { class: "p2-toolbar" });
      toolbar.appendChild(makeFilterGroup("Estado:", [
        ["ALL", "Todos (" + allShots.length + ")"],
        ["ON", "Con Oso ON"],
        ["OFF", "Sin Oso OFF"],
      ], state.p2ShotFilter, actions.setP2ShotFilter));

      toolbar.appendChild(makeFilterGroup("Origen:", [
        ["ALL", "Todos"],
        ["RegularPlay", "Juego Abierto"],
        ["FastBreak", "Contragolpe"],
        ["SetPiece", "B. Parado"],
      ], sitState, actions.setP2ShotSituation));

      var chks = el("div", { class: "p2-check-group" });
      var lblZ = el("label", { class: "toggle-inline" });
      var chkZ = el("input", { type: "checkbox" });
      chkZ.checked = !!state.p2OnlyZ14;
      chkZ.addEventListener("change", function () { actions.setP2OnlyZ14(chkZ.checked); });
      lblZ.appendChild(chkZ);
      lblZ.appendChild(document.createTextNode("Solo Zona 14"));

      var lblG = el("label", { class: "toggle-inline" });
      var chkG = el("input", { type: "checkbox" });
      chkG.checked = !!state.p2OnlyGoals;
      chkG.addEventListener("change", function () { actions.setP2OnlyGoals(chkG.checked); });
      lblG.appendChild(chkG);
      lblG.appendChild(document.createTextNode("Solo Goles"));
      chks.appendChild(lblZ);
      chks.appendChild(lblG);
      toolbar.appendChild(chks);
      card.appendChild(toolbar);

      var filteredShots = allShots.filter(function (s) {
        if (state.p2ShotFilter === "ON" && !s.oso_on) return false;
        if (state.p2ShotFilter === "OFF" && s.oso_on) return false;
        if (!sitGroupMatches(s.situacion, sitState)) return false;
        if (state.p2OnlyZ14 && !s.es_zona_14) return false;
        if (state.p2OnlyGoals && !s.es_gol) return false;
        return true;
      });
      var selShot = filteredShots.find(function (s) { return s.id === state.p2SelectedShotId; }) || null;

      var W = 540;
      var H = 310;
      var sx = function (y) { return 22 + (y / 68) * 496; };
      var sy = function (x) { return 22 + ((105 - Math.max(62, Math.min(105, x))) / 43) * 272; };

      var frame = el("div", { class: "pitch-dark-frame" });
      var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, class: "p2-svg-full", role: "img", "aria-label": "Mapa de disparos concedidos y Zona 14" });

      svg.appendChild(svgEl("rect", { x: 0, y: 0, width: W, height: H, fill: "#0D1B2A" }));
      svg.appendChild(svgEl("rect", { x: sx(0), y: sy(105), width: 496, height: 272, fill: "#11253B", stroke: "rgba(255,255,255,0.42)", "stroke-width": "1.4" }));
      svg.appendChild(svgEl("rect", { x: sx(30.34), y: sy(105) - 9, width: sx(37.66) - sx(30.34), height: 9, fill: "rgba(255,255,255,0.08)", stroke: "rgba(255,255,255,0.65)", "stroke-width": "1.3" }));
      svg.appendChild(svgEl("rect", { x: sx(24.84), y: sy(105), width: sx(43.16) - sx(24.84), height: sy(99.5) - sy(105), fill: "none", stroke: "rgba(255,255,255,0.34)", "stroke-width": "1.2" }));
      svg.appendChild(svgEl("rect", { x: sx(13.84), y: sy(105), width: sx(54.16) - sx(13.84), height: sy(88.5) - sy(105), fill: "none", stroke: "rgba(255,255,255,0.42)", "stroke-width": "1.4" }));
      svg.appendChild(svgEl("circle", { cx: sx(34), cy: sy(94), r: 2.3, fill: "rgba(255,255,255,0.72)" }));
      svg.appendChild(svgEl("path", { d: "M " + sx(26.6) + " " + sy(88.5) + " A 64 56 0 0 0 " + sx(41.4) + " " + sy(88.5), fill: "none", stroke: "rgba(255,255,255,0.34)", "stroke-width": "1.2" }));

      var z14X = sx(18);
      var z14Y = sy(88.5);
      var z14W = sx(50) - sx(18);
      var z14H = sy(72) - sy(88.5);
      svg.appendChild(svgEl("rect", {
        x: z14X, y: z14Y, width: z14W, height: z14H,
        fill: "rgba(229, 184, 66, 0.12)", stroke: "#E5B842", "stroke-width": "1.6", "stroke-dasharray": "5 4", rx: 4,
      }));

      // Pintar no-goles primero (desaturados y discretos para evitar mancha densa), luego goles, y AL FINAL el disparo seleccionado encima
      var orderedShots = filteredShots.slice().sort(function (a, b) {
        var sa = (selShot && a.id === selShot.id) ? 10 : (a.es_gol ? 2 : 0);
        var sb = (selShot && b.id === selShot.id) ? 10 : (b.es_gol ? 2 : 0);
        return sa - sb;
      });

      orderedShots.forEach(function (s) {
        if (s.x === null || s.y === null) return;
        var isSel = selShot && selShot.id === s.id;
        var cx = sx(s.y);
        var cy = sy(s.x);
        var baseRad = Math.max(2.1, Math.min(6.4, 1.9 + Math.sqrt(Math.max(0.01, s.xg)) * 5.8));
        var rad = isSel ? baseRad + 4.2 : baseRad;
        var fill = s.oso_on ? "#F43F5E" : "#38BDF8";

        if (isSel) {
          svg.appendChild(svgEl("line", {
            x1: cx, y1: cy, x2: sx(34), y2: sy(105),
            stroke: "#FACC15", "stroke-width": "2.2", "stroke-dasharray": "5 3",
          }));
          svg.appendChild(svgEl("circle", {
            cx: cx, cy: cy, r: rad + 5,
            fill: "rgba(250,204,21,0.22)", stroke: "#FACC15", "stroke-width": "2",
          }));
        }

        var fillOp = selShot ? (isSel ? "1" : "0.14") : (s.es_gol ? "0.95" : "0.48");
        var dot = svgEl("circle", {
          class: "shot-dot",
          cx: cx, cy: cy, r: rad,
          fill: fill,
          "fill-opacity": fillOp,
          stroke: isSel ? "#FFFFFF" : (s.es_gol ? "#FACC15" : "rgba(255,255,255,0.35)"),
          "stroke-width": isSel ? "2.4" : (s.es_gol ? "1.8" : "0.6"),
          "stroke-opacity": selShot && !isSel ? "0.2" : "1",
          tabindex: "0",
        });

        dot.addEventListener("click", function () { actions.toggleP2Shot(s.id); });
        tooltipCtrl.bind(dot, function () {
          return {
            title: (s.minuto || 0) + "' · " + (s.equipo || "Rival") + (s.jugador ? " (" + s.jugador + ")" : ""),
            lines: [
              "Resultado: " + s.resultado + " · " + sitSpanish(s.situacion),
              "xG: " + fmt(s.xg, 3) + (s.xgot ? " · xGOT: " + fmt(s.xgot, 3) : ""),
              (s.oso_on ? "Con Oso ON" : "Sin Oso OFF") + (s.es_zona_14 ? " · Zona 14" : " · Fuera Zona 14"),
              s.pareja ? "Mediocampo: " + s.pareja : "",
            ].filter(Boolean),
          };
        });
        svg.appendChild(dot);
      });

      svg.appendChild(svgEl("rect", {
        x: sx(34) - 82, y: z14Y + z14H - 10, width: 164, height: 15, rx: 7,
        fill: "rgba(13, 27, 42, 0.94)", stroke: "#E5B842", "stroke-width": "1",
        style: "pointer-events:none",
      }));
      svg.appendChild(svgEl("text", {
        x: sx(34), y: z14Y + z14H + 1, "text-anchor": "middle",
        fill: "#E5B842", "font-size": "9", "font-weight": "800", "letter-spacing": "0.06em",
        style: "pointer-events:none",
      }, "ZONA 14 · PASILLO CENTRAL"));

      frame.appendChild(svg);
      card.appendChild(frame);

      if (selShot) {
        card.appendChild(makeSpotlight(
          (selShot.minuto || 0) + "' · " + (selShot.equipo || "Rival") + (selShot.jugador ? " (" + selShot.jugador + ")" : ""),
          [
            ["Resultado", selShot.resultado + " · " + sitSpanish(selShot.situacion)],
            ["Peligro xG", fmt(selShot.xg, 3) + (selShot.xgot ? " (xGOT " + fmt(selShot.xgot, 3) + ")" : "")],
            ["Cancha", (selShot.oso_on ? "Con Oso ON" : "Sin Oso OFF") + (selShot.es_zona_14 ? " · Zona 14" : "")],
            ["Pareja", selShot.pareja || "N/D"],
          ],
          function () { actions.toggleP2Shot(null); }
        ));
      }

      var totXg = filteredShots.reduce(function (acc, s) { return acc + (s.xg || 0); }, 0);
      var totGoals = filteredShots.filter(function (s) { return s.es_gol; }).length;
      var totZ14 = filteredShots.filter(function (s) { return s.es_zona_14; }).length;
      var footer = el("div", { class: "viz-footer" });
      var leg = el("div", { class: "legend-row" });
      [["#F43F5E", "Con Oso ON"], ["#38BDF8", "Sin Oso OFF"], ["#FACC15", "Gol rival"]].forEach(function (it) {
        var li = el("span", { class: "legend-item" });
        li.appendChild(el("span", { class: "legend-dot", style: "background:" + it[0] }));
        li.appendChild(document.createTextNode(it[1]));
        leg.appendChild(li);
      });
      footer.appendChild(leg);
      footer.appendChild(el("span", { class: "tabular" },
        filteredShots.length + " tiros · xGA " + fmt(totXg, 2) + " · " + totGoals + " goles · " + totZ14 + " en Z14"
      ));
      card.appendChild(footer);
    } else if (state.p2ShotView === "zones") {
      // Mapa de Peligro por 6 Zonas Defensivas
      var Wz = 540;
      var Hz = 310;
      var sxz = function (y) { return 22 + (y / 68) * 496; };
      var syz = function (x) { return 22 + ((105 - x) / 43) * 272; };
      var maxZxg = Math.max(1, Math.max.apply(null, zonasRes.map(function (z) { return z.xg || 0; })));
      var zById = {};
      zonasRes.forEach(function (z) { zById[z.id] = z; });

      var rectSpecs = [
        { id: "media_dist", x: sxz(0), y: syz(88.5), w: sxz(68) - sxz(0), h: syz(62) - syz(88.5) },
        { id: "izq_area", x: sxz(0), y: syz(105), w: sxz(22) - sxz(0), h: syz(88.5) - syz(105) },
        { id: "der_area", x: sxz(46), y: syz(105), w: sxz(68) - sxz(46), h: syz(88.5) - syz(105) },
        { id: "centro_area", x: sxz(22), y: syz(105), w: sxz(46) - sxz(22), h: syz(88.5) - syz(105) },
        { id: "area_chica", x: sxz(24.84), y: syz(105), w: sxz(43.16) - sxz(24.84), h: syz(99.5) - syz(105) },
        { id: "zona_14", x: sxz(18), y: syz(88.5), w: sxz(50) - sxz(18), h: syz(72) - syz(88.5) },
      ];

      var zFrame = el("div", { class: "pitch-dark-frame" });
      var zSvg = svgEl("svg", { viewBox: "0 0 " + Wz + " " + Hz, class: "p2-svg-full", role: "img", "aria-label": "Mapa de zonas de peligro xGA concedido" });
      zSvg.appendChild(svgEl("rect", { x: 0, y: 0, width: Wz, height: Hz, fill: "#0D1B2A" }));

      rectSpecs.forEach(function (rc) {
        var zb = zById[rc.id];
        if (!zb) return;
        var ratio = Math.min(1, Math.sqrt((zb.xg || 0) / maxZxg));
        var alpha = 0.16 + ratio * 0.62;
        var fillCol = rc.id === "zona_14" ? "rgba(229,184,66," + alpha.toFixed(2) + ")" : "rgba(200,16,46," + alpha.toFixed(2) + ")";
        var g = svgEl("g", { class: "zone-danger-cell", tabindex: "0" });
        g.appendChild(svgEl("rect", {
          x: rc.x, y: rc.y, width: rc.w, height: rc.h,
          fill: fillCol,
          stroke: rc.id === "zona_14" ? "#E5B842" : "rgba(255,255,255,0.34)",
          "stroke-width": rc.id === "zona_14" ? "1.8" : "1.1",
          "stroke-dasharray": rc.id === "zona_14" ? "5 4" : null,
        }));

        var cx = rc.x + rc.w / 2;
        var cy = rc.y + rc.h / 2;
        if (rc.id === "centro_area") cy = syz(93.8);
        if (rc.id === "media_dist") cy = syz(67.2);

        g.appendChild(svgEl("text", { x: cx, y: cy - 6, "text-anchor": "middle", fill: "#FFFFFF", "font-size": "9.5", "font-weight": "800" }, zb.label));
        g.appendChild(svgEl("text", { x: cx, y: cy + 7, "text-anchor": "middle", fill: "#FACC15", "font-size": "11", "font-weight": "800" },
          zb.tiros + " tiros (" + fmt(zb.pct_tiros, 0) + "%)"
        ));
        g.appendChild(svgEl("text", { x: cx, y: cy + 19, "text-anchor": "middle", fill: "rgba(255,255,255,0.88)", "font-size": "9.2", "font-weight": "700" },
          "xGA " + fmt(zb.xg, 2) + " · " + zb.goles + " goles"
        ));

        tooltipCtrl.bind(g, function () {
          return {
            title: zb.label + " (" + zb.tiros + " tiros · " + fmt(zb.pct_tiros, 1) + "%)",
            lines: [
              "xGA Total: " + fmt(zb.xg, 2) + " · Goles concedidos: " + zb.goles,
              "Con Oso ON: " + zb.tiros_on + " tiros (" + fmt(zb.xg_on, 2) + " xGA)",
              "Sin Oso OFF: " + zb.tiros_off + " tiros (" + fmt(zb.xg_off, 2) + " xGA)",
            ],
          };
        });
        zSvg.appendChild(g);
      });

      // Portería superior referencia
      zSvg.appendChild(svgEl("rect", { x: sxz(30.34), y: syz(105) - 9, width: sxz(37.66) - sxz(30.34), height: 9, fill: "rgba(255,255,255,0.1)", stroke: "#FFFFFF", "stroke-width": "1.3" }));
      zFrame.appendChild(zSvg);
      card.appendChild(zFrame);

      var zFooter = el("div", { class: "viz-footer" });
      zFooter.appendChild(el("span", null, "Intensidad = xGA concedido por zona · Pasa el cursor para ver ON vs OFF"));
      zFooter.appendChild(el("span", { class: "tabular" }, "6 zonas defensivas"));
      card.appendChild(zFooter);
    } else {
      // Radiografía ON vs OFF
      var onD = z14.on || {};
      var offD = z14.off || {};
      var onoffList = el("div", { class: "onoff-list" });
      [
        ["Tiros Zona 14 / 90", onD.tiros_z14_p90, offD.tiros_z14_p90, 2, true, 6.0],
        ["xGA Total / 90", onD.xga_p90, offD.xga_p90, 2, true, 1.5],
        ["xG Medio por Tiro", onD.xg_por_tiro, offD.xg_por_tiro, 3, true, 0.14],
        ["Tiros Concedidos / 90", onD.tiros_conc_p90, offD.tiros_conc_p90, 2, true, 15.0],
        ["% Tiros Bloqueados", onD.pct_bloqueados, offD.pct_bloqueados, 1, false, 40.0],
      ].forEach(function (sp) {
        var vOn = sp[1];
        var vOff = sp[2];
        var dPct = (vOn !== null && vOn !== undefined && vOff) ? ((vOn - vOff) * 100) / vOff : null;
        var isGood = sp[4] ? (dPct || 0) < 0 : (dPct || 0) > 0;

        var item = el("div", { class: "onoff-item" });
        var ih = el("div", { class: "onoff-item-head" });
        ih.appendChild(el("span", null, sp[0]));
        if (dPct !== null) {
          ih.appendChild(el("span", {
            class: "kpi-chip " + (isGood ? "kpi-chip--delta-up" : "kpi-chip--delta-down") + " tabular",
          }, (dPct > 0 ? "+" : "") + fmt(dPct, 1) + "%"));
        }
        item.appendChild(ih);

        var pair = el("div", { class: "onoff-bar-pair" });
        [
          ["Con Oso ON", vOn, "onoff-fill-on", "#C8102E"],
          ["Sin Oso OFF", vOff, "onoff-fill-off", "#00205B"],
        ].forEach(function (side) {
          var sd = el("div", { class: "onoff-side" });
          var sl = el("div", { class: "onoff-side-lbl" });
          sl.appendChild(el("span", { style: "color:" + side[3] }, side[0]));
          sl.appendChild(el("span", { class: "tabular" }, fmt(side[1], sp[3]) + (sp[0].indexOf("%") >= 0 ? "%" : "")));
          sd.appendChild(sl);
          var tr = el("div", { class: "onoff-track" });
          tr.appendChild(el("div", { class: side[2], style: "width:" + Math.min(100, ((side[1] || 0) / sp[5]) * 100).toFixed(1) + "%" }));
          sd.appendChild(tr);
          pair.appendChild(sd);
        });
        item.appendChild(pair);
        onoffList.appendChild(item);
      });
      card.appendChild(onoffList);

      if (sits.length) {
        var sitGrid = el("div", { class: "sit-grid" });
        sits.slice(0, 6).forEach(function (st) {
          var ch = el("div", { class: "sit-chip" });
          ch.appendChild(el("span", null, st.label));
          ch.appendChild(el("small", { class: "tabular" }, "ON " + st.on_tiros + " (" + fmt(st.on_xg, 2) + ") · OFF " + st.off_tiros));
          sitGrid.appendChild(ch);
        });
        card.appendChild(sitGrid);
      }

      var footerOnOff = el("div", { class: "viz-footer" });
      footerOnOff.appendChild(el("span", { class: "tabular" },
        "Muestra: " + fmtInt(onD.minutos_reales || 0) + "' ON (" + fmt(onD.nineties, 1) + " x90) vs " + fmtInt(offD.minutos_reales || 0) + "' OFF (" + fmt(offD.nineties, 1) + " x90)"
      ));
      footerOnOff.appendChild(el("span", null, "Zona 14 & Situaciones"));
      card.appendChild(footerOnOff);
    }

    return card;
  }

  /* ==================== MÓDULO WEB: SINERGIA DEL DOBLE PIVOTE ==================== */
  function renderSynergyCard(slice, tooltipCtrl) {
    var sin = slice.sinergia_oso_govea;
    if (!sin || !sin.pj_juntos || !sin.oso || !sin.govea) return null;

    var oso = sin.oso;
    var gov = sin.govea;
    var esp = sin.espacial || {};
    var top6 = sin.vs_top6 || {};
    var card = el("section", { class: "synergy-card", "aria-label": "Sinergia del doble pivote Oso González y Omar Govea" });

    var head = el("div", { class: "viz-header" });
    var titles = el("div");
    titles.appendChild(el("h3", { class: "viz-title" },
      "Sinergia del Doble Pivote · #28 Oso González + #6 Omar Govea (" + sin.pj_juntos + " PJ Juntos)"
    ));
    titles.appendChild(el("p", { class: "viz-sub" },
      "Métricas exclusivas en partidos compartidos · El escudo físico (#28) complementando al metrónomo de pase (#6)"
    ));
    head.appendChild(titles);

    var pills = el("div", { class: "synergy-pills" });
    var pasesSum = (oso.pases_cmp_90 || 0) + (gov.pases_cmp_90 || 0);
    pills.appendChild(el("span", { class: "kpi-chip kpi-chip--positive tabular" }, fmt(pasesSum, 1) + " pases/90 entre ambos"));
    pills.appendChild(el("span", { class: "kpi-chip tabular" }, "Rating juntos: Oso " + fmt(oso.rating, 2) + " · Govea " + fmt(gov.rating, 2)));
    if (top6.con_duo && top6.otros) {
      pills.appendChild(el("span", { class: "kpi-chip kpi-chip--delta-up tabular" },
        "vs Top 6: " + fmt(top6.con_duo.ppp, 2) + " vs " + fmt(top6.otros.ppp, 2) + " PPP"
      ));
    }
    head.appendChild(pills);
    card.appendChild(head);

    var grid = el("div", { class: "synergy-grid-3" });

    // Col 1: Gráfica Mariposa (División de Tareas / 90)
    var col1 = el("div", { class: "synergy-subbox" });
    var t1 = el("h4", { class: "synergy-sub-title" }, "División de Tareas (Solo PJ Juntos)");
    var l1 = el("span", { class: "legend-row", style: "font-size:10px;text-transform:none;letter-spacing:0" });
    [["#C8102E", "Oso #28"], ["#00205B", "Govea #6"]].forEach(function (it) {
      var li = el("span", { class: "legend-item" });
      li.appendChild(el("span", { class: "legend-dot", style: "background:" + it[0] }));
      li.appendChild(document.createTextNode(it[1]));
      l1.appendChild(li);
    });
    t1.appendChild(l1);
    col1.appendChild(t1);

    var bfList = el("div", { class: "butterfly-list" });
    [
      ["Acc. Defensivas/90", oso.acc_def_90, gov.acc_def_90, 2, "", 9.0],
      ["Bloq. + Despejes/90", oso.bloq_desp_90, gov.bloq_desp_90, 2, "", 3.2],
      ["Tkl + Int / 90", oso.tkl_int_90, gov.tkl_int_90, 2, "", 5.0],
      ["% Duelos Aéreos", oso.duelos_aer_pct, gov.duelos_aer_pct, 1, "%", 75.0],
      ["% Precisión Pase", oso.pases_pct, gov.pases_pct, 1, "%", 100.0],
      ["% Pase Largo", oso.balones_largos_pct, gov.balones_largos_pct, 1, "%", 80.0],
    ].forEach(function (sp) {
      var vO = sp[1] || 0;
      var vG = sp[2] || 0;
      var oLead = vO >= vG;
      var row = el("div", { class: "butterfly-row", tabindex: "0" });
      row.appendChild(el("span", { class: "bf-val bf-val--left tabular" + (oLead ? " is-leader" : "") }, fmt(vO, sp[3]) + sp[4]));
      var trL = el("div", { class: "bf-track bf-track--left" });
      trL.appendChild(el("div", { class: "bf-fill--oso", style: "width:" + Math.min(100, (vO / sp[5]) * 100).toFixed(1) + "%" }));
      row.appendChild(trL);
      row.appendChild(el("span", { class: "bf-center-lbl" }, sp[0]));
      var trR = el("div", { class: "bf-track bf-track--right" });
      trR.appendChild(el("div", { class: "bf-fill--govea", style: "width:" + Math.min(100, (vG / sp[5]) * 100).toFixed(1) + "%" }));
      row.appendChild(trR);
      row.appendChild(el("span", { class: "bf-val bf-val--right tabular" + (!oLead ? " is-leader" : "") }, fmt(vG, sp[3]) + sp[4]));

      tooltipCtrl.bind(row, function () {
        var diff = Math.abs(vO - vG);
        return {
          title: sp[0] + " (" + sin.pj_juntos + " PJ Juntos)",
          lines: [
            "Oso #28: " + fmt(vO, sp[3]) + sp[4],
            "Govea #6: " + fmt(vG, sp[3]) + sp[4],
            "Ventaja " + (oLead ? "Oso" : "Govea") + ": +" + fmt(diff, sp[3]) + sp[4],
          ],
        };
      });
      bfList.appendChild(row);
    });
    col1.appendChild(bfList);
    grid.appendChild(col1);

    // Col 2: Reparto Espacial (Tercios de Profundidad y Carriles)
    var col2 = el("div", { class: "synergy-subbox" });
    col2.appendChild(el("h4", { class: "synergy-sub-title" }, "Reparto Espacial de Toques"));
    if (esp.oso && esp.govea) {
      var makeSpatialGroup = function (heading, segsOso, segsGov, legPairs) {
        var grp = el("div", { class: "spatial-group" });
        grp.appendChild(el("div", { class: "spatial-group-hdr" }, heading));
        [
          ["Oso #28", segsOso],
          ["Govea #6", segsGov],
        ].forEach(function (pr) {
          var sr = el("div", { class: "spatial-player-row" });
          sr.appendChild(el("span", { class: "spatial-pname" }, pr[0]));
          var bar = el("div", { class: "spatial-stack-bar" });
          pr[1].forEach(function (sg) {
            var txt = sg[0] >= 12 ? fmt(sg[0], 0) + "%" : "";
            bar.appendChild(el("div", {
              class: "spatial-seg tabular",
              style: "width:" + sg[0] + "%;background:" + sg[1] + (sg[2] ? ";color:" + sg[2] : ""),
              title: sg[3] + ": " + fmt(sg[0], 1) + "%",
            }, txt));
          });
          sr.appendChild(bar);
          grp.appendChild(sr);
        });
        var lg = el("div", { class: "spatial-legend" });
        legPairs.forEach(function (lp) {
          var it = el("span", { class: "legend-item" });
          it.appendChild(el("span", { class: "legend-dot", style: "background:" + lp[1] }));
          it.appendChild(document.createTextNode(lp[0]));
          lg.appendChild(it);
        });
        grp.appendChild(lg);
        return grp;
      };

      col2.appendChild(makeSpatialGroup(
        "Por Tercio Vertical (" + fmtInt(esp.oso.n) + " vs " + fmtInt(esp.govea.n) + " toques)",
        [[esp.oso.def_pct, "#00205B", null, "Propio"], [esp.oso.mid_pct, "#2563EB", null, "Medio"], [esp.oso.att_pct, "#E5B842", "#1A1D24", "Rival"]],
        [[esp.govea.def_pct, "#00205B", null, "Propio"], [esp.govea.mid_pct, "#2563EB", null, "Medio"], [esp.govea.att_pct, "#E5B842", "#1A1D24", "Rival"]],
        [["Tercio Propio", "#00205B"], ["Tercio Medio", "#2563EB"], ["Último Tercio", "#E5B842"]]
      ));
      col2.appendChild(makeSpatialGroup(
        "Por Carril Horizontal (Ancho de Cancha)",
        [[esp.oso.izq_pct, "#C8102E", null, "Izq"], [esp.oso.cen_pct, "#334155", null, "Centro"], [esp.oso.der_pct, "#0EA5E9", null, "Der"]],
        [[esp.govea.izq_pct, "#C8102E", null, "Izq"], [esp.govea.cen_pct, "#334155", null, "Centro"], [esp.govea.der_pct, "#0EA5E9", null, "Der"]],
        [["Izquierdo", "#C8102E"], ["Central", "#334155"], ["Derecho", "#0EA5E9"]]
      ));
    }
    grid.appendChild(col2);

    // Col 3: Impacto frente al Top 6 de Liga MX
    var col3 = el("div", { class: "synergy-subbox" });
    col3.appendChild(el("h4", { class: "synergy-sub-title" }, "Prueba Ante Rivales Top 6"));
    var b6 = el("div", { class: "big6-box" });
    var cd = top6.con_duo;
    var ot = top6.otros;

    if (cd || ot) {
      [
        ["Puntos por Partido vs Top 6", cd ? cd.ppp : 0, ot ? ot.ppp : 0, 2, "", 2.2],
        ["% Porterías a Cero vs Top 6", cd ? cd.cs_pct : 0, ot ? ot.cs_pct : 0, 1, "%", 50.0],
      ].forEach(function (bm) {
        var mDiv = el("div", { class: "big6-metric" });
        mDiv.appendChild(el("div", { class: "big6-m-title" }, bm[0]));
        [
          ["Oso+Govea (" + (cd ? cd.pj : 0) + ")", bm[1], "p2-xg-fill p2-xg-fill--contra"],
          ["Otros (" + (ot ? ot.pj : 0) + ")", bm[2], "p2-xg-fill p2-xg-fill--favor"],
        ].forEach(function (ln) {
          var lRow = el("div", { class: "big6-line" });
          lRow.appendChild(el("span", null, ln[0]));
          var tr = el("div", { class: "p2-xg-track" });
          tr.appendChild(el("div", { class: ln[2], style: "width:" + Math.min(100, ((ln[1] || 0) / bm[5]) * 100).toFixed(1) + "%" }));
          lRow.appendChild(tr);
          lRow.appendChild(el("span", { class: "tabular", style: "text-align:right" }, fmt(ln[1], bm[3]) + bm[4]));
          mDiv.appendChild(lRow);
        });
        b6.appendChild(mDiv);
      });

      var noteTxt = cd && ot
        ? "Ante América, Monterrey, Toluca, Cruz Azul, Tigres y Pumas: " + cd.record_ved + " con Oso+Govea vs " + ot.record_ved + " sin la dupla."
        : (cd ? "Balance frente al Top 6 con la dupla: " + cd.record_ved + " (" + cd.pj + " PJ)." : "Balance ante rivales Top 6 en la muestra: " + ot.record_ved + ".");
      b6.appendChild(el("p", { class: "big6-note" }, noteTxt));
    }
    col3.appendChild(b6);
    grid.appendChild(col3);

    card.appendChild(grid);
    return card;
  }

  /* ==================== RENDER PRINCIPAL PANEL 02 ==================== */
  function renderPanel2(rootEl, sidebarEl, payload, state, actions, tooltipCtrl) {
    var p2 = payload.panel2_colectivo;
    var slice = p2.slices[state.scope] || p2.slices[p2.default_scope || "Era Milito"];

    renderSidebar(sidebarEl, slice);

    rootEl.replaceChildren();
    var sr = slice.sidebar_resumen || {};
    var k = slice.kpis;

    var ctx = el("div", { class: "context-bar" });
    var leftCtx = el("div", { class: "context-pill" });
    leftCtx.appendChild(el("span", { class: "context-dot" }));
    leftCtx.appendChild(document.createTextNode(
      "Ventana activa: " + slice.label + " · " + k.pj + " PJ Liga MX · Balance " + (sr.record_ved || "")
    ));
    ctx.appendChild(leftCtx);
    ctx.appendChild(el("span", { class: "tabular" },
      (slice.tiros_concedidos || []).length + " tiros concedidos analizados · " + fmtInt(sr.total_toques_mc || 0) + " toques mediocampo"
    ));
    rootEl.appendChild(ctx);

    rootEl.appendChild(renderCollectiveKpis(slice));
    rootEl.appendChild(renderXgTimeline(slice, state, actions, tooltipCtrl));

    var rowMid = el("section", { class: "viz-grid-2" });
    rowMid.appendChild(renderParejasCard(slice, state, actions, tooltipCtrl));
    rowMid.appendChild(renderDuplasCard(slice, state, actions, tooltipCtrl));
    rootEl.appendChild(rowMid);

    var rowBot = el("section", { class: "viz-grid-2" });
    rowBot.appendChild(renderPositionalCard(slice, state, actions, tooltipCtrl));
    rowBot.appendChild(renderShotmapCard(slice, state, actions, tooltipCtrl));
    rootEl.appendChild(rowBot);

    var synCard = renderSynergyCard(slice, tooltipCtrl);
    if (synCard) rootEl.appendChild(synCard);
  }

  window.Panel2Module = {
    render: renderPanel2,
  };
})();
