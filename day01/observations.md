# Day 1 - 2026-12-20

## Piece 1 - Near-Earth objects (NASA NeoWs)
- System Observed: near-Earth object close approaches, NASA NeoWs
- Industry: Space
- Country/Region: Global
- Dataset + Source: NASA NeoWs feed 2026-12-18 to 2026-12-20, https://api.nasa.gov/neo/rest/v1/feed
- Live Metric: 18 NEOs. Closest 2015 YG, 19,028,881 km, 131.2 m, 42,606 km/h. One hazardous: 2018 LG16, 583.5 m, miss 19,931,999 km, 51,344 km/h, 2026-12-18 14:40.
- Anomaly Found: 2018 LG16 flagged potentially hazardous, outside lunar distance.
- Risk Level: Low
- Chief Decision: no alert. Add 2018 LG16 to the watch list. Keep daily polling.

## Piece 2 - Kuwait solar and air temperature (NASA POWER)
- System Observed: surface solar irradiance and 2 m air temp, 29.37N 47.98E
- Industry: Energy
- Country/Region: Kuwait
- Dataset + Source: NASA POWER daily point API, 2026-12-01 to 2026-12-19, https://power.larc.nasa.gov/api/temporal/daily/point
- Live Metric: solar 0.4726 kWh/m2/day (1 Dec) to 3.6175 (10 Dec); air temp 11.99 to 22.88 C
- Anomaly Found: solar missing 15-19 Dec, temp missing 18-19 Dec. 1 Dec solar is 86.9 pct below 10 Dec.
- Risk Level: Medium
- Chief Decision: data-quality alert. Cross-check 1 Dec against a second source before acting. Rerun after backfill.

## Piece 3 - Heart disease screening records (UCI Cleveland)
- System Observed: screening records for coronary artery disease, 303 records, 14 columns
- Industry: Bio Instrumentation / Medical
- Country/Region: EU / global benchmark data
- Dataset + Source: UCI ML Repository, https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data
- Live Metric: 139 of 303 positive (45.9 pct). Mean age 54.4. Mean chol 246.7, max 564. 156 with chol >= 240.
- Anomaly Found: 4 records missing ca, 2 missing thal.
- Risk Level: Medium (data quality)
- Chief Decision: add a null check to the ingest gate. Send incomplete rows to a hold queue.