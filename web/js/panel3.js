/* ==========================================================================
   Panel 03 · Benchmarking Liga MX & Relevos
   - Fotos editoriales full-bleed (consistentes con Paneles 01 y 02)
   - Comparativa multi-candidato simultánea (hasta 4 relevos + #28 Oso)
   - Renderizado 100% DOM/SVG seguro (zero innerHTML)
   ========================================================================== */
(function () {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";
  var COMPARE_PALETTE = [
    { stroke: "#C8102E", fill: "rgba(200, 16, 46, 0.18)", name: "Carmesí" },
    { stroke: "#2563EB", fill: "rgba(37, 99, 235, 0.15)", name: "Azul" },
    { stroke: "#059669", fill: "rgba(5, 150, 105, 0.15)", name: "Esmeralda" },
    { stroke: "#7C3AED", fill: "rgba(124, 58, 237, 0.15)", name: "Violeta" },
  ];

  // Encuadre específico por fotografía editorial para evitar zoom excesivo o recorte facial
  var HERO_FIT_BY_ID = {
    "430764": { pos: "56% 12%" },
    "1572849": { pos: "50% 22%" },
    "971628": { pos: "50% 22%" },
    "1801113": { pos: "50% 16%" },
    "1125498": { pos: "50% 14%" },
    "1125520": { pos: "58% 12%" },
    "950681": { pos: "50% 18%" },
    "1110661": { pos: "50% 18%" },
    "1239856": { pos: "58% 16%" },
    "1222037": { pos: "46% 18%" },
    "9900001": { contain: true, pos: "50% 8%" },
    "1520968": { contain: true, pos: "50% 8%" },
  };

  function appendHeroMedia(container, playerId, imgSrc, altText, imgCls) {
    var cfg = HERO_FIT_BY_ID[String(playerId)] || { pos: "50% 14%" };
    if (cfg.contain) {
      var bg = el("img", "p3-hero-bg-blur");
      bg.src = imgSrc;
      bg.alt = "";
      bg.setAttribute("aria-hidden", "true");
      container.appendChild(bg);

      var fg = el("img", "p3-hero-fg-contain");
      fg.src = imgSrc;
      fg.alt = altText;
      fg.style.objectPosition = cfg.pos;
      container.appendChild(fg);
    } else {
      var img = el("img", imgCls);
      img.src = imgSrc;
      img.alt = altText;
      img.style.objectPosition = cfg.pos;
      container.appendChild(img);
    }
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function svgEl(tag, attrs) {
    var node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (attrs[k] !== undefined && attrs[k] !== null) {
          node.setAttribute(k, String(attrs[k]));
        }
      });
    }
    return node;
  }

  function fmt(val, digits) {
    if (val === null || val === undefined || isNaN(val)) return "N/D";
    return Number(val).toFixed(digits === undefined ? 1 : digits);
  }

  function fmtDelta(val, digits, suffix) {
    if (val === null || val === undefined || isNaN(val)) return "N/D";
    var num = Number(val);
    var prefix = num > 0 ? "+" : "";
    return prefix + num.toFixed(digits === undefined ? 1 : digits) + (suffix || "");
  }

  function shortRutaLabel(ruta) {
    if (!ruta) return "N/D";
    if (ruta.indexOf("Mexicano Sub-23") >= 0) return "Sub-23 LMX";
    if (ruta.indexOf("Cantera") >= 0) return "Cantera/Exp.";
    return "Edad Pico LMX";
  }

  function routeChipClass(ruta) {
    if (!ruta) return "p3-route-chip";
    if (ruta.indexOf("Mexicano Sub-23") >= 0) return "p3-route-chip p3-route-chip--lmx";
    if (ruta.indexOf("Cantera") >= 0) return "p3-route-chip p3-route-chip--cantera";
    return "p3-route-chip p3-route-chip--pico";
  }

  function routeColor(ruta) {
    if (!ruta) return "#64748B";
    if (ruta.indexOf("Mexicano Sub-23") >= 0) return "#1D4ED8";
    if (ruta.indexOf("Cantera") >= 0) return "#D97706";
    return "#059669";
  }

  function heatmapTierClass(pct) {
    if (pct === null || pct === undefined || isNaN(pct)) return "hm-cell hm-na";
    var p = Number(pct);
    if (p >= 80) return "hm-cell hm-tier-5";
    if (p >= 60) return "hm-cell hm-tier-4";
    if (p >= 40) return "hm-cell hm-tier-3";
    if (p >= 20) return "hm-cell hm-tier-2";
    return "hm-cell hm-tier-1";
  }

  function makeClubLogo(teamId, clubName, className) {
    var img = el("img", className || "p3-tbl-club");
    img.src = teamId ? "assets/clubs/" + teamId + ".png" : "assets/clubs/chivas_crest_hd.png";
    img.alt = clubName || "Club";
    return img;
  }

  function getAxisShort(ejeName) {
    var map = {
      "Entradas / 90": "Entradas/90",
      "Intercepciones / 90": "Intercep./90",
      "Acc. Defensivas / 90": "Acc. Def./90",
      "Recuperaciones / 90": "Recup./90",
      "Pases Precisos / 90": "Pases/90",
      "% Precisión Pase": "% Pase",
      "% Pase Largo": "% Largo",
      "Ocasiones Creadas / 90": "Ocasiones/90",
    };
    return map[ejeName] || ejeName;
  }

  function getColorForIndex(idx) {
    return COMPARE_PALETTE[idx % COMPARE_PALETTE.length];
  }

  function getSelectedColor(candId, selectedCands) {
    for (var i = 0; i < selectedCands.length; i++) {
      if (selectedCands[i].player_id === candId) {
        return getColorForIndex(i);
      }
    }
    return null;
  }

  /* ------------------------------------------------------------------------
     Sidebar · Editorial Full-Bleed Hero + Bio 3x2 + Cara a Cara + Progresión
     ------------------------------------------------------------------------ */
  function renderSidebar(sidebarEl, p3, filteredCands, selectedCands, state, handlers, tooltipCtrl) {
    sidebarEl.replaceChildren();
    var oso = p3.oso_base;
    var focusIdx = Math.min(Math.max(0, state.p3SidebarFocusIdx || 0), Math.max(0, selectedCands.length - 1));
    var focusedCand = selectedCands.length > 0 ? selectedCands[focusIdx] : null;
    var subject = focusedCand || oso;
    var ext = subject.perfil_extendido || {};
    var osoExt = oso.perfil_extendido || {};

    // 1. Editorial Hero Card (100% consistente con Paneles 01 y 02)
    if (selectedCands.length <= 1) {
      var hero = el("div", "hero-card" + (focusedCand ? " p3-hero-card" : ""));
      var heroSrc = focusedCand ? focusedCand.foto_hero : (oso.foto_hero || "assets/players/oso_hero_panel1.jpg");
      appendHeroMedia(hero, subject.player_id, heroSrc, subject.jugador, focusedCand ? "p3-hero-img" : "");

      if (focusedCand) {
        var pill = el("div", "p3-hero-club-pill");
        pill.appendChild(makeClubLogo(focusedCand.team_id, focusedCand.club, ""));
        pill.appendChild(document.createTextNode(focusedCand.club));
        hero.appendChild(pill);
      }

      var overlay = el("div", "hero-overlay");
      overlay.appendChild(el("h2", null, subject.jugador.toUpperCase()));
      overlay.appendChild(
        el(
          "p",
          "sidebar-role",
          focusedCand
            ? focusedCand.arquetipo + " · " + focusedCand.ranking_ancla_ref
            : "#28 · " + oso.arquetipo + " · Base Liga MX"
        )
      );
      hero.appendChild(overlay);
      sidebarEl.appendChild(hero);
    } else {
      // Split-Hero Multi-Candidato apaisado (2, 2+1 o 2x2) para evitar zoom vertical
      var splitCls = "p3-hero-split p3-hero-split--" + selectedCands.length;
      var splitHero = el("div", splitCls);
      selectedCands.forEach(function (c, idx) {
        var col = getColorForIndex(idx);
        var pane = el("div", "p3-hero-split-pane" + (idx === focusIdx ? " is-focused" : ""));
        appendHeroMedia(pane, c.player_id, c.foto_hero, c.jugador, "p3-split-img");
        pane.appendChild(el("div", "p3-hero-split-overlay"));

        var tag = el("div", "p3-hero-split-tag");
        var dot = el("span", "p3-color-dot");
        dot.style.background = col.stroke;
        tag.appendChild(dot);
        tag.appendChild(document.createTextNode(c.jugador.split(" ").slice(-1)[0]));
        pane.appendChild(tag);

        pane.addEventListener("click", function () {
          handlers.setP3SidebarFocusIdx(idx);
        });
        tooltipCtrl.bind(pane, function () {
          return {
            title: c.jugador + " · " + c.club,
            lines: ["Clic para ver ficha lateral completa", "Índice Ancla: " + fmt(c.indice_ancla, 1)],
          };
        });
        splitHero.appendChild(pane);
      });
      sidebarEl.appendChild(splitHero);

      // Focus identity + switcher pills
      var focusBar = el("div", "p3-sb-focus-bar");
      selectedCands.forEach(function (c, idx) {
        var col = getColorForIndex(idx);
        var btn = el("button", "p3-sb-focus-btn" + (idx === focusIdx ? " is-active" : ""));
        btn.type = "button";
        var dot = el("span", "p3-color-dot");
        dot.style.background = col.stroke;
        btn.appendChild(dot);
        btn.appendChild(document.createTextNode(c.jugador.split(" ").slice(-1)[0]));
        btn.addEventListener("click", function () {
          handlers.setP3SidebarFocusIdx(idx);
        });
        focusBar.appendChild(btn);
      });
      sidebarEl.appendChild(focusBar);

      var idBlk = el("div", "sidebar-identity");
      idBlk.appendChild(el("h2", null, focusedCand.jugador.toUpperCase()));
      idBlk.appendChild(el("p", null, focusedCand.club + " · " + focusedCand.arquetipo + " · " + focusedCand.ranking_ancla_ref));
      sidebarEl.appendChild(idBlk);
    }

    // 2. Bio grid 3x2
    var bioGrid = el("div", "bio-grid");
    var bioItems = focusedCand
      ? [
          { k: "CLUB", v: focusedCand.club },
          { k: "EDAD", v: focusedCand.edad_label },
          { k: "MINUTOS", v: (focusedCand.minutos || 0).toLocaleString("en-US") + "'" },
          { k: "RATING", v: fmt(focusedCand.rating, 2) },
          { k: "SIMILITUD", v: fmt(focusedCand.similitud_oso_pct, 1) + "%" },
          { k: "EJES RADAR", v: focusedCand.comparable_axes + " / 8" },
        ]
      : [
          { k: "CLUB BASE", v: oso.club },
          { k: "EDAD BASE", v: oso.edad_label },
          { k: "MINUTOS", v: (oso.minutos || 0).toLocaleString("en-US") + "'" },
          { k: "RATING", v: fmt(oso.rating, 2) },
          { k: "CANDIDATOS", v: filteredCands.length + " / 11" },
          { k: "SUB-23", v: filteredCands.filter(function (c) { return c.es_sub23; }).length + " Perfiles" },
        ];
    bioItems.forEach(function (item) {
      var cell = el("div", "bio-cell");
      cell.appendChild(el("span", "bio-k", item.k));
      cell.appendChild(el("span", "bio-v", item.v));
      bioGrid.appendChild(cell);
    });
    sidebarEl.appendChild(bioGrid);

    // 3. Cara a Cara vs Oso
    var sH2h = el("section", "sidebar-section");
    sH2h.appendChild(el("h3", "sidebar-heading", focusedCand ? "CARA A CARA VS. #28 OSO" : "REFERENCIA ANCLA · #28 OSO"));
    var h2hList = el("ul", "fm-stat-list");
    var h2hMetrics = [
      {
        label: "Índice Ancla (/100)",
        val: focusedCand
          ? fmt(focusedCand.indice_ancla, 1) + " (" + fmtDelta(focusedCand.delta_indice_ancla, 1) + ")"
          : fmt(oso.indice_ancla, 1),
        bar: subject.indice_ancla || 0,
      },
      {
        label: "Tkl + Int / 90",
        val: focusedCand
          ? fmt(focusedCand.tkl_plus_int_90, 2) + " (" + fmtDelta(focusedCand.tkl_plus_int_90 - oso.tkl_plus_int_90, 2) + ")"
          : fmt(oso.tkl_plus_int_90, 2),
        bar: Math.min(100, ((subject.tkl_plus_int_90 || 0) / 5.5) * 100),
      },
      {
        label: "Acc. Defensivas / 90",
        val: focusedCand
          ? fmt(focusedCand.acc_def_90, 2) + " (" + fmtDelta(focusedCand.acc_def_90 - oso.acc_def_90, 2) + ")"
          : fmt(oso.acc_def_90, 2),
        bar: Math.min(100, ((subject.acc_def_90 || 0) / 8.5) * 100),
      },
      {
        label: "% Precisión Pase",
        val: focusedCand
          ? fmt(focusedCand.pases_cmp_pct, 1) + "% (" + fmtDelta(focusedCand.pases_cmp_pct - oso.pases_cmp_pct, 1, "pp") + ")"
          : fmt(oso.pases_cmp_pct, 1) + "%",
        bar: Math.min(100, subject.pases_cmp_pct || 0),
      },
      {
        label: "% Pase Largo",
        val: focusedCand
          ? fmt(focusedCand.balones_largos_pct, 1) + "% (" + fmtDelta(focusedCand.delta_pase_largo_pct, 1, "pp") + ")"
          : fmt(oso.balones_largos_pct, 1) + "%",
        bar: Math.min(100, subject.balones_largos_pct || 0),
      },
    ];
    h2hMetrics.forEach(function (m) {
      var li = el("li", "fm-stat-item");
      var row = el("div", "fm-stat-row");
      row.appendChild(el("span", "fm-stat-label", m.label));
      row.appendChild(el("span", "fm-stat-val", m.val));
      li.appendChild(row);
      var track = el("div", "fm-bar-track");
      var fill = el("div", "fm-bar-fill");
      fill.style.width = Math.max(4, Math.min(100, m.bar || 0)).toFixed(0) + "%";
      track.appendChild(fill);
      li.appendChild(track);
      h2hList.appendChild(li);
    });
    sH2h.appendChild(h2hList);
    sidebarEl.appendChild(sH2h);

    // 4. Pases, Tiros y Progresión (/90)
    var sProg = el("section", "sidebar-section");
    sProg.appendChild(el("h3", "sidebar-heading", "PASES, TIROS Y PROGRESIÓN (/90)"));
    var progGrid = el("div", "p3-sb-compare-grid");
    var progCards = [
      {
        k: "PASES PREC./90",
        v: fmt(ext.pases_precisos_90, 1),
        sub: focusedCand && ext.pases_precisos_90 !== null ? fmtDelta(ext.pases_precisos_90 - osoExt.pases_precisos_90, 1) + " vs Oso" : "Base: " + fmt(osoExt.pases_precisos_90, 1),
      },
      {
        k: "OCASIONES/90",
        v: fmt(ext.ocasiones_creadas_90, 2),
        sub: focusedCand && ext.ocasiones_creadas_90 !== null ? fmtDelta(ext.ocasiones_creadas_90 - osoExt.ocasiones_creadas_90, 2) + " vs Oso" : "Base: " + fmt(osoExt.ocasiones_creadas_90, 2),
      },
      {
        k: "xG + xA / 90",
        v: ext.xg_xa_90 !== null && ext.xg_xa_90 !== undefined ? fmt(ext.xg_xa_90, 3) : "N/D",
        sub: ext.xg_xa_90 !== null ? "xG " + fmt(ext.xg_90, 2) + " · xA " + fmt(ext.xa_90, 2) : "Sin reg. LMX",
      },
      {
        k: "RECUP. ÚLT. 1/3",
        v: ext.recup_ultimo_tercio_90 !== null && ext.recup_ultimo_tercio_90 !== undefined ? fmt(ext.recup_ultimo_tercio_90, 2) : "N/D",
        sub: ext.regates_exitosos_90 !== null && ext.regates_exitosos_90 !== undefined ? "Regates: " + fmt(ext.regates_exitosos_90, 2) : "Cantera / Exp.",
      },
    ];
    progCards.forEach(function (pc) {
      var pill = el("div", "p3-sb-pill");
      pill.appendChild(el("span", "p3-sb-pill-k", pc.k));
      pill.appendChild(el("span", "p3-sb-pill-v", pc.v));
      pill.appendChild(el("span", "p3-sb-pill-sub", pc.sub));
      progGrid.appendChild(pill);
    });
    sProg.appendChild(progGrid);
    sidebarEl.appendChild(sProg);

    // 5. Dictamen de Scouting
    var sTac = el("section", "sidebar-section");
    sTac.appendChild(el("h3", "sidebar-heading", "DICTAMEN DE SCOUTING"));
    sTac.appendChild(el("p", "tactical-read", subject.dictamen_scouting));
    sidebarEl.appendChild(sTac);

    // 6. Ancla / Podio / Resumen Comparativa
    var box = el("section", "ancla-box");
    var wm = el("img", "ancla-watermark");
    wm.src = "assets/clubs/chivas_crest_hd.png";
    wm.alt = "";
    wm.setAttribute("aria-hidden", "true");
    box.appendChild(wm);

    if (selectedCands.length > 1) {
      box.appendChild(el("h3", null, "RANKING ANCLA COMPARATIVA (" + selectedCands.length + ")"));
      var podiumMulti = el("div", "p3-podium-list");
      selectedCands
        .slice()
        .sort(function (a, b) {
          return (b.indice_ancla || 0) - (a.indice_ancla || 0);
        })
        .forEach(function (c, idx) {
          var col = getSelectedColor(c.player_id, selectedCands);
          var btn = el("button", "p3-podium-item");
          btn.type = "button";
          var left = el("span", "p3-podium-left");
          var dot = el("span", "p3-color-dot");
          dot.style.background = col ? col.stroke : "#FFFFFF";
          left.appendChild(dot);
          left.appendChild(el("span", "p3-podium-name", "#" + (idx + 1) + " " + c.jugador));
          btn.appendChild(left);
          btn.appendChild(el("span", "p3-podium-score", fmt(c.indice_ancla, 1)));
          btn.addEventListener("click", function () {
            var realIdx = selectedCands.findIndex(function (sc) {
              return sc.player_id === c.player_id;
            });
            handlers.setP3SidebarFocusIdx(realIdx >= 0 ? realIdx : 0);
          });
          podiumMulti.appendChild(btn);
        });
      box.appendChild(podiumMulti);
    } else if (focusedCand) {
      box.appendChild(el("h3", null, "ÍNDICE DE SUCESIÓN ANCLA"));
      box.appendChild(el("div", "ancla-score", fmt(focusedCand.indice_ancla, 1)));
      box.appendChild(
        el(
          "div",
          "ancla-rank",
          focusedCand.ranking_ancla_ref + " · " + fmtDelta(focusedCand.delta_indice_ancla, 1) + " vs Oso (" + fmt(oso.indice_ancla, 1) + ")"
        )
      );
      box.appendChild(
        el(
          "div",
          "ancla-sub",
          "Trabajo Físico: " + fmt(focusedCand.score_trabajo_fisico, 1) + " · Equilibrio Balón: " + fmt(focusedCand.score_equilibrio_pase, 1)
        )
      );
    } else {
      box.appendChild(el("h3", null, "PODIO DE SUCESIÓN CDG"));
      var top3 = filteredCands
        .slice()
        .sort(function (a, b) {
          return (b.indice_ancla || 0) - (a.indice_ancla || 0);
        })
        .slice(0, 3);
      var podium = el("div", "p3-podium-list");
      top3.forEach(function (c, idx) {
        var btn = el("button", "p3-podium-item");
        btn.type = "button";
        var left = el("span", "p3-podium-left");
        left.appendChild(el("span", "p3-podium-rank", "#" + (idx + 1)));
        left.appendChild(el("span", "p3-podium-name", c.jugador + " (" + c.edad + ")"));
        btn.appendChild(left);
        btn.appendChild(el("span", "p3-podium-score", fmt(c.indice_ancla, 1)));
        btn.addEventListener("click", function () {
          handlers.setP3SingleCandidate(c.player_id);
        });
        tooltipCtrl.bind(btn, function () {
          return {
            title: c.jugador + " · " + c.club,
            lines: [
              "Clic para enfocar expediente completo",
              "Índice Ancla: " + fmt(c.indice_ancla, 1) + " (" + fmtDelta(c.delta_indice_ancla, 1) + " vs Oso)",
              "Similitud Oso: " + fmt(c.similitud_oso_pct, 1) + "%",
            ],
          };
        });
        podium.appendChild(btn);
      });
      box.appendChild(podium);
    }
    sidebarEl.appendChild(box);
  }

  /* ------------------------------------------------------------------------
     Context & Multi-Compare Bar
     ------------------------------------------------------------------------ */
  function buildContextBar(filteredCands, selectedCands, state, handlers) {
    var bar = el("div", "p3-context-bar");
    var left = el("div", "p3-context-left");
    left.appendChild(el("span", "p3-context-dot"));

    if (selectedCands.length === 0) {
      var msg =
        "Vista General Scouting · " +
        (state.p3Ruta === "ALL" ? "Todas las rutas (11 relevos)" : state.p3Ruta + " (" + filteredCands.length + " relevos)") +
        " vs. #28 Oso González";
      left.appendChild(el("strong", null, msg));
    } else if (selectedCands.length === 1) {
      var ac = selectedCands[0];
      left.appendChild(
        el(
          "strong",
          null,
          "Expediente activo: " + ac.jugador + " (" + ac.club + " · " + ac.edad_label + " · " + ac.comparable_axes + "/8 ejes)"
        )
      );
    } else {
      left.appendChild(el("strong", null, "Comparando " + selectedCands.length + " relevos vs. #28 Oso:"));
      selectedCands.forEach(function (c, idx) {
        var col = getColorForIndex(idx);
        var chip = el("span", "p3-compare-chip");
        var dot = el("span", "p3-color-dot");
        dot.style.background = col.stroke;
        chip.appendChild(dot);
        chip.appendChild(document.createTextNode(c.jugador + " (" + fmt(c.indice_ancla, 1) + ")"));
        var rm = el("button", "p3-compare-chip-x", "×");
        rm.type = "button";
        rm.setAttribute("aria-label", "Quitar " + c.jugador);
        rm.addEventListener("click", function () {
          handlers.removeP3Candidate(c.player_id);
        });
        chip.appendChild(rm);
        left.appendChild(chip);
      });
    }
    bar.appendChild(left);

    var right = el("div", "p3-context-actions");
    if (selectedCands.length < 4) {
      var availableToAdd = filteredCands.filter(function (c) {
        return !selectedCands.some(function (sc) {
          return sc.player_id === c.player_id;
        });
      });
      if (availableToAdd.length > 0) {
        var addSel = el("select", "p3-add-select");
        addSel.id = "p3-add-compare-select";
        addSel.setAttribute("aria-label", "Añadir candidato a comparativa");
        var optDefault = el(
          "option",
          null,
          selectedCands.length === 0 ? "+ Comparar varios relevos (máx. 4)..." : "+ Añadir a comparar (" + selectedCands.length + "/4)..."
        );
        optDefault.value = "";
        optDefault.selected = true;
        addSel.appendChild(optDefault);
        availableToAdd.forEach(function (c) {
          var o = el("option", null, c.jugador + " · " + c.club + " (" + fmt(c.indice_ancla, 1) + ")");
          o.value = c.player_id;
          addSel.appendChild(o);
        });
        addSel.addEventListener("change", function () {
          if (addSel.value) handlers.toggleP3CompareCandidate(addSel.value);
        });
        right.appendChild(addSel);
      }
    }

    if (selectedCands.length > 0) {
      var resetBtn = el("button", "p3-reset-btn", "✕ Limpiar (" + selectedCands.length + ")");
      resetBtn.type = "button";
      resetBtn.addEventListener("click", function () {
        handlers.clearP3Selection();
      });
      right.appendChild(resetBtn);
    } else if (state.p3Ruta !== "ALL") {
      var resetRuta = el("button", "p3-reset-btn", "✕ Ver 3 Rutas (11)");
      resetRuta.type = "button";
      resetRuta.addEventListener("click", function () {
        handlers.setP3Ruta("ALL");
      });
      right.appendChild(resetRuta);
    }

    bar.appendChild(right);
    return bar;
  }

  /* ------------------------------------------------------------------------
     KPI Row (1x4) — Soporta Vista General, 1 Candidato (1:1 PBI) y 2-4 Candidatos
     ------------------------------------------------------------------------ */
  function buildKpiRow(p3, filteredCands, selectedCands) {
    var oso = p3.oso_base;
    var row = el("section", "kpi-grid-4");
    var cards;

    if (selectedCands.length === 1) {
      var activeCand = selectedCands[0];
      cards = [
        {
          label: "Índice Ancla (/100)",
          value: fmt(activeCand.indice_ancla, 1),
          sub: activeCand.ranking_ancla_ref + " (" + activeCand.comparable_axes + " ejes)",
          badge: fmtDelta(activeCand.delta_indice_ancla, 1) + " vs Oso",
          badgeCls: activeCand.delta_indice_ancla >= 0 ? "kpi-badge kpi-badge--pos" : "kpi-badge kpi-badge--neg",
          accent: "kpi-card--gold",
        },
        {
          label: "Tkl + Int / 90",
          value: fmt(activeCand.tkl_plus_int_90, 2),
          sub: "Acc. Def/90: " + fmt(activeCand.acc_def_90, 2),
          badge: fmtDelta(activeCand.tkl_plus_int_90 - oso.tkl_plus_int_90, 2) + " vs Oso",
          badgeCls: activeCand.tkl_plus_int_90 >= oso.tkl_plus_int_90 ? "kpi-badge kpi-badge--pos" : "kpi-badge kpi-badge--neg",
          accent: "kpi-card--navy",
        },
        {
          label: "% Pase Largo",
          value: fmt(activeCand.balones_largos_pct, 1) + "%",
          sub: "Precisión total: " + fmt(activeCand.pases_cmp_pct, 1) + "%",
          badge: fmtDelta(activeCand.delta_pase_largo_pct, 1, "pp") + " vs Oso",
          badgeCls: activeCand.delta_pase_largo_pct >= 0 ? "kpi-badge kpi-badge--pos" : "kpi-badge kpi-badge--neg",
          accent: "kpi-card--red",
        },
        {
          label: "Similitud vs. #28 Oso",
          value: fmt(activeCand.similitud_oso_pct, 1) + "%",
          sub: activeCand.edad_label + " · " + activeCand.club,
          badge: shortRutaLabel(activeCand.categoria_scouting),
          badgeCls: "kpi-badge kpi-badge--info",
          accent: "kpi-card--green",
        },
      ];
    } else if (selectedCands.length > 1) {
      var bestAncla = selectedCands.slice().sort(function (a, b) { return (b.indice_ancla || 0) - (a.indice_ancla || 0); })[0];
      var bestTkl = selectedCands.slice().sort(function (a, b) { return (b.tkl_plus_int_90 || 0) - (a.tkl_plus_int_90 || 0); })[0];
      var bestLargo = selectedCands.slice().sort(function (a, b) { return (b.balones_largos_pct || 0) - (a.balones_largos_pct || 0); })[0];
      var bestSim = selectedCands.slice().sort(function (a, b) { return (b.similitud_oso_pct || 0) - (a.similitud_oso_pct || 0); })[0];
      cards = [
        {
          label: "Líder Ancla (Grupo)",
          value: fmt(bestAncla.indice_ancla, 1),
          sub: bestAncla.jugador + " (" + bestAncla.club + ")",
          badge: fmtDelta(bestAncla.delta_indice_ancla, 1) + " vs Oso",
          badgeCls: bestAncla.delta_indice_ancla >= 0 ? "kpi-badge kpi-badge--pos" : "kpi-badge kpi-badge--neg",
          accent: "kpi-card--gold",
        },
        {
          label: "Líder Tkl + Int / 90",
          value: fmt(bestTkl.tkl_plus_int_90, 2),
          sub: bestTkl.jugador + " · Acc.Def " + fmt(bestTkl.acc_def_90, 2),
          badge: fmtDelta(bestTkl.tkl_plus_int_90 - oso.tkl_plus_int_90, 2) + " vs Oso",
          badgeCls: bestTkl.tkl_plus_int_90 >= oso.tkl_plus_int_90 ? "kpi-badge kpi-badge--pos" : "kpi-badge kpi-badge--neg",
          accent: "kpi-card--navy",
        },
        {
          label: "Líder % Pase Largo",
          value: fmt(bestLargo.balones_largos_pct, 1) + "%",
          sub: bestLargo.jugador + " · Prec. " + fmt(bestLargo.pases_cmp_pct, 1) + "%",
          badge: fmtDelta(bestLargo.delta_pase_largo_pct, 1, "pp") + " vs Oso",
          badgeCls: bestLargo.delta_pase_largo_pct >= 0 ? "kpi-badge kpi-badge--pos" : "kpi-badge kpi-badge--neg",
          accent: "kpi-card--red",
        },
        {
          label: "Mayor Similitud Oso",
          value: fmt(bestSim.similitud_oso_pct, 1) + "%",
          sub: bestSim.jugador + " · " + bestSim.edad_label,
          badge: selectedCands.length + " en comparativa",
          badgeCls: "kpi-badge kpi-badge--info",
          accent: "kpi-card--green",
        },
      ];
    } else {
      var topByAncla = filteredCands.slice().sort(function (a, b) { return (b.indice_ancla || 0) - (a.indice_ancla || 0); })[0];
      var topSim = filteredCands.slice().sort(function (a, b) { return (b.similitud_oso_pct || 0) - (a.similitud_oso_pct || 0); })[0];
      var avgAncla = filteredCands.reduce(function (s, c) { return s + (c.indice_ancla || 0); }, 0) / Math.max(1, filteredCands.length);
      var sub23Count = filteredCands.filter(function (c) { return c.es_sub23; }).length;

      cards = [
        {
          label: "Referencia #28 Oso",
          value: fmt(oso.indice_ancla, 1),
          sub: oso.ranking_ancla_ref + " · " + oso.edad_label,
          badge: "Benchmark Base",
          badgeCls: "kpi-badge kpi-badge--navy",
          accent: "kpi-card--gold",
        },
        {
          label: "Líder Shortlist Ancla",
          value: topByAncla ? fmt(topByAncla.indice_ancla, 1) : "N/D",
          sub: topByAncla ? topByAncla.jugador + " (" + topByAncla.club + ")" : "",
          badge: topByAncla ? fmtDelta(topByAncla.delta_indice_ancla, 1) + " vs Oso" : "",
          badgeCls: "kpi-badge kpi-badge--pos",
          accent: "kpi-card--navy",
        },
        {
          label: "Media Filtro Actual",
          value: fmt(avgAncla, 1),
          sub: filteredCands.length + " candidatos · " + sub23Count + " Sub-23",
          badge: fmtDelta(avgAncla - oso.indice_ancla, 1) + " vs Oso",
          badgeCls: avgAncla >= oso.indice_ancla ? "kpi-badge kpi-badge--pos" : "kpi-badge kpi-badge--info",
          accent: "kpi-card--red",
        },
        {
          label: "Mayor Similitud Oso",
          value: topSim ? fmt(topSim.similitud_oso_pct, 1) + "%" : "N/D",
          sub: topSim ? topSim.jugador + " · " + topSim.edad_label : "",
          badge: topSim ? topSim.club : "",
          badgeCls: "kpi-badge kpi-badge--info",
          accent: "kpi-card--green",
        },
      ];
    }

    cards.forEach(function (c) {
      var card = el("article", "kpi-card " + c.accent);
      card.appendChild(el("div", "kpi-label", c.label));
      var valRow = el("div", "kpi-value-row");
      valRow.appendChild(el("span", "kpi-value", c.value));
      if (c.badge) valRow.appendChild(el("span", c.badgeCls, c.badge));
      card.appendChild(valRow);
      card.appendChild(el("div", "kpi-sub", c.sub));
      row.appendChild(card);
    });
    return row;
  }

  /* ------------------------------------------------------------------------
     Card 1: Radar H2H Multi-Polígono | Evolución Torneos Multi-Línea
     ------------------------------------------------------------------------ */
  function buildRadarCard(p3, filteredCands, selectedCands, state, handlers, tooltipCtrl) {
    var oso = p3.oso_base;
    var targets = selectedCands.length > 0 ? selectedCands : (filteredCands[0] ? [filteredCands[0]] : []);
    var card = el("article", "viz-card");

    var header = el("div", "viz-header");
    var titleWrap = el("div");
    titleWrap.appendChild(
      el("h3", "viz-title", state.p3RadarTab === "radar" ? "Perfil Radar H2H (Percentiles LMX)" : "Evolución por Torneos (Ap24–Ap26)")
    );
    var targetNames = targets.map(function (t) { return t.jugador; }).join(" vs. ");
    titleWrap.appendChild(
      el(
        "p",
        "viz-sub",
        state.p3RadarTab === "radar"
          ? "#28 Oso + Top 50 vs. " + (targetNames || "Relevo")
          : "Índice Ancla cronológico en Liga MX (#28 Oso vs. " + (targetNames || "Relevo") + ")"
      )
    );
    header.appendChild(titleWrap);

    var tabs = el("div", "viz-tabs");
    [
      { id: "radar", label: "Radar H2H" },
      { id: "evolucion", label: "Evolución Torneos" },
    ].forEach(function (t) {
      var b = el("button", "viz-tab" + (state.p3RadarTab === t.id ? " is-active" : ""), t.label);
      b.type = "button";
      b.addEventListener("click", function () {
        handlers.setP3RadarTab(t.id);
      });
      tabs.appendChild(b);
    });
    header.appendChild(tabs);
    card.appendChild(header);

    if (state.p3RadarTab === "radar") {
      var layout = el("div", "p3-radar-layout");
      var wrap = el("div", "radar-svg-wrap");
      var svg = svgEl("svg", { viewBox: "0 0 330 300", class: "chart-svg", role: "img", "aria-label": "Radar comparativo" });

      var cx = 165;
      var cy = 152;
      var maxR = 104;
      var numAxes = 8;

      function ptFor(i, pct) {
        var ang = -Math.PI / 2 + (i * 2 * Math.PI) / numAxes;
        var rad = (Math.max(0, Math.min(100, pct || 0)) / 100) * maxR;
        return [cx + rad * Math.cos(ang), cy + rad * Math.sin(ang)];
      }

      [25, 50, 75, 100].forEach(function (lvl) {
        var pts = [];
        for (var i = 0; i < numAxes; i++) {
          var p = ptFor(i, lvl);
          pts.push(p[0].toFixed(1) + "," + p[1].toFixed(1));
        }
        svg.appendChild(
          svgEl("polygon", {
            points: pts.join(" "),
            fill: "none",
            stroke: lvl === 50 ? "#CBD5E1" : "#E2E8F0",
            "stroke-dasharray": lvl === 50 ? "4 3" : "none",
            "stroke-width": lvl === 100 ? "1.3" : "1",
          })
        );
        var lblP = ptFor(0, lvl);
        var ringTxt = svgEl("text", { x: (lblP[0] + 5).toFixed(1), y: (lblP[1] + 4).toFixed(1), fill: "#94A3B8", "font-size": "8.5", "font-weight": "700" });
        ringTxt.textContent = String(lvl);
        svg.appendChild(ringTxt);
      });

      oso.radar.forEach(function (ax, idx) {
        var outer = ptFor(idx, 100);
        svg.appendChild(svgEl("line", { x1: cx, y1: cy, x2: outer[0].toFixed(1), y2: outer[1].toFixed(1), stroke: "#E2E8F0", "stroke-width": "1" }));
        var lblPos = ptFor(idx, 121);
        var anchor = "middle";
        if (Math.cos(-Math.PI / 2 + (idx * 2 * Math.PI) / numAxes) > 0.35) anchor = "start";
        if (Math.cos(-Math.PI / 2 + (idx * 2 * Math.PI) / numAxes) < -0.35) anchor = "end";
        var t = svgEl("text", { x: lblPos[0].toFixed(1), y: (lblPos[1] + 3).toFixed(1), "text-anchor": anchor, fill: "#334155", "font-size": "9.3", "font-weight": "700" });
        t.textContent = getAxisShort(ax.eje);
        svg.appendChild(t);
      });

      var top50Pts = (p3.mediana_top50 || []).map(function (ax, idx) {
        var p = ptFor(idx, ax.percentil);
        return p[0].toFixed(1) + "," + p[1].toFixed(1);
      });
      if (top50Pts.length === 8) {
        svg.appendChild(svgEl("polygon", { points: top50Pts.join(" "), fill: "rgba(217, 119, 6, 0.07)", stroke: "#D97706", "stroke-width": "1.5", "stroke-dasharray": "4 3" }));
      }

      var osoPts = oso.radar.map(function (ax, idx) {
        var p = ptFor(idx, ax.percentil);
        return p[0].toFixed(1) + "," + p[1].toFixed(1);
      });
      svg.appendChild(svgEl("polygon", { points: osoPts.join(" "), fill: "rgba(11, 30, 59, 0.11)", stroke: "#0B1E3B", "stroke-width": "2.1" }));

      // Draw every target polygon (handle omitted axes without falsifying zeros)
      targets.forEach(function (cand, tIdx) {
        var col = getColorForIndex(tIdx);
        var validPts = [];
        cand.radar.forEach(function (ax, idx) {
          if (ax.percentil !== null && ax.percentil !== undefined) {
            validPts.push(ptFor(idx, ax.percentil));
          }
        });
        if (validPts.length >= 3) {
          svg.appendChild(
            svgEl("polygon", {
              points: validPts.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" "),
              fill: col.fill,
              stroke: col.stroke,
              "stroke-width": targets.length > 2 ? "2.0" : "2.4",
            })
          );
        }
        cand.radar.forEach(function (ax, idx) {
          var osoAx = oso.radar[idx];
          if (ax.percentil !== null && ax.percentil !== undefined) {
            var cp = ptFor(idx, ax.percentil);
            var dot = svgEl("circle", { cx: cp[0].toFixed(1), cy: cp[1].toFixed(1), r: targets.length > 2 ? "3.6" : "4.2", fill: col.stroke, stroke: "#FFFFFF", "stroke-width": "1.3" });
            tooltipCtrl.bind(dot, function () {
              return {
                title: ax.eje,
                lines: [
                  cand.jugador + ": P" + fmt(ax.percentil, 1) + " (" + fmt(ax.valor_real, 2) + ")",
                  "#28 Oso: P" + fmt(osoAx.percentil, 1) + " (" + fmt(osoAx.valor_real, 2) + ")",
                  "Delta vs Oso: " + fmtDelta(ax.percentil - osoAx.percentil, 1, " pp"),
                ],
              };
            });
            svg.appendChild(dot);
          } else {
            var ndP = ptFor(idx, 12);
            var ndDot = svgEl("circle", { cx: ndP[0].toFixed(1), cy: ndP[1].toFixed(1), r: "3.3", fill: "#FFFFFF", stroke: "#94A3B8", "stroke-width": "1.4", "stroke-dasharray": "2 1" });
            tooltipCtrl.bind(ndDot, function () {
              return { title: ax.eje, lines: [cand.jugador + ": Eje no publicado", "#28 Oso: P" + fmt(osoAx.percentil, 1)] };
            });
            svg.appendChild(ndDot);
          }
        });
      });

      wrap.appendChild(svg);
      layout.appendChild(wrap);

      var axesList = el("div", "p3-radar-axes-list");
      oso.radar.forEach(function (osoAx, idx) {
        var anyOmitted = targets.some(function (cand) {
          var a = cand.radar[idx];
          return !a || a.percentil === null || a.percentil === undefined;
        });
        var item = el("div", "p3-axis-row" + (anyOmitted && targets.length === 1 ? " is-omitted" : ""));
        item.appendChild(el("span", "p3-axis-name", getAxisShort(osoAx.eje)));
        var vals = el("span", "p3-axis-vals");
        vals.appendChild(el("span", "p3-badge-oso", "Oso " + Math.round(osoAx.percentil)));
        targets.forEach(function (cand, tIdx) {
          var cAx = cand.radar[idx];
          var col = getColorForIndex(tIdx);
          if (!cAx || cAx.percentil === null || cAx.percentil === undefined) {
            vals.appendChild(el("span", "p3-badge-nd", "N/D"));
          } else {
            var b = el("span", "p3-badge-cand", "P" + Math.round(cAx.percentil));
            b.style.background = col.stroke;
            vals.appendChild(b);
          }
        });
        item.appendChild(vals);
        axesList.appendChild(item);
      });
      layout.appendChild(axesList);
      card.appendChild(layout);

      var leg = el("div", "legend-row");
      targets.forEach(function (cand, idx) {
        var it = el("span", "legend-item");
        var d = el("span", "legend-dot");
        d.style.background = getColorForIndex(idx).stroke;
        it.appendChild(d);
        it.appendChild(document.createTextNode(cand.jugador));
        leg.appendChild(it);
      });
      [
        { color: "#0B1E3B", text: "#28 Oso González" },
        { color: "#D97706", text: "Mediana Top 50 LMX" },
      ].forEach(function (l) {
        var it = el("span", "legend-item");
        var d = el("span", "legend-dot");
        d.style.background = l.color;
        it.appendChild(d);
        it.appendChild(document.createTextNode(l.text));
        leg.appendChild(it);
      });
      card.appendChild(leg);

      targets.filter(function (c) { return c.omitted_axes > 0; }).forEach(function (c) {
        card.appendChild(
          el(
            "div",
            "p3-muted-alert",
            "*En " + c.jugador + " se omiten " + c.omitted_axes + " ejes no publicados (" + c.comparable_axes + " de 8 ejes comparables en radar)."
          )
        );
      });
    } else {
      // Evolución por Torneos (Ap24 - Ap26)
      var tournamentsOrder = [
        { id: "LMX_AP24", label: "Ap24" },
        { id: "LMX_CL25", label: "Cl25" },
        { id: "LMX_AP25", label: "Ap25" },
        { id: "LMX_CL26", label: "Cl26" },
        { id: "LMX_AP26", label: "Ap26" },
      ];
      var svgEv = svgEl("svg", { viewBox: "0 0 460 250", class: "chart-svg", role: "img", "aria-label": "Evolución por torneos Ap24 a Ap26" });
      var padL = 44;
      var padR = 24;
      var padT = 22;
      var padB = 34;
      var w = 460 - padL - padR;
      var h = 250 - padT - padB;
      var minY = 20;
      var maxY = 100;

      var xAt = function (i) { return padL + (i / (tournamentsOrder.length - 1)) * w; };
      var yAt = function (val) { return padT + h - ((Math.max(minY, Math.min(maxY, val)) - minY) / (maxY - minY)) * h; };

      [25, 50, 75, 100].forEach(function (v) {
        var yy = yAt(v);
        svgEv.appendChild(svgEl("line", { x1: padL, y1: yy.toFixed(1), x2: padL + w, y2: yy.toFixed(1), stroke: "#E2E8F0", "stroke-dasharray": "3 3" }));
        var txt = svgEl("text", { x: padL - 8, y: (yy + 3.5).toFixed(1), "text-anchor": "end", fill: "#64748B", "font-size": "10", "font-weight": "700" });
        txt.textContent = String(v);
        svgEv.appendChild(txt);
      });

      tournamentsOrder.forEach(function (tr, i) {
        var t = svgEl("text", { x: xAt(i).toFixed(1), y: 250 - 10, "text-anchor": "middle", fill: "#334155", "font-size": "10.5", "font-weight": "700" });
        t.textContent = tr.label;
        svgEv.appendChild(t);
      });

      function drawSeries(playerObj, color, labelBelow, showLabels) {
        var evMap = {};
        (playerObj.evolucion_torneos || []).forEach(function (row) { evMap[row.torneo_id] = row; });
        var pts = [];
        var validRows = [];
        tournamentsOrder.forEach(function (tr, i) {
          var rec = evMap[tr.id];
          if (rec && rec.indice_ancla !== null && rec.indice_ancla !== undefined) {
            var px = xAt(i);
            var py = yAt(rec.indice_ancla);
            pts.push(px.toFixed(1) + "," + py.toFixed(1));
            validRows.push({ px: px, py: py, rec: rec, label: tr.label });
          }
        });
        if (pts.length >= 2) {
          svgEv.appendChild(svgEl("polyline", { points: pts.join(" "), fill: "none", stroke: color, "stroke-width": "2.4" }));
        }
        validRows.forEach(function (item) {
          var c = svgEl("circle", { cx: item.px.toFixed(1), cy: item.py.toFixed(1), r: "4.4", fill: color, stroke: "#FFFFFF", "stroke-width": "1.5" });
          tooltipCtrl.bind(c, function () {
            return {
              title: playerObj.jugador + " · " + item.label + " (" + item.rec.equipo + ")",
              lines: [
                "Índice Ancla: " + fmt(item.rec.indice_ancla, 1),
                "Rating FotMob: " + fmt(item.rec.rating, 2) + " · " + item.rec.pj + " PJ (" + item.rec.minutos + "')",
                "Tkl+Int/90: " + fmt(item.rec.tkl_int_90, 2) + " · Pases/90: " + fmt(item.rec.pases_precisos_90, 1),
              ],
            };
          });
          svgEv.appendChild(c);
          if (showLabels) {
            var lbl = svgEl("text", { x: item.px.toFixed(1), y: (labelBelow ? item.py + 14 : item.py - 8).toFixed(1), "text-anchor": "middle", fill: color, "font-size": "9.1", "font-weight": "800" });
            lbl.textContent = fmt(item.rec.indice_ancla, 1);
            svgEv.appendChild(lbl);
          }
        });
        return validRows.length;
      }

      drawSeries(oso, "#0B1E3B", true, true);
      var noHist = [];
      targets.forEach(function (cand, idx) {
        var col = getColorForIndex(idx);
        var cnt = drawSeries(cand, col.stroke, false, targets.length <= 2);
        if (cnt === 0) noHist.push(cand.jugador + " (" + cand.liga_origen + ")");
      });

      card.appendChild(svgEv);

      var legEv = el("div", "legend-row");
      var itOso = el("span", "legend-item");
      var dOso = el("span", "legend-dot");
      dOso.style.background = "#0B1E3B";
      itOso.appendChild(dOso);
      itOso.appendChild(document.createTextNode("#28 Oso González"));
      legEv.appendChild(itOso);
      targets.forEach(function (cand, idx) {
        var it = el("span", "legend-item");
        var d = el("span", "legend-dot");
        d.style.background = getColorForIndex(idx).stroke;
        it.appendChild(d);
        it.appendChild(document.createTextNode(cand.jugador));
        legEv.appendChild(it);
      });
      card.appendChild(legEv);

      if (noHist.length > 0) {
        card.appendChild(
          el("div", "p3-muted-alert", "Sin serie histórica Liga MX Ap24–Ap26: " + noHist.join(", ") + ".")
        );
      }
    }

    return card;
  }

  /* ------------------------------------------------------------------------
     Card 2: Ventaja Percentil (Barras Simples o Agrupadas) | Pases, Tiros y xG
     ------------------------------------------------------------------------ */
  function buildVentajaCard(p3, filteredCands, selectedCands, state, handlers, tooltipCtrl) {
    var oso = p3.oso_base;
    var targets = selectedCands.length > 0 ? selectedCands : (filteredCands[0] ? [filteredCands[0]] : []);
    var card = el("article", "viz-card");

    var header = el("div", "viz-header");
    var titleWrap = el("div");
    titleWrap.appendChild(
      el("h3", "viz-title", state.p3VentajaTab === "barras" ? "Ventaja / Déficit vs. #28 Oso (pp)" : "Pases, Tiros y Generación xG (/90)")
    );
    titleWrap.appendChild(
      el(
        "p",
        "viz-sub",
        targets.map(function (t) { return t.jugador.split(" ").slice(-1)[0]; }).join(" + ") +
          " vs. #28 Oso (" +
          (state.p3VentajaTab === "barras" ? "percentil LMX" : "métricas reales /90") +
          ")"
      )
    );
    header.appendChild(titleWrap);

    var tabs = el("div", "viz-tabs");
    [
      { id: "barras", label: "Ventaja Percentil" },
      { id: "pases_xg", label: "Pases, Tiros y xG" },
    ].forEach(function (t) {
      var b = el("button", "viz-tab" + (state.p3VentajaTab === t.id ? " is-active" : ""), t.label);
      b.type = "button";
      b.addEventListener("click", function () {
        handlers.setP3VentajaTab(t.id);
      });
      tabs.appendChild(b);
    });
    header.appendChild(tabs);
    card.appendChild(header);

    if (state.p3VentajaTab === "barras" && targets.length > 0) {
      var svgDiv = svgEl("svg", { viewBox: "0 0 460 274", class: "chart-svg", role: "img", "aria-label": "Ventaja por eje respecto al Oso" });
      var labelX = 128;
      var centerX = 278;
      var halfW = 138;
      var rowH = 30;
      var startY = 14;

      svgDiv.appendChild(svgEl("line", { x1: centerX, y1: 6, x2: centerX, y2: startY + 8 * rowH - 4, stroke: "#0B1E3B", "stroke-width": "1.6", "stroke-dasharray": "4 3" }));
      [
        { x: centerX - halfW, lbl: "-50 pp" },
        { x: centerX, lbl: "Oso (0)" },
        { x: centerX + halfW, lbl: "+50 pp" },
      ].forEach(function (tk) {
        var t = svgEl("text", { x: tk.x, y: startY + 8 * rowH + 10, "text-anchor": "middle", fill: "#64748B", "font-size": "9.5", "font-weight": "700" });
        t.textContent = tk.lbl;
        svgDiv.appendChild(t);
      });

      var isMulti = targets.length > 1;
      oso.radar.forEach(function (osoAx, idx) {
        var y = startY + idx * rowH;
        var axisLbl = svgEl("text", { x: labelX - 6, y: y + 14, "text-anchor": "end", fill: "#1E293B", "font-size": "10.5", "font-weight": "700" });
        axisLbl.textContent = getAxisShort(osoAx.eje);
        svgDiv.appendChild(axisLbl);
        svgDiv.appendChild(svgEl("rect", { x: centerX - halfW, y: y + 3, width: halfW * 2, height: 18, rx: 4, fill: "#F1F5F9" }));

        var subH = isMulti ? Math.max(4, Math.floor(16 / targets.length)) : 14;
        targets.forEach(function (cand, tIdx) {
          var col = getColorForIndex(tIdx);
          var dObj = cand.deltas_ejes[idx];
          var candAx = cand.radar[idx];
          var dv = dObj ? dObj.delta_percentil : null;
          var barTop = y + (isMulti ? 4 + tIdx * subH : 5);
          if (dv === null || dv === undefined) {
            if (!isMulti) {
              var ndTxt = svgEl("text", { x: centerX + 8, y: y + 15, fill: "#64748B", "font-size": "9.8", "font-weight": "700" });
              ndTxt.textContent = "N/D (eje omitido)";
              svgDiv.appendChild(ndTxt);
            }
          } else {
            var clamped = Math.max(-55, Math.min(55, dv));
            var barW = (Math.abs(clamped) / 55) * halfW;
            var barX = dv >= 0 ? centerX : centerX - barW;
            var fillCol = isMulti ? col.stroke : (dv >= 0 ? "#059669" : "#C8102E");
            var rect = svgEl("rect", {
              x: barX.toFixed(1),
              y: barTop.toFixed(1),
              width: Math.max(2, barW).toFixed(1),
              height: Math.max(3.5, subH - (isMulti ? 1 : 0)).toFixed(1),
              rx: 2.5,
              fill: fillCol,
            });
            tooltipCtrl.bind(rect, function () {
              return {
                title: cand.jugador + " · " + osoAx.eje,
                lines: [
                  cand.jugador + ": P" + fmt(candAx.percentil, 1) + " (" + fmt(candAx.valor_real, 2) + ")",
                  "#28 Oso: P" + fmt(osoAx.percentil, 1) + " (" + fmt(osoAx.valor_real, 2) + ")",
                  "Brecha: " + fmtDelta(dv, 1, " pp"),
                ],
              };
            });
            svgDiv.appendChild(rect);
            if (!isMulti) {
              var insideNeg = dv < 0 && Math.abs(dv) > 45;
              var insidePos = dv > 0 && Math.abs(dv) > 45;
              var txtX = insideNeg ? barX + 5 : (insidePos ? barX + barW - 5 : (dv >= 0 ? barX + barW + 4 : barX - 4));
              var txtAnchor = insideNeg ? "start" : (insidePos ? "end" : (dv >= 0 ? "start" : "end"));
              var txtFill = (insideNeg || insidePos) ? "#FFFFFF" : fillCol;
              var valTxt = svgEl("text", { x: txtX.toFixed(1), y: y + 15, "text-anchor": txtAnchor, fill: txtFill, "font-size": "10", "font-weight": "800" });
              valTxt.textContent = fmtDelta(dv, 1);
              svgDiv.appendChild(valTxt);
            }
          }
        });
      });

      card.appendChild(svgDiv);
      if (isMulti) {
        var legB = el("div", "legend-row");
        targets.forEach(function (cand, idx) {
          var it = el("span", "legend-item");
          var d = el("span", "legend-dot");
          d.style.background = getColorForIndex(idx).stroke;
          it.appendChild(d);
          it.appendChild(document.createTextNode(cand.jugador));
          legB.appendChild(it);
        });
        card.appendChild(legB);
      } else {
        card.appendChild(el("div", "viz-footer", "Verde: " + targets[0].jugador + " supera al Oso · Carmesí: ventaja actual de #28 Oso González."));
      }
    } else if (targets.length === 1) {
      // Butterfly H2H para 1 candidato
      var c1 = targets[0];
      var cExt = c1.perfil_extendido || {};
      var oExt = oso.perfil_extendido || {};
      var bfList = el("div", "butterfly-list");
      var metrics = [
        { k: "Pases Precisos / 90", a: oExt.pases_precisos_90, b: cExt.pases_precisos_90, max: 65, d: 1 },
        { k: "% Precisión Pase", a: oso.pases_cmp_pct, b: c1.pases_cmp_pct, max: 100, d: 1, sfx: "%" },
        { k: "% Pase Largo", a: oso.balones_largos_pct, b: c1.balones_largos_pct, max: 80, d: 1, sfx: "%" },
        { k: "Ocasiones Creadas / 90", a: oExt.ocasiones_creadas_90, b: cExt.ocasiones_creadas_90, max: 2.0, d: 2 },
        { k: "xA / 90", a: oExt.xa_90, b: cExt.xa_90, max: 0.20, d: 3 },
        { k: "xG / 90 (Tiros)", a: oExt.xg_90, b: cExt.xg_90, max: 0.16, d: 3 },
        { k: "xG + xA / 90", a: oExt.xg_xa_90, b: cExt.xg_xa_90, max: 0.30, d: 3 },
        { k: "Regates Exitosos / 90", a: oExt.regates_exitosos_90, b: cExt.regates_exitosos_90, max: 1.5, d: 2 },
        { k: "Recup. Últ. Tercio / 90", a: oExt.recup_ultimo_tercio_90, b: cExt.recup_ultimo_tercio_90, max: 1.0, d: 2 },
      ];
      metrics.forEach(function (m) {
        var row = el("div", "butterfly-row");
        row.appendChild(el("span", "bf-val bf-val--oso", fmt(m.a, m.d) + (m.a !== null && m.sfx ? m.sfx : "")));
        var tLeft = el("div", "bf-track bf-track--left");
        var fLeft = el("div", "bf-fill--oso");
        fLeft.style.width = m.a !== null ? Math.min(100, (m.a / m.max) * 100).toFixed(0) + "%" : "0%";
        tLeft.appendChild(fLeft);
        row.appendChild(tLeft);
        row.appendChild(el("span", "bf-center-lbl", m.k));
        var tRight = el("div", "bf-track");
        var fRight = el("div", "bf-fill--govea");
        fRight.style.width = m.b !== null && m.b !== undefined ? Math.min(100, (m.b / m.max) * 100).toFixed(0) + "%" : "0%";
        tRight.appendChild(fRight);
        row.appendChild(tRight);
        row.appendChild(el("span", "bf-val bf-val--govea", m.b !== null && m.b !== undefined ? fmt(m.b, m.d) + (m.sfx || "") : "N/D"));
        bfList.appendChild(row);
      });
      card.appendChild(bfList);
      card.appendChild(el("div", "viz-footer", "Izq (Azul Marino): #28 Oso · Der (Carmesí): " + c1.jugador + "."));
      if (!cExt.en_universo_ligamx) {
        card.appendChild(el("div", "p3-muted-alert", "Celdas N/D: " + c1.jugador + " compite en " + c1.liga_origen + " sin registro xG/xA Liga MX."));
      }
    } else if (targets.length > 1) {
      // Multi-candidate table para Pases, Tiros y xG (/90)
      var oEx = oso.perfil_extendido || {};
      var mWrap = el("div", "p3-multi-table-wrap");
      var mTbl = el("table", "compare2-table");
      var mHead = el("thead");
      var mHr = el("tr");
      mHr.appendChild(el("th", null, "Métrica (/90)"));
      mHr.appendChild(el("th", null, "#28 Oso"));
      targets.forEach(function (c, idx) {
        var col = getColorForIndex(idx);
        var th = el("th");
        th.style.color = col.stroke;
        th.textContent = c.jugador.split(" ").slice(-1)[0];
        mHr.appendChild(th);
      });
      mHead.appendChild(mHr);
      mTbl.appendChild(mHead);

      var mRows = [
        { k: "Pases Precisos / 90", get: function (p) { return (p.perfil_extendido || {}).pases_precisos_90; }, d: 1 },
        { k: "% Precisión Pase", get: function (p) { return p.pases_cmp_pct; }, d: 1, sfx: "%" },
        { k: "% Pase Largo", get: function (p) { return p.balones_largos_pct; }, d: 1, sfx: "%" },
        { k: "Ocasiones Creadas / 90", get: function (p) { return (p.perfil_extendido || {}).ocasiones_creadas_90; }, d: 2 },
        { k: "xA / 90", get: function (p) { return (p.perfil_extendido || {}).xa_90; }, d: 3 },
        { k: "xG / 90", get: function (p) { return (p.perfil_extendido || {}).xg_90; }, d: 3 },
        { k: "xG + xA / 90", get: function (p) { return (p.perfil_extendido || {}).xg_xa_90; }, d: 3 },
        { k: "Regates Exitosos / 90", get: function (p) { return (p.perfil_extendido || {}).regates_exitosos_90; }, d: 2 },
        { k: "Recup. Últ. Tercio / 90", get: function (p) { return (p.perfil_extendido || {}).recup_ultimo_tercio_90; }, d: 2 },
      ];
      var mBody = el("tbody");
      mRows.forEach(function (mr) {
        var tr = el("tr");
        tr.appendChild(el("td", null, mr.k));
        var osoV = mr.get(oso);
        var candVals = targets.map(mr.get);
        var validMax = candVals.concat([osoV]).filter(function (v) { return v !== null && v !== undefined; });
        var maxV = validMax.length ? Math.max.apply(null, validMax) : null;

        var tdO = el("td");
        var isOsoMax = osoV !== null && maxV !== null && osoV === maxV;
        tdO.appendChild(el("span", isOsoMax ? "compare2-win" : "", fmt(osoV, mr.d) + (osoV !== null && mr.sfx ? mr.sfx : "")));
        tr.appendChild(tdO);

        targets.forEach(function (c, i) {
          var v = candVals[i];
          var td = el("td");
          var isMax = v !== null && v !== undefined && maxV !== null && v === maxV;
          td.appendChild(el("span", isMax ? "compare2-win" : "", v !== null && v !== undefined ? fmt(v, mr.d) + (mr.sfx || "") : "N/D"));
          tr.appendChild(td);
        });
        mBody.appendChild(tr);
      });
      mTbl.appendChild(mBody);
      mWrap.appendChild(mTbl);
      card.appendChild(mWrap);
      if (oEx) card.appendChild(el("div", "viz-footer", "Verde: mejor registro del grupo comparado (incluye #28 Oso)."));
    }

    return card;
  }

  /* ------------------------------------------------------------------------
     Card 3: Cuadrante Físico vs Balón | Pases vs Peligro (Universo 77 MC)
     ------------------------------------------------------------------------ */
  function buildQuadrantCard(p3, filteredCands, selectedCands, state, handlers, tooltipCtrl) {
    var oso = p3.oso_base;
    var hasSel = selectedCands.length > 0;
    var card = el("article", "viz-card");

    var header = el("div", "viz-header");
    var titleWrap = el("div");
    titleWrap.appendChild(
      el("h3", "viz-title", state.p3QuadrantTab === "fisico_balon" ? "Cuadrante Físico vs. Equilibrio" : "Pases Precisos vs. Peligro (xG + xA)")
    );
    titleWrap.appendChild(
      el(
        "p",
        "viz-sub",
        state.p3QuadrantTab === "fisico_balon"
          ? "Score Trabajo Físico vs. Equilibrio Pase · Clic en cualquier punto para añadir/quitar de comparativa"
          : "Volumen de distribución /90 vs. Generación xG+xA/90 (Universo 77 MC)"
      )
    );
    header.appendChild(titleWrap);

    var tabs = el("div", "viz-tabs");
    [
      { id: "fisico_balon", label: "Físico vs Balón" },
      { id: "pases_xg", label: "Pases vs Peligro" },
    ].forEach(function (t) {
      var b = el("button", "viz-tab" + (state.p3QuadrantTab === t.id ? " is-active" : ""), t.label);
      b.type = "button";
      b.addEventListener("click", function () {
        handlers.setP3QuadrantTab(t.id);
      });
      tabs.appendChild(b);
    });
    header.appendChild(tabs);
    card.appendChild(header);

    if (state.p3QuadrantTab === "pases_xg") {
      var controls = el("div", "p3-scatter-controls");
      var lbl = el("label", "toggle-inline");
      var chk = el("input");
      chk.type = "checkbox";
      chk.checked = !!state.p3ShowUniv77;
      chk.addEventListener("change", function () {
        handlers.setP3ShowUniv77(chk.checked);
      });
      lbl.appendChild(chk);
      lbl.appendChild(document.createTextNode("Mostrar nube 77 mediocentros Liga MX"));
      controls.appendChild(lbl);
      controls.appendChild(el("span", "viz-sub", "8 relevos LMX + #28 Oso (Cantera/Exp. fuera de xG LMX)"));
      card.appendChild(controls);
    }

    var svg = svgEl("svg", { viewBox: "0 0 460 280", class: "chart-svg", role: "img", "aria-label": "Gráfico de dispersión comparativo" });
    var padL = 46;
    var padR = 20;
    var padT = 18;
    var padB = 36;
    var w = 460 - padL - padR;
    var h = 280 - padT - padB;

    if (state.p3QuadrantTab === "fisico_balon") {
      var xMin = 20;
      var xMax = 100;
      var yMin = 30;
      var yMax = 95;
      var fx = function (v) { return padL + ((v - xMin) / (xMax - xMin)) * w; };
      var fy = function (v) { return padT + h - ((v - yMin) / (yMax - yMin)) * h; };

      var ox = fx(oso.score_trabajo_fisico);
      var oy = fy(oso.score_equilibrio_pase);
      svg.appendChild(svgEl("rect", { x: ox.toFixed(1), y: padT, width: (padL + w - ox).toFixed(1), height: (oy - padT).toFixed(1), fill: "rgba(5, 150, 105, 0.06)" }));
      svg.appendChild(svgEl("line", { x1: ox.toFixed(1), y1: padT, x2: ox.toFixed(1), y2: padT + h, stroke: "#94A3B8", "stroke-dasharray": "4 3" }));
      svg.appendChild(svgEl("line", { x1: padL, y1: oy.toFixed(1), x2: padL + w, y2: oy.toFixed(1), stroke: "#94A3B8", "stroke-dasharray": "4 3" }));

      [20, 40, 60, 80, 100].forEach(function (xv) {
        var xx = fx(xv);
        svg.appendChild(svgEl("line", { x1: xx.toFixed(1), y1: padT, x2: xx.toFixed(1), y2: padT + h, stroke: "#F1F5F9" }));
        var xt = svgEl("text", { x: xx.toFixed(1), y: 280 - 12, "text-anchor": "middle", fill: "#64748B", "font-size": "9.5", "font-weight": "700" });
        xt.textContent = String(xv);
        svg.appendChild(xt);
      });
      [40, 55, 70, 85].forEach(function (yv) {
        var yy = fy(yv);
        svg.appendChild(svgEl("line", { x1: padL, y1: yy.toFixed(1), x2: padL + w, y2: yy.toFixed(1), stroke: "#F1F5F9" }));
        var yt = svgEl("text", { x: padL - 7, y: (yy + 3).toFixed(1), "text-anchor": "end", fill: "#64748B", "font-size": "9.5", "font-weight": "700" });
        yt.textContent = String(yv);
        svg.appendChild(yt);
      });

      var qLbl = svgEl("text", { x: padL + w - 4, y: padT + 13, "text-anchor": "end", fill: "#059669", "font-size": "9", "font-weight": "800" });
      qLbl.textContent = "ELITE MIXTA (SUPERIOR AL OSO)";
      svg.appendChild(qLbl);

      filteredCands.forEach(function (c) {
        var cxP = fx(c.score_trabajo_fisico);
        var cyP = fy(c.score_equilibrio_pase);
        var selCol = getSelectedColor(c.player_id, selectedCands);
        var isAct = !!selCol;
        var dimmed = hasSel && !isAct;
        var dot = svgEl("circle", {
          cx: cxP.toFixed(1),
          cy: cyP.toFixed(1),
          r: isAct ? "8.2" : "5.8",
          fill: isAct ? selCol.stroke : routeColor(c.categoria_scouting),
          "fill-opacity": dimmed ? "0.32" : "0.92",
          stroke: isAct ? "#E5B842" : "#FFFFFF",
          "stroke-width": isAct ? "2.4" : "1.4",
          "class": "p3-clickable-dot",
        });
        dot.addEventListener("click", function () {
          handlers.toggleP3CompareCandidate(c.player_id);
        });
        tooltipCtrl.bind(dot, function () {
          return {
            title: c.jugador + " · " + c.club + " (" + c.edad_label + ")",
            lines: [
              "Índice Ancla: " + fmt(c.indice_ancla, 1) + " (" + fmtDelta(c.delta_indice_ancla, 1) + " vs Oso)",
              "Físico: " + fmt(c.score_trabajo_fisico, 1) + " · Balón: " + fmt(c.score_equilibrio_pase, 1),
              isAct ? "Clic para quitar de comparativa" : "Clic para añadir a comparativa",
            ],
          };
        });
        svg.appendChild(dot);

        if (isAct || !hasSel) {
          var tx = svgEl("text", {
            x: cxP.toFixed(1),
            y: (cyP - 10).toFixed(1),
            "text-anchor": "middle",
            fill: isAct ? selCol.stroke : "#334155",
            "font-size": isAct ? "10" : "8.6",
            "font-weight": isAct ? "800" : "700",
            "fill-opacity": dimmed ? "0.35" : "0.95",
          });
          tx.textContent = c.jugador.split(" ").slice(-1)[0];
          svg.appendChild(tx);
        }
      });

      var osoDot = svgEl("circle", { cx: ox.toFixed(1), cy: oy.toFixed(1), r: "7.5", fill: "#0B1E3B", stroke: "#E5B842", "stroke-width": "2.4" });
      tooltipCtrl.bind(osoDot, function () {
        return { title: "#28 Oso González · Chivas", lines: ["Ancla: " + fmt(oso.indice_ancla, 1), "Físico: " + fmt(oso.score_trabajo_fisico, 1) + " · Balón: " + fmt(oso.score_equilibrio_pase, 1)] };
      });
      svg.appendChild(osoDot);
      var osoLbl = svgEl("text", { x: (ox + 9).toFixed(1), y: (oy + 12).toFixed(1), fill: "#0B1E3B", "font-size": "9.5", "font-weight": "800" });
      osoLbl.textContent = "#28 Oso";
      svg.appendChild(osoLbl);
    } else {
      var pMin = 10;
      var pMax = 72;
      var gMin = 0;
      var gMax = 0.42;
      var pxFn = function (v) { return padL + ((Math.max(pMin, Math.min(pMax, v)) - pMin) / (pMax - pMin)) * w; };
      var pyFn = function (v) { return padT + h - ((Math.max(gMin, Math.min(gMax, v)) - gMin) / (gMax - gMin)) * h; };

      [15, 30, 45, 60].forEach(function (xv) {
        var xx = pxFn(xv);
        svg.appendChild(svgEl("line", { x1: xx.toFixed(1), y1: padT, x2: xx.toFixed(1), y2: padT + h, stroke: "#F1F5F9" }));
        var xt = svgEl("text", { x: xx.toFixed(1), y: 280 - 12, "text-anchor": "middle", fill: "#64748B", "font-size": "9.5", "font-weight": "700" });
        xt.textContent = xv + " Pas/90";
        svg.appendChild(xt);
      });
      [0.1, 0.2, 0.3, 0.4].forEach(function (yv) {
        var yy = pyFn(yv);
        svg.appendChild(svgEl("line", { x1: padL, y1: yy.toFixed(1), x2: padL + w, y2: yy.toFixed(1), stroke: "#F1F5F9" }));
        var yt = svgEl("text", { x: padL - 7, y: (yy + 3).toFixed(1), "text-anchor": "end", fill: "#64748B", "font-size": "9.5", "font-weight": "700" });
        yt.textContent = yv.toFixed(2);
        svg.appendChild(yt);
      });

      if (state.p3ShowUniv77) {
        (p3.universo_ligamx_77 || []).forEach(function (u) {
          if (u.es_oso || u.en_shortlist || u.pases_precisos_90 === null || u.xg_xa_90 === null) return;
          var uDot = svgEl("circle", { cx: pxFn(u.pases_precisos_90).toFixed(1), cy: pyFn(u.xg_xa_90).toFixed(1), r: "3.1", fill: "#94A3B8", "fill-opacity": "0.42" });
          tooltipCtrl.bind(uDot, function () {
            return { title: u.jugador + " · " + u.club, lines: ["Universo LMX (#" + u.ranking_ancla + " Ancla: " + fmt(u.indice_ancla, 1) + ")", "Pases/90: " + fmt(u.pases_precisos_90, 1) + " · xG+xA/90: " + fmt(u.xg_xa_90, 3)] };
          });
          svg.appendChild(uDot);
        });
      }

      filteredCands.forEach(function (c) {
        var ce = c.perfil_extendido || {};
        if (!ce.en_universo_ligamx || ce.pases_precisos_90 === null || ce.xg_xa_90 === null) return;
        var xx = pxFn(ce.pases_precisos_90);
        var yy = pyFn(ce.xg_xa_90);
        var selCol = getSelectedColor(c.player_id, selectedCands);
        var isAct = !!selCol;
        var dot = svgEl("circle", {
          cx: xx.toFixed(1),
          cy: yy.toFixed(1),
          r: isAct ? "8.2" : "5.8",
          fill: isAct ? selCol.stroke : routeColor(c.categoria_scouting),
          "fill-opacity": hasSel && !isAct ? "0.35" : "0.92",
          stroke: isAct ? "#E5B842" : "#FFFFFF",
          "stroke-width": isAct ? "2.4" : "1.4",
          "class": "p3-clickable-dot",
        });
        dot.addEventListener("click", function () {
          handlers.toggleP3CompareCandidate(c.player_id);
        });
        tooltipCtrl.bind(dot, function () {
          return { title: c.jugador + " · " + c.club, lines: ["Pases/90: " + fmt(ce.pases_precisos_90, 1), "xG+xA/90: " + fmt(ce.xg_xa_90, 3), isAct ? "Clic para quitar" : "Clic para comparar"] };
        });
        svg.appendChild(dot);

        if (isAct || !hasSel) {
          var tx = svgEl("text", { x: xx.toFixed(1), y: (yy - 9).toFixed(1), "text-anchor": "middle", fill: isAct ? selCol.stroke : "#334155", "font-size": isAct ? "9.8" : "8.6", "font-weight": "700" });
          tx.textContent = c.jugador.split(" ").slice(-1)[0];
          svg.appendChild(tx);
        }
      });

      var oExt = oso.perfil_extendido || {};
      var oDot2 = svgEl("circle", { cx: pxFn(oExt.pases_precisos_90).toFixed(1), cy: pyFn(oExt.xg_xa_90).toFixed(1), r: "7.5", fill: "#0B1E3B", stroke: "#E5B842", "stroke-width": "2.4" });
      tooltipCtrl.bind(oDot2, function () {
        return { title: "#28 Oso González (Chivas)", lines: ["Pases/90: " + fmt(oExt.pases_precisos_90, 1), "xG+xA/90: " + fmt(oExt.xg_xa_90, 3)] };
      });
      svg.appendChild(oDot2);
      var oLbl2 = svgEl("text", { x: (pxFn(oExt.pases_precisos_90) - 7).toFixed(1), y: (pyFn(oExt.xg_xa_90) - 10).toFixed(1), "text-anchor": "end", fill: "#0B1E3B", "font-size": "9.5", "font-weight": "800" });
      oLbl2.textContent = "#28 Oso";
      svg.appendChild(oLbl2);
    }

    card.appendChild(svg);

    var leg = el("div", "legend-row");
    [
      { color: "#0B1E3B", text: "#28 Oso" },
      { color: "#1D4ED8", text: "Sub-23 Liga MX" },
      { color: "#D97706", text: "Cantera / Expansión" },
      { color: "#059669", text: "Edad Pico LMX" },
    ].forEach(function (l) {
      var it = el("span", "legend-item");
      var d = el("span", "legend-dot");
      d.style.background = l.color;
      it.appendChild(d);
      it.appendChild(document.createTextNode(l.text));
      leg.appendChild(it);
    });
    card.appendChild(leg);
    return card;
  }

  /* ------------------------------------------------------------------------
     Card 4: Shortlist Ejecutivo (con botón Pin +/✓) | Comparar 2-4 Relevos
     ------------------------------------------------------------------------ */
  function buildShortlistCard(p3, filteredCands, selectedCands, state, handlers) {
    var oso = p3.oso_base;
    var card = el("article", "viz-card");

    var header = el("div", "viz-header");
    var titleWrap = el("div");
    titleWrap.appendChild(
      el("h3", "viz-title", state.p3TableTab === "shortlist" ? "Shortlist Ejecutivo · 11 Relevos" : "Comparador H2H Multi-Relevo")
    );
    titleWrap.appendChild(
      el(
        "p",
        "viz-sub",
        state.p3TableTab === "shortlist"
          ? "Clic en fila para enfocar · Botón + añade hasta 4 candidatos a comparar"
          : "Cruce directo entre #28 Oso y hasta 4 candidatos simultáneamente"
      )
    );
    header.appendChild(titleWrap);

    var tabs = el("div", "viz-tabs");
    [
      { id: "shortlist", label: "Shortlist FM" },
      { id: "compare2", label: "Comparar (" + Math.max(2, selectedCands.length) + ")" },
    ].forEach(function (t) {
      var b = el("button", "viz-tab" + (state.p3TableTab === t.id ? " is-active" : ""), t.label);
      b.type = "button";
      b.addEventListener("click", function () {
        handlers.setP3TableTab(t.id);
      });
      tabs.appendChild(b);
    });
    header.appendChild(tabs);
    card.appendChild(header);

    if (state.p3TableTab === "shortlist") {
      var sorted = filteredCands.slice().sort(function (a, b) {
        var col = state.p3SortCol || "indice_ancla";
        var va = a[col];
        var vb = b[col];
        if (typeof va === "string") {
          var cmp = va.localeCompare(vb || "");
          return state.p3SortDir === "asc" ? cmp : -cmp;
        }
        var na = va === null || va === undefined ? -9999 : Number(va);
        var nb = vb === null || vb === undefined ? -9999 : Number(vb);
        return state.p3SortDir === "asc" ? na - nb : nb - na;
      });

      var wrap = el("div", "p2-table-wrap");
      var tbl = el("table", "p2-table p3-shortlist-table");
      var thead = el("thead");
      var hr = el("tr");
      hr.appendChild(el("th", null, "Cmp"));
      var cols = [
        { k: "jugador", label: "Candidato / Club" },
        { k: "edad", label: "Edad" },
        { k: "categoria_scouting", label: "Ruta" },
        { k: "indice_ancla", label: "Ancla" },
        { k: "score_trabajo_fisico", label: "Fís." },
        { k: "score_equilibrio_pase", label: "Bal." },
        { k: "balones_largos_pct", label: "% Lrg" },
        { k: "similitud_oso_pct", label: "Simil." },
      ];
      cols.forEach(function (col) {
        var isSorted = state.p3SortCol === col.k;
        var th = el("th", "is-sortable" + (isSorted ? " is-sorted" : ""));
        th.textContent = col.label + (isSorted ? (state.p3SortDir === "asc" ? " ▲" : " ▼") : "");
        th.addEventListener("click", function () {
          handlers.setP3Sort(col.k);
        });
        hr.appendChild(th);
      });
      thead.appendChild(hr);
      tbl.appendChild(thead);

      var tbody = el("tbody");
      var oTr = el("tr", "is-oso-ref");
      oTr.appendChild(el("td", null, "REF"));
      var oCell = el("td");
      var oWrap = el("div", "p3-player-cell");
      var oAv = el("img", "p3-tbl-avatar");
      oAv.src = "assets/players/oso_panel1.png";
      oAv.alt = oso.jugador;
      oWrap.appendChild(oAv);
      oWrap.appendChild(makeClubLogo(oso.team_id, oso.club));
      var oMeta = el("div", "p3-tbl-meta");
      oMeta.appendChild(el("span", "p3-tbl-name", "#28 " + oso.jugador));
      oMeta.appendChild(el("span", "p3-tbl-sub", oso.club + " · Base"));
      oWrap.appendChild(oMeta);
      oCell.appendChild(oWrap);
      oTr.appendChild(oCell);
      oTr.appendChild(el("td", null, oso.edad));
      oTr.appendChild(el("td", null, "Base"));
      oTr.appendChild(el("td", null, fmt(oso.indice_ancla, 1)));
      oTr.appendChild(el("td", null, fmt(oso.score_trabajo_fisico, 1)));
      oTr.appendChild(el("td", null, fmt(oso.score_equilibrio_pase, 1)));
      oTr.appendChild(el("td", null, fmt(oso.balones_largos_pct, 1) + "%"));
      oTr.appendChild(el("td", null, "100%"));
      tbody.appendChild(oTr);

      sorted.forEach(function (c) {
        var selCol = getSelectedColor(c.player_id, selectedCands);
        var isSel = !!selCol;
        var tr = el("tr", isSel ? "is-selected" : "");
        if (selCol) tr.style.boxShadow = "inset 3px 0 0 " + selCol.stroke;

        var tdPin = el("td");
        var pinBtn = el("button", "p3-pin-btn" + (isSel ? " is-pinned" : ""), isSel ? "✓" : "+");
        pinBtn.type = "button";
        pinBtn.setAttribute("aria-label", (isSel ? "Quitar " : "Añadir ") + c.jugador + " a comparativa");
        if (selCol) pinBtn.style.background = selCol.stroke;
        pinBtn.addEventListener("click", function (ev) {
          ev.stopPropagation();
          handlers.toggleP3CompareCandidate(c.player_id);
        });
        tdPin.appendChild(pinBtn);
        tr.appendChild(tdPin);

        tr.addEventListener("click", function () {
          if (selectedCands.length <= 1) {
            var alreadyOnly = selectedCands.length === 1 && selectedCands[0].player_id === c.player_id;
            handlers.setP3SingleCandidate(alreadyOnly ? "ALL" : c.player_id);
          } else {
            handlers.toggleP3CompareCandidate(c.player_id);
          }
        });

        var c1 = el("td");
        var pw = el("div", "p3-player-cell");
        var av = el("img", "p3-tbl-avatar");
        av.src = c.foto_local;
        av.alt = c.jugador;
        pw.appendChild(av);
        pw.appendChild(makeClubLogo(c.team_id, c.club));
        var meta = el("div", "p3-tbl-meta");
        meta.appendChild(el("span", "p3-tbl-name", c.jugador));
        meta.appendChild(el("span", "p3-tbl-sub", c.club + " · " + c.ranking_ancla_ref));
        pw.appendChild(meta);
        c1.appendChild(pw);
        tr.appendChild(c1);

        tr.appendChild(el("td", null, c.edad));
        var cRoute = el("td");
        cRoute.appendChild(el("span", routeChipClass(c.categoria_scouting), shortRutaLabel(c.categoria_scouting)));
        tr.appendChild(cRoute);
        tr.appendChild(el("td", null, fmt(c.indice_ancla, 1)));
        tr.appendChild(el("td", null, fmt(c.score_trabajo_fisico, 1)));
        tr.appendChild(el("td", null, fmt(c.score_equilibrio_pase, 1)));
        tr.appendChild(el("td", null, fmt(c.balones_largos_pct, 1) + "%"));
        tr.appendChild(el("td", null, fmt(c.similitud_oso_pct, 1) + "%"));
        tbody.appendChild(tr);
      });
      tbl.appendChild(tbody);
      wrap.appendChild(tbl);
      card.appendChild(wrap);
    } else {
      // Comparador Multi-Relevo (Oso + 2 a 4 Candidatos)
      var allCands = p3.candidatos || [];
      var compList = selectedCands.slice();
      if (compList.length < 2) {
        allCands.forEach(function (c) {
          if (compList.length < 2 && !compList.some(function (x) { return x.player_id === c.player_id; })) {
            compList.push(c);
          }
        });
      }

      var bar = el("div", "p3-compare-toolbar");
      bar.appendChild(el("span", "viz-sub", "Mostrando #28 Oso + " + compList.length + " candidatos (máx. 4)"));
      if (compList.length < 4) {
        var avail = allCands.filter(function (c) {
          return !compList.some(function (x) { return x.player_id === c.player_id; });
        });
        if (avail.length > 0) {
          var selAdd = el("select", "p3-add-select");
          var opt0 = el("option", null, "+ Sumar otro relevo a la tabla...");
          opt0.value = "";
          opt0.selected = true;
          selAdd.appendChild(opt0);
          avail.forEach(function (c) {
            var op = el("option", null, c.jugador + " · " + c.club + " (" + fmt(c.indice_ancla, 1) + ")");
            op.value = c.player_id;
            selAdd.appendChild(op);
          });
          selAdd.addEventListener("change", function () {
            if (selAdd.value) {
              if (selectedCands.length === 0) {
                compList.forEach(function (baseC) { handlers.toggleP3CompareCandidate(baseC.player_id); });
              }
              handlers.toggleP3CompareCandidate(selAdd.value);
            }
          });
          bar.appendChild(selAdd);
        }
      }
      card.appendChild(bar);

      var mWrap = el("div", "p3-multi-table-wrap");
      var cmpTbl = el("table", "compare2-table");
      var th = el("thead");
      var thr = el("tr");
      thr.appendChild(el("th", null, "Métrica"));
      thr.appendChild(el("th", null, "#28 Oso (" + oso.edad + ")"));
      compList.forEach(function (c, idx) {
        var col = getColorForIndex(idx);
        var cTh = el("th");
        cTh.style.color = col.stroke;
        cTh.appendChild(document.createTextNode(c.jugador + " (" + c.edad + ")"));
        if (selectedCands.some(function (sc) { return sc.player_id === c.player_id; })) {
          var rmB = el("button", "p3-th-remove", "×");
          rmB.type = "button";
          rmB.addEventListener("click", function () {
            handlers.removeP3Candidate(c.player_id);
          });
          cTh.appendChild(rmB);
        }
        thr.appendChild(cTh);
      });
      th.appendChild(thr);
      cmpTbl.appendChild(th);

      var rows = [
        { k: "Índice Ancla (/100)", get: function (p) { return p.indice_ancla; }, d: 1 },
        { k: "Trabajo Físico", get: function (p) { return p.score_trabajo_fisico; }, d: 1 },
        { k: "Equilibrio Pase", get: function (p) { return p.score_equilibrio_pase; }, d: 1 },
        { k: "Tkl + Int / 90", get: function (p) { return p.tkl_plus_int_90; }, d: 2 },
        { k: "Acc. Defensivas / 90", get: function (p) { return p.acc_def_90; }, d: 2 },
        { k: "Pases Precisos / 90", get: function (p) { return (p.perfil_extendido || {}).pases_precisos_90; }, d: 1 },
        { k: "% Pase Largo", get: function (p) { return p.balones_largos_pct; }, d: 1, sfx: "%" },
        { k: "Ocasiones / 90", get: function (p) { return (p.perfil_extendido || {}).ocasiones_creadas_90; }, d: 2 },
        { k: "xG + xA / 90", get: function (p) { return (p.perfil_extendido || {}).xg_xa_90; }, d: 3 },
        { k: "Rating FotMob", get: function (p) { return p.rating; }, d: 2 },
        { k: "Similitud Oso %", get: function (p) { return p.similitud_oso_pct !== undefined ? p.similitud_oso_pct : 100.0; }, d: 1, sfx: "%", skipOsoWin: true },
      ];
      var tb = el("tbody");
      rows.forEach(function (r) {
        var tr = el("tr");
        tr.appendChild(el("td", null, r.k));
        var osoVal = r.get(oso);
        var candVals = compList.map(r.get);
        var pool = (r.skipOsoWin ? candVals : candVals.concat([osoVal])).filter(function (v) {
          return v !== null && v !== undefined;
        });
        var maxV = pool.length ? Math.max.apply(null, pool) : null;

        var tdO = el("td");
        var osoWins = !r.skipOsoWin && osoVal !== null && maxV !== null && osoVal === maxV;
        tdO.appendChild(el("span", osoWins ? "compare2-win" : "", fmt(osoVal, r.d) + (osoVal !== null && r.sfx ? r.sfx : "")));
        tr.appendChild(tdO);

        compList.forEach(function (c, i) {
          var v = candVals[i];
          var td = el("td");
          var wins = v !== null && v !== undefined && maxV !== null && v === maxV;
          td.appendChild(el("span", wins ? "compare2-win" : "", v !== null && v !== undefined ? fmt(v, r.d) + (r.sfx || "") : "N/D"));
          tr.appendChild(td);
        });
        tb.appendChild(tr);
      });
      cmpTbl.appendChild(tb);
      mWrap.appendChild(cmpTbl);
      card.appendChild(mWrap);
    }

    return card;
  }

  /* ------------------------------------------------------------------------
     Card 5: Mapa de Calor Comparativo · Matriz de Percentiles (11 Métricas)
     ------------------------------------------------------------------------ */
  function buildHeatmapMatrixCard(p3, filteredCands, selectedCands, state, handlers, tooltipCtrl) {
    var oso = p3.oso_base;
    var card = el("article", "viz-card p3-heatmap-card");

    var header = el("div", "viz-header");
    var titleWrap = el("div");
    titleWrap.appendChild(el("h3", "viz-title", "Mapa de Calor Comparativo · Matriz de Percentiles (11 Métricas)"));
    titleWrap.appendChild(
      el("p", "viz-sub", "Percentiles 0–100 respecto al universo Liga MX · #28 Oso anclado arriba · Clic para añadir o quitar de comparativa")
    );
    header.appendChild(titleWrap);

    var sortGroup = el("div", "filter-group");
    if (selectedCands.length > 0) {
      var onlyChip = el("button", "filter-chip" + (state.p3HeatmapOnlySelected ? " is-active" : ""), "Solo comparados (" + selectedCands.length + ")");
      onlyChip.type = "button";
      onlyChip.addEventListener("click", function () {
        handlers.setP3HeatmapOnlySelected(!state.p3HeatmapOnlySelected);
      });
      sortGroup.appendChild(onlyChip);
    }
    [
      { id: "indice_ancla", label: "Orden: Índice Ancla" },
      { id: "similitud_oso_pct", label: "Orden: Similitud" },
      { id: "edad", label: "Orden: Más Joven" },
    ].forEach(function (opt) {
      var chip = el("button", "filter-chip" + (state.p3HeatmapSort === opt.id ? " is-active" : ""), opt.label);
      chip.type = "button";
      chip.addEventListener("click", function () {
        handlers.setP3HeatmapSort(opt.id);
      });
      sortGroup.appendChild(chip);
    });
    header.appendChild(sortGroup);
    card.appendChild(header);

    var metrics = [
      { k: "pct_entradas_90", label: "Ent/90" },
      { k: "pct_intercepciones_90", label: "Int/90" },
      { k: "pct_acc_def_90", label: "AccDef" },
      { k: "pct_recuperaciones_90", label: "Rec/90" },
      { k: "pct_pases_precisos_90", label: "Pas/90" },
      { k: "pct_precision_pase", label: "%Pas" },
      { k: "pct_pase_largo", label: "%Largo" },
      { k: "pct_ocasiones_creadas_90", label: "Ocas." },
      { k: "pct_xa_90", label: "xA/90" },
      { k: "pct_regates_90", label: "Reg/90" },
      { k: "pct_recup_ultimo_tercio_90", label: "Rec.UT" },
    ];

    var rowsPool =
      state.p3HeatmapOnlySelected && selectedCands.length > 0 ? selectedCands : filteredCands;
    var sorted = rowsPool.slice().sort(function (a, b) {
      if (state.p3HeatmapSort === "edad") return (a.edad || 99) - (b.edad || 99);
      if (state.p3HeatmapSort === "similitud_oso_pct") return (b.similitud_oso_pct || 0) - (a.similitud_oso_pct || 0);
      return (b.indice_ancla || 0) - (a.indice_ancla || 0);
    });

    var wrap = el("div", "heatmap-matrix-wrap");
    var tbl = el("table", "heatmap-matrix-table");
    var thead = el("thead");
    var hr = el("tr");
    hr.appendChild(el("th", null, "Jugador · Club"));
    hr.appendChild(el("th", null, "Ancla"));
    metrics.forEach(function (m) {
      hr.appendChild(el("th", null, m.label));
    });
    thead.appendChild(hr);
    tbl.appendChild(thead);

    var tbody = el("tbody");

    function appendMatrixRow(playerObj, isOso) {
      var ext = playerObj.perfil_extendido || {};
      var selCol = !isOso ? getSelectedColor(playerObj.player_id, selectedCands) : null;
      var isSel = !!selCol;
      var tr = el("tr", (isOso ? "is-oso-ref " : "") + (isSel ? "is-selected" : ""));
      if (selCol) tr.style.boxShadow = "inset 4px 0 0 " + selCol.stroke;
      if (!isOso) {
        tr.addEventListener("click", function () {
          handlers.toggleP3CompareCandidate(playerObj.player_id);
        });
      }

      var c0 = el("td");
      var pw = el("div", "p3-player-cell");
      var av = el("img", "p3-tbl-avatar");
      av.src = isOso ? "assets/players/oso_panel1.png" : playerObj.foto_local;
      av.alt = playerObj.jugador;
      pw.appendChild(av);
      pw.appendChild(makeClubLogo(playerObj.team_id, playerObj.club));
      var meta = el("div", "p3-tbl-meta");
      meta.appendChild(el("span", "p3-tbl-name", isOso ? "#28 " + playerObj.jugador + " (REF)" : playerObj.jugador));
      meta.appendChild(el("span", "p3-tbl-sub", playerObj.club + " · " + playerObj.edad_label));
      pw.appendChild(meta);
      c0.appendChild(pw);
      tr.appendChild(c0);

      tr.appendChild(el("td", null, fmt(playerObj.indice_ancla, 1)));

      metrics.forEach(function (m) {
        var val = ext[m.k];
        var td = el("td");
        var span = el("span", heatmapTierClass(val), val !== null && val !== undefined ? "P" + Math.round(val) : "N/D");
        tooltipCtrl.bind(span, function () {
          return {
            title: playerObj.jugador + " · " + m.label,
            lines: [
              val !== null && val !== undefined ? "Percentil Liga MX: P" + fmt(val, 1) : "Dato no publicado para este perfil / liga",
              isOso ? "Referencia Chivas" : "Índice Ancla: " + fmt(playerObj.indice_ancla, 1) + " · Similitud: " + fmt(playerObj.similitud_oso_pct, 1) + "%",
            ],
          };
        });
        td.appendChild(span);
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    }

    appendMatrixRow(oso, true);
    sorted.forEach(function (c) {
      appendMatrixRow(c, false);
    });
    tbl.appendChild(tbody);
    wrap.appendChild(tbl);
    card.appendChild(wrap);

    var leg = el("div", "legend-row");
    [
      { color: "#065F46", text: "P80–100 Élite" },
      { color: "#34D399", text: "P60–79 Alto" },
      { color: "#FBBF24", text: "P40–59 Medio" },
      { color: "#FB923C", text: "P20–39 Bajo" },
      { color: "#F87171", text: "P0–19 Déficit" },
      { color: "#CBD5E1", text: "N/D No publicado" },
    ].forEach(function (l) {
      var it = el("span", "legend-item");
      var d = el("span", "legend-dot");
      d.style.background = l.color;
      it.appendChild(d);
      it.appendChild(document.createTextNode(l.text));
      leg.appendChild(it);
    });
    card.appendChild(leg);
    return card;
  }

  /* ------------------------------------------------------------------------
     Entry Point
     ------------------------------------------------------------------------ */
  function render(rootEl, sidebarEl, payload, state, handlers, tooltipCtrl) {
    var p3 = payload.panel3_relevos;
    if (!p3) {
      rootEl.textContent = "Error: panel3_relevos no disponible en payload.";
      return;
    }

    var allCands = p3.candidatos || [];
    var filteredCands =
      state.p3Ruta && state.p3Ruta !== "ALL"
        ? allCands.filter(function (c) {
            return c.categoria_scouting === state.p3Ruta;
          })
        : allCands;
    if (!filteredCands.length) filteredCands = allCands;

    var selectedCands = [];
    (state.p3SelectedIds || []).forEach(function (pid) {
      var found = filteredCands.find(function (c) {
        return c.player_id === pid;
      });
      if (found) selectedCands.push(found);
    });

    renderSidebar(sidebarEl, p3, filteredCands, selectedCands, state, handlers, tooltipCtrl);

    rootEl.replaceChildren();
    rootEl.appendChild(buildContextBar(filteredCands, selectedCands, state, handlers));
    rootEl.appendChild(buildKpiRow(p3, filteredCands, selectedCands));

    var row2 = el("section", "viz-grid-2");
    row2.appendChild(buildRadarCard(p3, filteredCands, selectedCands, state, handlers, tooltipCtrl));
    row2.appendChild(buildVentajaCard(p3, filteredCands, selectedCands, state, handlers, tooltipCtrl));
    rootEl.appendChild(row2);

    var row3 = el("section", "p3-viz-row-mid");
    row3.appendChild(buildQuadrantCard(p3, filteredCands, selectedCands, state, handlers, tooltipCtrl));
    row3.appendChild(buildShortlistCard(p3, filteredCands, selectedCands, state, handlers));
    rootEl.appendChild(row3);

    rootEl.appendChild(buildHeatmapMatrixCard(p3, filteredCands, selectedCands, state, handlers, tooltipCtrl));
  }

  window.Panel3Module = { render: render };
})();
