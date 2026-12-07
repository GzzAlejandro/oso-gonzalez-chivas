(function () {
  "use strict";

  var payload = window.OSO_DOSSIER_PAYLOAD;
  if (!payload) {
    var rootErr = document.getElementById("panel-root");
    if (rootErr) {
      rootErr.textContent = "Error cargando el payload local de datos. Verifica data/dossier_oso_payload.js.";
    }
    return;
  }

  var state = {
    activePanel: 1,
    scope: payload.panel1_oso.default_scope || "Era Milito",
    pitchMode: "zones",
    radarMode: "radar",
    showElite: true,
    selectedMatchId: null,
    formFilter: "ALL",
    formOffset: null,
    p2FormFilter: "ALL",
    p2PartnerFilter: "ALL",
    p2SelectedMatchId: null,
    p2ParejaMode: "ppp",
    p2SelectedPareja: null,
    p2MinSamples: true,
    p2DuplasMode: "scatter",
    p2DuplasSort: "indice_ancla",
    p2SelectedClub: null,
    p2PosMode: "pitch",
    p2PosFilter: "CORE",
    p2SelectedPlayer: null,
    p2CompareMetric: "pases_cmp_90",
    p2ShotView: "map",
    p2ShotFilter: "ALL",
    p2ShotSituation: "ALL",
    p2OnlyZ14: false,
    p2OnlyGoals: false,
    p2SelectedShotId: null,
    p3Ruta: "ALL",
    p3SelectedIds: [],
    p3SidebarFocusIdx: 0,
    p3HeatmapOnlySelected: false,
    p3RadarTab: "radar",
    p3VentajaTab: "barras",
    p3QuadrantTab: "fisico_balon",
    p3ShowUniv77: true,
    p3TableTab: "shortlist",
    p3SortCol: "indice_ancla",
    p3SortDir: "desc",
    p3HeatmapSort: "indice_ancla",
  };

  // Tooltip con hover-intent (design-spells): 140ms inicial, 0ms al recorrer nodos hermanos
  var tooltipEl = document.getElementById("chart-tooltip");
  var hoverTimer = null;
  var closeWarmUntil = 0;

  function showTooltip(ev, data) {
    tooltipEl.replaceChildren();
    var strong = document.createElement("strong");
    strong.textContent = data.title;
    tooltipEl.appendChild(strong);
    (data.lines || []).forEach(function (line) {
      var div = document.createElement("div");
      div.textContent = line;
      tooltipEl.appendChild(div);
    });

    var x = ev && ev.clientX ? ev.clientX + 14 : 24;
    var y = ev && ev.clientY ? ev.clientY + 14 : 24;
    tooltipEl.style.left = Math.min(window.innerWidth - 255, Math.max(8, x)) + "px";
    tooltipEl.style.top = Math.min(window.innerHeight - 95, Math.max(8, y)) + "px";
    tooltipEl.setAttribute("aria-hidden", "false");
    tooltipEl.classList.add("is-visible");
  }

  function hideTooltip() {
    if (hoverTimer) {
      clearTimeout(hoverTimer);
      hoverTimer = null;
    }
    if (tooltipEl.classList.contains("is-visible")) {
      closeWarmUntil = Date.now() + 240;
    }
    tooltipEl.classList.remove("is-visible");
    tooltipEl.setAttribute("aria-hidden", "true");
  }

  var tooltipCtrl = {
    bind: function (node, getter) {
      node.addEventListener("mouseenter", function (ev) {
        if (hoverTimer) clearTimeout(hoverTimer);
        var delay = Date.now() < closeWarmUntil || tooltipEl.classList.contains("is-visible") ? 0 : 140;
        hoverTimer = setTimeout(function () {
          showTooltip(ev, getter());
        }, delay);
      });
      node.addEventListener("mousemove", function (ev) {
        if (tooltipEl.classList.contains("is-visible")) {
          tooltipEl.style.left = Math.min(window.innerWidth - 255, Math.max(8, ev.clientX + 14)) + "px";
          tooltipEl.style.top = Math.min(window.innerHeight - 95, Math.max(8, ev.clientY + 14)) + "px";
        }
      });
      node.addEventListener("mouseleave", hideTooltip);
      node.addEventListener("focus", function () {
        var rect = node.getBoundingClientRect();
        showTooltip({ clientX: rect.left + rect.width / 2, clientY: rect.top }, getter());
      });
      node.addEventListener("blur", hideTooltip);
    },
  };

  var eraControls = document.getElementById("era-controls");
  var torneoSelect = document.getElementById("torneo-select");
  var bannerTitleEl = document.getElementById("banner-title");
  var bannerSubtitleEl = document.getElementById("banner-subtitle");
  var tabButtons = Array.prototype.slice.call(document.querySelectorAll(".panel-tab"));
  var sidebarEl = document.getElementById("sidebar");
  var rootEl = document.getElementById("panel-root");

  function getFilteredP3Candidates(ruta) {
    var p3 = payload.panel3_relevos || {};
    var cands = p3.candidatos || [];
    if (!ruta || ruta === "ALL") return cands;
    return cands.filter(function (c) {
      return c.categoria_scouting === ruta;
    });
  }

  function buildBannerControls() {
    eraControls.replaceChildren();
    if (state.activePanel === 3 && payload.panel3_relevos) {
      if (bannerTitleEl) {
        bannerTitleEl.textContent = "BENCHMARKING LIGA MX Y PLAN DE SUCESIÓN";
      }
      if (bannerSubtitleEl) {
        bannerSubtitleEl.textContent = "Scouting Comparativo vs. Mercado Nacional y Cantera";
      }
      torneoSelect.style.display = "none";

      var rutaSelect = document.createElement("select");
      rutaSelect.id = "p3-ruta-select";
      rutaSelect.className = "torneo-select p3-banner-select";
      rutaSelect.setAttribute("aria-label", "Filtrar por ruta de mercado");

      var optRutaAll = document.createElement("option");
      optRutaAll.value = "ALL";
      optRutaAll.textContent = "Ruta de Mercado (Todas)";
      if (state.p3Ruta === "ALL") optRutaAll.selected = true;
      rutaSelect.appendChild(optRutaAll);

      (payload.panel3_relevos.rutas_mercado || []).forEach(function (ruta) {
        var optR = document.createElement("option");
        optR.value = ruta;
        optR.textContent = ruta;
        if (state.p3Ruta === ruta) optR.selected = true;
        rutaSelect.appendChild(optR);
      });

      rutaSelect.addEventListener("change", function () {
        state.p3Ruta = rutaSelect.value || "ALL";
        var filtered = getFilteredP3Candidates(state.p3Ruta);
        var allowed = {};
        filtered.forEach(function (c) {
          allowed[c.player_id] = true;
        });
        state.p3SelectedIds = state.p3SelectedIds.filter(function (pid) {
          return !!allowed[pid];
        });
        state.p3SidebarFocusIdx = 0;
        renderAll();
      });
      eraControls.appendChild(rutaSelect);

      var candSelect = document.createElement("select");
      candSelect.id = "p3-cand-select";
      candSelect.className = "torneo-select p3-banner-select";
      candSelect.setAttribute("aria-label", "Seleccionar candidato a relevo");

      var filteredCands = getFilteredP3Candidates(state.p3Ruta);
      var singlePid = state.p3SelectedIds.length === 1 ? state.p3SelectedIds[0] : "";
      var optCandAll = document.createElement("option");
      optCandAll.value = "ALL";
      optCandAll.textContent =
        state.p3SelectedIds.length > 1
          ? "Comparativa (" + state.p3SelectedIds.length + " Relevos activos)"
          : "Candidato (" + filteredCands.length + " Relevos · Vista General)";
      if (state.p3SelectedIds.length === 0) optCandAll.selected = true;
      candSelect.appendChild(optCandAll);

      filteredCands.forEach(function (c) {
        var optC = document.createElement("option");
        optC.value = c.player_id;
        optC.textContent = c.jugador + " · " + c.club + " (" + c.indice_ancla.toFixed(1) + ")";
        if (singlePid === c.player_id) optC.selected = true;
        candSelect.appendChild(optC);
      });

      candSelect.addEventListener("change", function () {
        var val = candSelect.value || "ALL";
        state.p3SelectedIds = val === "ALL" ? [] : [val];
        state.p3SidebarFocusIdx = 0;
        if (state.p3SelectedIds.length === 0) state.p3HeatmapOnlySelected = false;
        renderAll();
      });
      eraControls.appendChild(candSelect);
      return;
    }

    if (bannerTitleEl) {
      bannerTitleEl.textContent = "LA EVOLUCIÓN DEL OSO GONZÁLEZ EN CHIVAS";
    }
    if (bannerSubtitleEl) {
      bannerSubtitleEl.textContent = "Análisis Pre-Milito vs. Era Milito (Liga MX · 92 Partidos · Ap24–Ap26)";
    }
    torneoSelect.style.display = "";

    [
      { id: "Era Milito", label: "Era Milito" },
      { id: "Pre-Milito", label: "Pre-Milito" },
      { id: "Global", label: "Global Ap24–Ap26" },
    ].forEach(function (era) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "era-btn" + (state.scope === era.id ? " is-active" : "");
      btn.textContent = era.label;
      btn.addEventListener("click", function () {
        state.scope = era.id;
        state.selectedMatchId = null;
        state.formFilter = "ALL";
        state.formOffset = null;
        state.p2FormFilter = "ALL";
        state.p2SelectedMatchId = null;
        state.p2SelectedPareja = null;
        state.p2SelectedClub = null;
        state.p2SelectedPlayer = null;
        state.p2SelectedShotId = null;
        renderAll();
      });
      eraControls.appendChild(btn);
    });

    torneoSelect.replaceChildren();
    var optAll = document.createElement("option");
    optAll.value = "";
    optAll.textContent = "Por torneo (Todos)";
    torneoSelect.appendChild(optAll);

    (payload.meta.torneos || []).forEach(function (tr) {
      var opt = document.createElement("option");
      opt.value = tr.torneo_id;
      opt.textContent = tr.torneo_nombre + " (" + tr.pj_chivas + " PJ)";
      if (state.scope === tr.torneo_id) {
        opt.selected = true;
      }
      torneoSelect.appendChild(opt);
    });
  }

  torneoSelect.addEventListener("change", function () {
    state.scope = torneoSelect.value ? torneoSelect.value : "Era Milito";
    state.selectedMatchId = null;
    state.formFilter = "ALL";
    state.formOffset = null;
    state.p2FormFilter = "ALL";
    state.p2SelectedMatchId = null;
    state.p2SelectedPareja = null;
    state.p2SelectedClub = null;
    state.p2SelectedPlayer = null;
    state.p2SelectedShotId = null;
    renderAll();
  });

  function renderStagingPanel(panelNum) {
    rootEl.replaceChildren();
    var card = document.createElement("section");
    card.className = "staging-card";
    var title = document.createElement("h2");
    title.textContent = panelNum === 2
      ? "Panel 02 · Impacto Colectivo & Doble Pivote (Siguiente Etapa 04)"
      : "Panel 03 · Benchmarking Liga MX & Relevos (Etapa 05)";
    var desc = document.createElement("p");
    desc.textContent = "De acuerdo con la revisión escalonada por panel, primero auditamos y refinamos juntos el Panel 01 antes de habilitar este módulo.";
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn-primary";
    btn.textContent = "Volver al Panel 01 · Scout Oso González";
    btn.addEventListener("click", function () {
      state.activePanel = 1;
      renderAll();
    });
    card.appendChild(title);
    card.appendChild(desc);
    card.appendChild(btn);
    rootEl.appendChild(card);
  }

  function renderAll() {
    hideTooltip();
    buildBannerControls();

    tabButtons.forEach(function (btn) {
      var pNum = Number(btn.getAttribute("data-panel"));
      var active = pNum === state.activePanel;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });

    if (state.activePanel === 1) {
      window.Panel1Module.render(
        rootEl,
        sidebarEl,
        payload,
        state,
        {
          setPitchMode: function (mode) {
            state.pitchMode = mode;
            renderAll();
          },
          setRadarMode: function (mode) {
            state.radarMode = mode;
            renderAll();
          },
          setShowElite: function (val) {
            state.showElite = val;
            renderAll();
          },
          toggleMatch: function (matchId) {
            state.selectedMatchId = state.selectedMatchId === matchId ? null : matchId;
            renderAll();
          },
          setFormFilter: function (filterId) {
            state.formFilter = filterId;
            state.formOffset = null;
            state.selectedMatchId = null;
            renderAll();
          },
          setFormOffset: function (offset) {
            state.formOffset = offset;
            renderAll();
          },
        },
        tooltipCtrl
      );
    } else if (state.activePanel === 2 && window.Panel2Module) {
      window.Panel2Module.render(
        rootEl,
        sidebarEl,
        payload,
        state,
        {
          setP2FormFilter: function (val) {
            state.p2FormFilter = val;
            state.p2SelectedMatchId = null;
            renderAll();
          },
          setP2PartnerFilter: function (val) {
            state.p2PartnerFilter = val;
            state.p2SelectedMatchId = null;
            renderAll();
          },
          toggleP2Match: function (mid) {
            state.p2SelectedMatchId = state.p2SelectedMatchId === mid ? null : mid;
            renderAll();
          },
          setP2ParejaMode: function (val) {
            state.p2ParejaMode = val;
            renderAll();
          },
          toggleP2Pareja: function (name) {
            state.p2SelectedPareja = state.p2SelectedPareja === name ? null : name;
            renderAll();
          },
          setP2MinSamples: function (val) {
            state.p2MinSamples = val;
            renderAll();
          },
          setP2DuplasMode: function (val) {
            state.p2DuplasMode = val;
            renderAll();
          },
          setP2DuplasSort: function (val) {
            state.p2DuplasSort = val;
            renderAll();
          },
          toggleP2Club: function (clubName) {
            state.p2SelectedClub = state.p2SelectedClub === clubName ? null : clubName;
            renderAll();
          },
          setP2PosMode: function (val) {
            state.p2PosMode = val;
            renderAll();
          },
          setP2PosFilter: function (val) {
            state.p2PosFilter = val;
            state.p2SelectedPlayer = null;
            renderAll();
          },
          toggleP2Player: function (playerName) {
            state.p2SelectedPlayer = state.p2SelectedPlayer === playerName ? null : playerName;
            renderAll();
          },
          setP2CompareMetric: function (val) {
            state.p2CompareMetric = val;
            renderAll();
          },
          setP2ShotView: function (val) {
            state.p2ShotView = val;
            renderAll();
          },
          setP2ShotFilter: function (val) {
            state.p2ShotFilter = val;
            state.p2SelectedShotId = null;
            renderAll();
          },
          setP2ShotSituation: function (val) {
            state.p2ShotSituation = val;
            state.p2SelectedShotId = null;
            renderAll();
          },
          setP2OnlyZ14: function (val) {
            state.p2OnlyZ14 = val;
            state.p2SelectedShotId = null;
            renderAll();
          },
          setP2OnlyGoals: function (val) {
            state.p2OnlyGoals = val;
            state.p2SelectedShotId = null;
            renderAll();
          },
          toggleP2Shot: function (shotId) {
            state.p2SelectedShotId = state.p2SelectedShotId === shotId ? null : shotId;
            renderAll();
          },
        },
        tooltipCtrl
      );
    } else if (state.activePanel === 3 && window.Panel3Module) {
      window.Panel3Module.render(
        rootEl,
        sidebarEl,
        payload,
        state,
        {
          setP3Ruta: function (ruta) {
            state.p3Ruta = ruta || "ALL";
            var filtered = getFilteredP3Candidates(state.p3Ruta);
            var allowed = {};
            filtered.forEach(function (c) {
              allowed[c.player_id] = true;
            });
            state.p3SelectedIds = state.p3SelectedIds.filter(function (pid) {
              return !!allowed[pid];
            });
            state.p3SidebarFocusIdx = 0;
            renderAll();
          },
          setP3SingleCandidate: function (pid) {
            state.p3SelectedIds = pid && pid !== "ALL" ? [pid] : [];
            state.p3SidebarFocusIdx = 0;
            if (state.p3SelectedIds.length === 0) state.p3HeatmapOnlySelected = false;
            renderAll();
          },
          toggleP3CompareCandidate: function (pid) {
            if (!pid) return;
            var idx = state.p3SelectedIds.indexOf(pid);
            if (idx >= 0) {
              state.p3SelectedIds = state.p3SelectedIds.filter(function (id) {
                return id !== pid;
              });
              if (state.p3SidebarFocusIdx >= state.p3SelectedIds.length) {
                state.p3SidebarFocusIdx = Math.max(0, state.p3SelectedIds.length - 1);
              }
              if (state.p3SelectedIds.length === 0) state.p3HeatmapOnlySelected = false;
            } else if (state.p3SelectedIds.length < 4) {
              state.p3SelectedIds = state.p3SelectedIds.concat([pid]);
              state.p3SidebarFocusIdx = state.p3SelectedIds.length - 1;
            } else {
              state.p3SelectedIds = state.p3SelectedIds.slice(0, 3).concat([pid]);
              state.p3SidebarFocusIdx = 3;
            }
            renderAll();
          },
          removeP3Candidate: function (pid) {
            state.p3SelectedIds = state.p3SelectedIds.filter(function (id) {
              return id !== pid;
            });
            if (state.p3SidebarFocusIdx >= state.p3SelectedIds.length) {
              state.p3SidebarFocusIdx = Math.max(0, state.p3SelectedIds.length - 1);
            }
            if (state.p3SelectedIds.length === 0) state.p3HeatmapOnlySelected = false;
            renderAll();
          },
          clearP3Selection: function () {
            state.p3SelectedIds = [];
            state.p3SidebarFocusIdx = 0;
            state.p3HeatmapOnlySelected = false;
            renderAll();
          },
          setP3SidebarFocusIdx: function (idx) {
            state.p3SidebarFocusIdx = Math.max(0, idx || 0);
            renderAll();
          },
          setP3HeatmapOnlySelected: function (val) {
            state.p3HeatmapOnlySelected = !!val;
            renderAll();
          },
          setP3RadarTab: function (tab) {
            state.p3RadarTab = tab;
            renderAll();
          },
          setP3VentajaTab: function (tab) {
            state.p3VentajaTab = tab;
            renderAll();
          },
          setP3QuadrantTab: function (tab) {
            state.p3QuadrantTab = tab;
            renderAll();
          },
          setP3ShowUniv77: function (val) {
            state.p3ShowUniv77 = val;
            renderAll();
          },
          setP3TableTab: function (tab) {
            state.p3TableTab = tab;
            renderAll();
          },
          setP3Sort: function (col) {
            if (state.p3SortCol === col) {
              state.p3SortDir = state.p3SortDir === "desc" ? "asc" : "desc";
            } else {
              state.p3SortCol = col;
              state.p3SortDir = col === "jugador" || col === "club" ? "asc" : "desc";
            }
            renderAll();
          },
          setP3HeatmapSort: function (col) {
            state.p3HeatmapSort = col;
            renderAll();
          },
        },
        tooltipCtrl
      );
    } else {
      renderStagingPanel(state.activePanel);
    }
  }

  tabButtons.forEach(function (btn, idx) {
    btn.addEventListener("click", function () {
      state.activePanel = Number(btn.getAttribute("data-panel"));
      renderAll();
    });
    btn.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowRight" || ev.key === "ArrowLeft") {
        ev.preventDefault();
        var next = ev.key === "ArrowRight" ? (idx + 1) % tabButtons.length : (idx - 1 + tabButtons.length) % tabButtons.length;
        tabButtons[next].focus();
        state.activePanel = Number(tabButtons[next].getAttribute("data-panel"));
        renderAll();
      }
    });
  });

  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") {
      var changed = false;
      if (state.selectedMatchId !== null) {
        state.selectedMatchId = null;
        changed = true;
      }
      if (state.p2SelectedMatchId !== null || state.p2SelectedClub !== null || state.p2SelectedPlayer !== null || state.p2SelectedShotId !== null || state.p2SelectedPareja !== null) {
        state.p2SelectedMatchId = null;
        state.p2SelectedClub = null;
        state.p2SelectedPlayer = null;
        state.p2SelectedShotId = null;
        state.p2SelectedPareja = null;
        changed = true;
      }
      if (state.activePanel === 3 && state.p3SelectedIds.length > 0) {
        state.p3SelectedIds = [];
        state.p3SidebarFocusIdx = 0;
        state.p3HeatmapOnlySelected = false;
        changed = true;
      }
      if (changed) renderAll();
    }
  });

  renderAll();
})();
