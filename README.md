# Track 5 - AI-First Observation Bible

Observe real systems live. Observation -> alert -> decision. No fake readings.

## Day 1 - 2026-12-20

| # | System | Industry | Dataset | Real metric | Anomaly | Risk |
|---|---|---|---|---|---|---|
| 1 | Near-Earth objects | Space | NASA NeoWs, 2026-12-18 to 20 | 18 NEOs, 1 hazardous: 2018 LG16, 583.5 m, miss 19.93M km | hazardous object in window | Low |
| 2 | Kuwait solar and air temp | Energy | NASA POWER daily, 29.37N 47.98E | solar 0.47 to 3.62 kWh/m2/day, temp 12.0 to 22.9 C | 15-19 Dec solar missing, 18-19 Dec temp missing, 1 Dec 87 pct below 10 Dec | Medium |
| 3 | Heart disease screening records | Bio / Medical | UCI Cleveland, 303 records | 139 positive (45.9 pct), mean chol 246.7 | 4 missing ca, 2 missing thal | Medium |

## Sources

- NASA NeoWs: https://api.nasa.gov/neo/rest/v1/feed
- NASA POWER: https://power.larc.nasa.gov/api/temporal/daily/point
- UCI Cleveland: https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data

Script: analyze.py. Pulls NeoWs and POWER live, reads cached UCI file.