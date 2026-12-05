# Carpeta `data/` — Datos del Proyecto

Aquí viven los datos que alimentan todo el estudio de **Fernando "Oso" González (#28)** sobre los **92 partidos oficiales de Liga MX** de Chivas (Apertura 2024 a Jornada 17 del Apertura 2026).

## Cómo se organiza

| Subcarpeta | Qué contiene | Publicada en GitHub |
| :--- | :--- | :---: |
| [`processed/`](processed/) | **`20` tablas CSV limpias y auditadas** del modelo estrella, pruebas estadísticas y scouting de 11 relevos. | **Sí** |
| `raw/` | Respaldos JSON crudos descargados de FotMob/ESPN y base SQLite local (`chivas_oso.db`). | **No** (ignorada en `.gitignore`) |

## Cómo se regeneran

- Los archivos crudos y SQLite local se reconstruyen ejecutando `scripts/01_extract_chivas.py` y `scripts/02_extract_ligamx.py`, seguidos por `scripts/03_etl_star_schema.py`.
- No hace falta volver a scrapear para auditar los análisis ni abrir el tablero de Power BI: las `20` tablas finales ya están listas en [`processed/`](processed/).
