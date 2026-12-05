# Protocolo de Scouting y Normalización Estadística (`COLLECT -> ENRICH -> STORE`)

Este documento estandariza cómo se recopilan, auditan y normalizan métricas de mediocentros mexicanos (Liga MX, Fuerzas Básicas de Chivas/CD Tapatío y Liga de Expansión MX) para alimentar el **Panel 3 (`03 · Benchmarking Liga MX & Relevos`)** del dossier técnico **El Ancla de Milito**.

---

## 1. Arquitectura de Tres Capas

### Capa 1 — `COLLECT` (Extracción Multi-Fuente Verificada)

1. **Fuentes públicas prioritarias:**
   - **Rendimiento por 90 minutos y eventos:** **FotMob**, complementado con registros oficiales de **ESPN**, **Sofascore** y **BeSoccer** cuando se requiera contraste de actas.
   - **Biografía, lateralidad, contrato y valor de mercado:** **Transfermarkt**.
   - **Elegibilidad y registros vigentes:** **Liga MX** / **Liga de Expansión MX** para validar club actual, nacionalidad y elegibilidad directa para el Club Deportivo Guadalajara.
2. **Reglas de rigor y transparencia:**
   - Respetar estrictamente fuentes abiertas accesibles sin alterar controles de acceso.
   - Prohibido estimar, interpolar o inventar métricas faltantes: cualquier dato que no exista en fuentes abiertas queda en `null` y se registra en `campos_no_publicados` (caso documentado de **Germán Padilla** en Expansión MX, cuyo radar omite los 2 ejes no publicados).

### Capa 2 — `ENRICH` (Normalización y Benchmark frente a Fernando González)

1. **Estandarización por 90 minutos:**
   - Cuando una fuente reporta conteos absolutos junto con minutos del mismo torneo (`minutos_totales >= 270` de preferencia), la tasa `/ 90` se calcula como `(conteo * 90) / minutos_totales`.
   - Alineación estricta con los **8 ejes oficiales del modelo**:
     1. `entradas_per90`
     2. `intercepciones_per90`
     3. `acciones_defensivas_per90`
     4. `recuperaciones_per90`
     5. `pases_precisos_per90`
     6. `pases_cmp_pct`
     7. `balones_largos_pct`
     8. `ocasiones_creadas_per90`
2. **Validación de elegibilidad y perfilamiento:**
   - Nacionalidad mexicana elegible para Chivas (`es_elegible_chivas = 1`).
   - Segmentación por ruta de mercado: **Mexicano Sub-23 (Liga MX)**, **Cantera / Expansión Sub-23** y **Mexicano Edad Pico (Liga MX)**.
   - Confirmación del club vigente al cierre de registro (ej. **César Garza** en **Monterrey** para `LMX_AP26`).
3. **Referencia base en Era Milito (Liga MX · 3,648 min):**
   - `3.70` Tkl+Int/90 · `5.66` Acc.Def/90 · `51.26` Pases precisos/90 · `87.3%` precisión de pase · `47.0%` pase largo · Índice Ancla `66.4` (`#14` de 77).

### Capa 3 — `STORE` (Contrato Canónico JSON por Candidato)

Cada ficha evaluada se normaliza con trazabilidad de fuentes antes de integrarse a [`agg_panel3_shortlist_11.csv`](../data/processed/agg_panel3_shortlist_11.csv) y [`fact_panel3_radar_11.csv`](../data/processed/fact_panel3_radar_11.csv):

```json
{
  "player_id_fuente": "string | null",
  "jugador": "string",
  "nombre_completo": "string",
  "fecha_nacimiento": "YYYY-MM-DD | null",
  "edad": 21,
  "estatura_cm": 175,
  "pie_dominante": "Diestro | Zurdo | Ambidiestro | null",
  "posicion_exacta": "DM | CM | CB/DM",
  "club_actual": "string",
  "division_actual": "Liga de Expansión MX | Sub-23/Sub-21 | Liga MX",
  "estatus_contrato_prestamo": "string",
  "valor_mercado_eur_m": 0.05,
  "torneo_referencia": "Ap26 | Cl26+Ap26 | Ap25+Cl26+Ap26",
  "partidos_jugados": 12,
  "titularidades": 11,
  "minutos_totales": 880,
  "goles": 0,
  "asistencias": 1,
  "rating_promedio": 6.89,
  "entradas_per90": 1.95,
  "intercepciones_per90": 2.20,
  "acciones_defensivas_per90": 7.20,
  "recuperaciones_per90": 6.14,
  "pases_precisos_per90": 33.50,
  "pases_cmp_pct": 83.0,
  "balones_largos_pct": 60.9,
  "ocasiones_creadas_per90": null,
  "duelos_ganados_pct": null,
  "fuentes_urls": [
    "https://www.fotmob.com/...",
    "https://www.transfermarkt.mx/..."
  ],
  "campos_no_publicados": [
    "ocasiones_creadas_per90",
    "duelos_ganados_pct"
  ]
}
```

---

## 2. Reglas de Validación de Calidad

1. **Consistencia de escalas:** Porcentajes en escala `0–100` (`83.0`, nunca `0.83`), estatura en centímetros (`175`) y edades verificadas con `fecha_nacimiento` al corte de diciembre 2026.
2. **Auditabilidad completa:** Ninguna métrica pasa a `data/processed/` ni a los paneles de Power BI o Python sin URL pública verificable y torneo exacto documentado.
