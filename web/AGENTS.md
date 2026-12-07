# `web/` — Enrutador ICM del Dossier Interactivo (El Ancla de Milito)

Aplicación web interactiva 1:1 del reporte Power BI (`powerbi/oso_milito_report.pbip`) con identidad editorial de Chivas y lenguaje visual analítico (FotMob, Sofascore, Football Manager y StatsBomb IQ).

> **Regla ICM:** Este archivo es exclusivamente un enrutador (< 60 líneas). Toda especificación vive en una sola fuente de verdad. Cada fase exige `check.md` (primera línea `pass` o `fail: <razón>`).
> **Regla de Revisión por Panel:** Al concluir cada panel (`03`, `04`, `05`), se deben generar capturas Playwright reales + razonamiento crítico (`critique_panelX.md`) y presentar avances al usuario para su feedback antes de pasar al siguiente panel.

## Tabla de Enrutamiento (6 Stages)

| Necesidad | Leer primero |
|---|---|
| Visión del pipeline, matriz de skills y estado vivo | [`CONTEXT.md`](CONTEXT.md) |
| Paleta editorial Chivas, componentes FotMob/Sofascore/FM/StatsBomb e interacciones | [`_shared/brand_and_football_ui.md`](_shared/brand_and_football_ui.md) |
| Contrato estructural 1:1 de los 3 paneles de Power BI | [`_shared/powerbi_parity_spec.md`](_shared/powerbi_parity_spec.md) |
| **Stage 01:** Payload JSON + JS desde `data/processed/` | [`stages/01_payload/CONTEXT.md`](stages/01_payload/CONTEXT.md) |
| **Stage 02:** Escudos Liga MX/ExpMX, medallones HD y retratos transparentes | [`stages/02_assets/CONTEXT.md`](stages/02_assets/CONTEXT.md) |
| **Stage 03:** Construcción + revisión crítica **Panel 01 (Scout Oso)** | [`stages/03_panel1_oso/CONTEXT.md`](stages/03_panel1_oso/CONTEXT.md) |
| **Stage 04:** Construcción + revisión crítica **Panel 02 (Doble Pivote)** | [`stages/04_panel2_colectivo/CONTEXT.md`](stages/04_panel2_colectivo/CONTEXT.md) |
| **Stage 05:** Construcción + revisión crítica **Panel 03 (Relevos H2H)** | [`stages/05_panel3_relevos/CONTEXT.md`](stages/05_panel3_relevos/CONTEXT.md) |
| **Stage 06:** Auditoría transversal Playwright, espacial, UX, WCAG 2.2 AA y seguridad | [`stages/06_qa_audit/CONTEXT.md`](stages/06_qa_audit/CONTEXT.md) |

## Convención de Validación entre Fases

1. Escribir `output/check.md` dentro de cada stage concluido (`pass` o `fail: <razón>`).
2. En los stages `03`, `04` y `05`, `check.md` permanece en estado de revisión hasta mostrar capturas + `critique_panelX.md` y recibir aprobación del usuario.
