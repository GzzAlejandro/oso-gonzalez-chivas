# Carpeta `web/` — Dossier Interactivo HTML (El Ancla de Milito)

> **Estado actual:** Pipeline ICM de 6 etapas listo para construir y validar **panel por panel** con revisión crítica intermedia tras cada entrega.

Esta carpeta aloja la aplicación web interactiva del proyecto **El Ancla de Milito (CDG · Inteligencia Deportiva — Dossier #28)**, diseñada con paridad estructural **1:1** respecto a los **3 paneles de Power BI** ([`powerbi/oso_milito_report.pbip`](../powerbi/oso_milito_report.pbip)), combinando la identidad editorial de [`docs/BRAND_GUIDELINES.md`](../docs/BRAND_GUIDELINES.md) con referentes de analítica futbolística (**FotMob**, **Sofascore**, **Football Manager** y **StatsBomb IQ**).

## Navegación ICM (Una Sola Fuente de Verdad)

- **[`AGENTS.md`](AGENTS.md)** — Enrutador estricto (`< 60` líneas), compuertas `check.md` y regla de revisión por panel.
- **[`CONTEXT.md`](CONTEXT.md)** — Flujo completo de 6 stages, matriz de *skills* y tabla de estado vivo.
- **Contratos Factory (`_shared/`):**
  - [`_shared/brand_and_football_ui.md`](_shared/brand_and_football_ui.md) — Paleta editorial Chivas, componentes FotMob/Sofascore/FM/StatsBomb, interacciones (`150–200 ms`) y reglas anti-slop.
  - [`_shared/powerbi_parity_spec.md`](_shared/powerbi_parity_spec.md) — Contrato exacto 1:1 de los 3 paneles, KPIs reales, filtros, medallones y excepciones (`César Garza = Monterrey`, `Germán Padilla` 6 ejes).
- **Stages del Pipeline (`stages/`):**
  1. [`stages/01_payload/CONTEXT.md`](stages/01_payload/CONTEXT.md) — Payload determinista JSON + JS desde `data/processed/`.
  2. [`stages/02_assets/CONTEXT.md`](stages/02_assets/CONTEXT.md) — Escudos locales (19 LMX + Tapatío/Dorados), 2 medallones HD y 12 retratos transparentes.
  3. [`stages/03_panel1_oso/CONTEXT.md`](stages/03_panel1_oso/CONTEXT.md) — Shell + **Panel 01** (`01 · Scout Oso González`) + captura + razonamiento crítico.
  4. [`stages/04_panel2_colectivo/CONTEXT.md`](stages/04_panel2_colectivo/CONTEXT.md) — **Panel 02** (`02 · Impacto Colectivo & Doble Pivote`) + captura + razonamiento crítico.
  5. [`stages/05_panel3_relevos/CONTEXT.md`](stages/05_panel3_relevos/CONTEXT.md) — **Panel 03** (`03 · Benchmarking Liga MX & Relevos`) + captura + razonamiento crítico.
  6. [`stages/06_qa_audit/CONTEXT.md`](stages/06_qa_audit/CONTEXT.md) — Auditoría final Playwright E2E, espacial (`scrollWidth === clientWidth`), UX, WCAG 2.2 AA y seguridad Zero-CDN.

## Estructura del Directorio

```text
web/
├── README.md                          # Portada de navegación para humanos
├── AGENTS.md                          # Enrutador ICM (< 60 líneas)
├── CONTEXT.md                         # Pipeline de 6 stages, skills y estado vivo
├── _shared/                           # Contratos Factory compartidos
├── stages/                            # 6 fases con salidas, críticas y check.md
│   ├── 01_payload/
│   ├── 02_assets/
│   ├── 03_panel1_oso/
│   ├── 04_panel2_colectivo/
│   ├── 05_panel3_relevos/
│   └── 06_qa_audit/
├── data/                              # Payload JSON + JS local
├── assets/                            # Escudos y retratos locales (Zero-CDN)
├── styles/                            # Hojas de estilo modulares
├── js/                                # Lógica e interactividad SVG/Canvas por panel
└── index.html                         # Aplicación interactiva
```
