# Carpeta `docs/figures/` — Láminas Analíticas en Python (`300 DPI`)

Contiene las **5 visualizaciones editoriales** construidas con `mplsoccer`, `matplotlib`, `adjustText` y `highlight_text` a partir de las tablas en [`data/processed/`](../../data/processed/).

| Lámina | Qué responde | Vista previa |
| :--- | :--- | :--- |
| [`01_ocupacion_tactica_mediocampo.png`](01_ocupacion_tactica_mediocampo.png) | Mapa KDE de toques en cancha `105×68 m` comparando a Oso (`x̄=48.3 m`), Govea (`52.2 m`) y Brian Gutiérrez (`62.5 m`). | <img src="01_ocupacion_tactica_mediocampo.png" width="260" alt="Ocupación táctica del mediocampo" /> |
| [`02_blindaje_zona14_on_off.png`](02_blindaje_zona14_on_off.png) | Disparos rivales concedidos en Era Milito (`ON` vs. `OFF`) sobre media cancha vertical con resalte de Zona 14 y barras espejo. | <img src="02_blindaje_zona14_on_off.png" width="260" alt="Blindaje Zona 14 ON vs OFF" /> |
| [`03_perfil_percentil_oso_pypizza.png`](03_perfil_percentil_oso_pypizza.png) | Gráfico `PyPizza` de 8 percentiles vs. 77 mediocentros de Liga MX junto al dictamen técnico del `#28`. | <img src="03_perfil_percentil_oso_pypizza.png" width="260" alt="Perfil percentil PyPizza Oso" /> |
| [`04_benchmark_ligamx_anclas_y_duplas.png`](04_benchmark_ligamx_anclas_y_duplas.png) | Cuadrante individual (`N=77`, `min. 900'`) y comparativa de dobles pivotes en `19` clubes (`Oso + Govea #1` con `106.5` pases/90). | <img src="04_benchmark_ligamx_anclas_y_duplas.png" width="260" alt="Benchmark Liga MX y duplas" /> |
| [`05_matriz_sucesion_11_relevos.png`](05_matriz_sucesion_11_relevos.png) | Ranking *lollipop* por ruta de mercado y cruce Similitud vs. `Tkl+Int/90` para los `11` relevos mexicanos. | <img src="05_matriz_sucesion_11_relevos.png" width="260" alt="Matriz de sucesión 11 relevos" /> |

## Cómo regenerarlas

```bash
python scripts/14_generate_club_dossier_charts.py
```
