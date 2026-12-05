# Identidad Visual y Manual de Marca — Proyecto "El Ancla de Milito"

> **Identidad de entrega:** `CDG · Inteligencia Deportiva — Dossier Técnico #28`  
> **Destinatario simulado:** Dirección Deportiva, Secretaría Técnica y Cuerpo Técnico del Club Deportivo Guadalajara (Liga MX).  
> **Naturaleza del documento:** Estándar editorial y de visualización de datos aplicado a código Python (`mplsoccer` / `matplotlib`), portadas PNG del repositorio y tableros Power BI (`.pbip`). *Proyecto independiente de portafolio sin afiliación institucional oficial con el club.*

---

## 1. Posicionamiento de Marca y Principio Rector

Los reportes técnicos de un club profesional de Primera División no se diseñan como aplicaciones oscuras de software SaaS ni con acentos neón. Un informe que llega al escritorio del Director Deportivo o del entrenador se lee como un **expediente táctico editorial rojiblanco**:

1. **El Blanco manda (≥ 70% de superficie):** Inspirado en la mitad blanca de la camiseta histórica de Chivas y en el papel técnico de los informes Opta/StatsBomb de élite. Da aire, legibilidad inmediata en pantalla o PDF y evita la fatiga visual.
2. **El Rojo Chivas señala acción e identidad (`#C8102E`):** Reservado exclusivamente para **Fernando "Oso" González (#28)**, la franquicia **Chivas**, las zonas de presión ancla y los deltas tácticos críticos. Nunca se usa como fondo chillón sin jerarquía.
3. **El Azul Marino Institucional aporta autoridad (`#00205B`):** Eje estructural de encabezados, marcos superiores, referencias de **Omar Govea** y métricas de comparativa en **Liga MX**.
4. **El Oro Escudo Envejecido puntúa lo decisivo (`#B8860B`):** Sustituye al amarillo neón (`#FACC15`). Se usa con moderación quirúrgica para goles concedidos, filigranas de separación, medallas de liderazgo (`#1 LMX`) y marcadores de élite.

---

## 2. Sistema Cromático Calibrado

| Token | Hex | Uso semántico estricto | Prohibido usar en |
| :--- | :--- | :--- | :--- |
| **Blanco Papel Editorial** | `#FAF9F6` | Lienzo base de portadas, gráficas Python y lectura clara | Fondos de cajas con sombra pesada |
| **Blanco Puro** | `#FFFFFF` | Tarjetas de reporte Power BI, celdas limpias y texto sobre marino | Texto secundario sobre fondos claros |
| **Arena Táctica Cancha** | `#F2F4F0` | Superficie de campo en `mplsoccer.Pitch` y `VerticalPitch` | Rellenos saturados que tapen el KDE |
| **Rojo Chivas Oficial** | `#C8102E` | Oso González, Chivas, Defensa/Contención, Tiros OFF sin Oso | Gradientes neón o bloques >35% del gráfico |
| **Rojo Tenue (Tinte KDE)** | `#F3D1D7` | Inicio suave de densidad táctil y sombreado de Zona 14 | Líneas de ejes o texto legible |
| **Marino Guadalajara** | `#00205B` | Encabezados maestros, Omar Govea, Distribución/Control, Liga MX | Fondo completo de gráficas científicas |
| **Marino Medio (Tinte)** | `#CBD8EC` | Inicio suave de densidad Govea y referencias comparativas | Competir contra el Rojo en el mismo dato |
| **Oro Escudo Envejecido** | `#B8860B` | Goles en Shotmap, Brian Gutiérrez / Progresión, filetes y podio | Amarillo neón `#FACC15` sobre fondo claro |
| **Tinta Pizarra Principal** | `#0F172A` | Títulos, cifras KPI principales y etiquetas de jugadores clave | Negro puro `#000000` sin suavizado |
| **Gris Tinta Secundaria** | `#475569` | Subtítulos, unidades métricas, pies de fuente y ejes | Gris claro con contraste < 4.5:1 |
| **Gris Línea Cancha / Grid** | `#94A3B8` | Demarcaciones `105×68 m`, grillas sutiles (`alpha <= 0.35`) | Bordes gruesos que compitan con datos |

---

## 3. Firma Gráfica Rojiblanca

En lugar de adornos genéricos ("tarjetas de cristal", bordes brillantes o líneas de estado fluorescentes), la marca del proyecto se reconoce en tres piezas geométricas sobrias:

1. **Lomo de 5 Franjas Rojiblancas:** Banda vertical asimétrica de 5 franjas alternadas (`#C8102E` / `#FFFFFF` / `#C8102E` / `#FFFFFF` / `#C8102E`) presente en la portada (`docs/assets/readme_banner.png`), en las 5 láminas de análisis y en el sello de cierre (`docs/assets/readme_footer.png`).
2. **Encabezado Editorial con `highlight_text`:** Toda lámina analítica en Python abre con:
   - Título afirmativo que responde una pregunta táctica (nunca solo un nombre de tabla), con palabras clave coloreadas semánticamente,
   - Subtítulo técnico debajo con contexto muestral y alcance (`Liga MX · 92 partidos · Corte J17 Ap26`),
   - Escudo institucional discreto en esquina superior derecha (`docs/assets/chivas_7807.png`) sin aros artificiales.
3. **Pie Técnico Trazable:** Fuente (`FotMob / ESPN`), corte temporal (`J17 Ap26 · 2026-11-22`), tamaño muestral (`N` partidos o jugadores) y autoría en una sola línea limpia.

---

## 4. Tipografía y Reglas Espaciales para Visualización Deportiva

- **Familia principal (gráficas Python):** `Franklin Gothic Demi` para títulos editoriales de alto contraste y `Segoe UI` (cuerpo y cifras tabulares); sin fuentes genéricas por defecto como `DejaVu Sans`.
- **Regla anti-colisión (`adjustText` + márgenes):** Ninguna etiqueta de jugador o club puede montar sobre un marcador, una línea de área ni otro texto. En cuadrantes con densidad (`N = 77`), se prioriza etiquetar únicamente jugadores de Chivas, referentes estadísticos y objetivos del shortlist.
- **Resolución de exportación:** Todas las láminas de Python se exportan a **`300 DPI`** en `PNG` con `bbox_inches="tight"` y `pad_inches=0.22` en `docs/figures/`, garantizando nitidez tanto en GitHub como en presentaciones PDF ante cuerpo técnico.
- **Transparencia metodológica en visualizaciones:** Cuando un prospecto carece de algún eje público (ej. **Germán Padilla** en Expansión MX sin `Recuperaciones/90` ni `Ocasiones/90` públicos), la gráfica lo anota explícitamente en pie de figura sin imputar valores sintéticos.
