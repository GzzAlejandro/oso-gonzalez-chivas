# Carpeta `docs/assets/` — Recursos Visuales y Canchas Calibradas

Almacena los activos gráficos editoriales del proyecto y las geometrías de cancha (`105 × 68 m`) utilizadas en Power BI y GitHub.

| Archivo / Grupo | Qué contiene | Script generador |
| :--- | :--- | :--- |
| `readme_banner.png`, `readme_footer.png` | Portada y sello editorial blanco-rojiblanco del repositorio en alta resolución. | `scripts/14_generate_club_dossier_charts.py` |
| `chivas_7807.png` | Escudo del Club Deportivo Guadalajara usado como referencia visual del dossier independiente. | Recurso de referencia |
| `cancha_chivas_clara.*`, `cancha_chivas_navy.*`, `cancha_zona14_rival.*` | Fondos de cancha completa y media cancha calibrados (`105×68 m`) en PNG y SVG. | `scripts/09_generate_pitch_backgrounds.py` |
| `cancha_synoptic_15_zonas_free.svg`, `cancha_synoptic_18_zonas.svg`, `cancha_synoptic_54_termica.svg` | Grillas SVG segmentadas en 15, 18 y 54 zonas para *Synoptic Panel* en Power BI. | `scripts/10_generate_synoptic_pitches.py` |
| `cancha_shapemap_18_zonas.json`, `cancha_shapemap_54_termica.json` | Polígonos TopoJSON para mapas térmicos con *Shape Map*. | `scripts/10_generate_synoptic_pitches.py` |

> **Privacidad:** Los retratos locales de jugadores en `candidatos/` y `oso_430764.png` permanecen fuera de GitHub mediante `.gitignore`.
