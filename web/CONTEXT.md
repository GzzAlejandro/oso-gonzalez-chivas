# `CONTEXT.md` — Pipeline ICM del Dossier Web Interactivo (6 Stages)

Este directorio sigue el patrón **ICM Pipeline** (`icm-architect`) con compuertas de **revisión visual y razonamiento crítico panel por panel** (*Human-in-the-Loop*) para transformar el reporte de [`powerbi/oso_milito_report.pbip`](../powerbi/oso_milito_report.pbip) en una aplicación web de primera división bajo [`docs/BRAND_GUIDELINES.md`](../docs/BRAND_GUIDELINES.md).

## Flujo del Pipeline

```text
../data/processed/*.csv + ../docs/assets/
        │
        ▼
[01_payload]         ──▶ data/dossier_oso_payload.{json,js}
        │
        ▼
[02_assets]          ──▶ assets/{clubs,players}/ + assets_manifest.{json,js}
        │
        ▼
[03_panel1_oso]      ──▶ Shell + Panel 01 ──▶ Capturas + critique_panel1.md ──▶ [Feedback Usuario]
        │
        ▼
[04_panel2_colectivo]──▶ Panel 02         ──▶ Capturas + critique_panel2.md ──▶ [Feedback Usuario]
        │
        ▼
[05_panel3_relevos]  ──▶ Panel 03         ──▶ Capturas + critique_panel3.md ──▶ [Feedback Usuario]
        │
        ▼
[06_qa_audit]        ──▶ qa_report.md + evidencia multi-viewport + check.md (pass)
```

## Contratos Compartidos (`_shared/`)

- [`_shared/brand_and_football_ui.md`](_shared/brand_and_football_ui.md) — Paleta editorial Chivas, traducción FotMob/Sofascore/FM/StatsBomb IQ, disciplina de micro-interacciones y cero *AI slop*.
- [`_shared/powerbi_parity_spec.md`](_shared/powerbi_parity_spec.md) — Contrato estructural exacto de los 3 paneles de Power BI, fórmulas DAX de referencia y excepciones (`Germán Padilla`, `César Garza = Monterrey`).

## Matriz Completa de Skills por Fase

| Fase / Stage | Skills asignadas | Responsabilidad concreta en el proyecto |
|---|---|---|
| **Arquitectura y Orquestación** | `icm-architect`, `design-orchestration` | Pipeline de 6 stages, compuertas `check.md`, revisión visual tras cada panel y una sola fuente de verdad. |
| **Sistema Visual y Craft** | `impeccable`, `ckw-design`, `design-thinking`, `design-system`, `brand-perception-psychologist` | Dirección de arte editorial Club Deportivo Guadalajara (`#FAF9F6` / `#FFFFFF` / `#C8102E` / `#00205B` / `#B8860B`) sin estética genérica de IA. |
| **01 · Payload** | `data-storytelling`, `kpi-dashboard-design`, `javascript-pro` | Serialización determinista desde `data/processed/` replicando las fórmulas exactas de DAX (`.json` + `.js`). |
| **02 · Assets** | `favicon`, `ui-ux-pro-max` | Descarga/normalización local de los 21 escudos (19 LMX + Tapatío/Dorados), 2 medallones HD y 12 retratos transparentes (`<= 150 KB`). |
| **03 · Panel 01** | `frontend-design`, `claude-d3js-skill`, `emil-design-eng`, `design-spells`, `ui-states` | Cascarón persistente + `01 · Scout Oso González` (2×4 KPIs, 15 zonas + calor Sofascore, radar 8 ejes + PyPizza FotMob) + captura y crítica. |
| **04 · Panel 02** | `frontend-design`, `claude-d3js-skill`, `emil-design-eng`, `design-spells`, `ui-states` | `02 · Impacto Colectivo & Doble Pivote` (PPP parejas, dispersión 19 clubes con escudos reales, mapa posicional, shotmap Zona 14) + captura y crítica. |
| **05 · Panel 03** | `frontend-design`, `claude-d3js-skill`, `emil-design-eng`, `design-spells`, `ui-states` | `03 · Benchmarking Liga MX & Relevos` (retrato dinámico, radar 6/8 ejes, barras divergentes, cuadrante sucesión, shortlist FM) + captura y crítica. |
| **06 · QA & Audit** | `e2e-testing`, `design-spatial`, `design-ux`, `ui-a11y`, `007` | Auditoría integral Playwright (`1440px`, `1280px`, `390px`), heurísticas Nielsen, WCAG 2.2 AA (`>= 4.5:1`) y seguridad Zero-CDN / XSS. |

## Estado Vivo del Pipeline

| Stage | Contrato | Salida principal | `check.md` | Estado actual |
|---|---|---|---|---|
| `01_payload` | [`stages/01_payload/CONTEXT.md`](stages/01_payload/CONTEXT.md) | `data/dossier_oso_payload.json` | [`check.md`](stages/01_payload/output/check.md) | `pass` |
| `02_assets` | [`stages/02_assets/CONTEXT.md`](stages/02_assets/CONTEXT.md) | `stages/02_assets/output/assets_manifest.json` | [`check.md`](stages/02_assets/output/check.md) | `pass` |
| `03_panel1_oso` | [`stages/03_panel1_oso/CONTEXT.md`](stages/03_panel1_oso/CONTEXT.md) | `web/index.html` + [`critique_panel1.md`](stages/03_panel1_oso/output/critique_panel1.md) | [`check.md`](stages/03_panel1_oso/output/check.md) | `pending_user_review` |
| `04_panel2_colectivo` | [`stages/04_panel2_colectivo/CONTEXT.md`](stages/04_panel2_colectivo/CONTEXT.md) | Panel 02 + `critique_panel2.md` | Pendiente | `pending` |
| `05_panel3_relevos` | [`stages/05_panel3_relevos/CONTEXT.md`](stages/05_panel3_relevos/CONTEXT.md) | Panel 03 + `critique_panel3.md` | Pendiente | `pending` |
| `06_qa_audit` | [`stages/06_qa_audit/CONTEXT.md`](stages/06_qa_audit/CONTEXT.md) | `stages/06_qa_audit/output/qa_report.md` | Pendiente | `pending` |
