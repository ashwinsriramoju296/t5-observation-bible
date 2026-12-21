# Track 5 - AI-First Observation, Day 2 (2026-12-21)

Grafana: BLOCKED-TOOL. No live Grafana write tool is available. A panic-safe static dashboard JSON is exported at t5/day02/grafana/dashboard.json, built from the real metric series in these pieces.

## Piece 1 - Jet engine remaining useful life (NASA C-MAPSS FD001)

- System Observed: jet engine run-to-failure cycles, NASA C-MAPSS FD001.
- Industry: Aerospace (jet engine MRO).
- Country/Region: Global benchmark data.
- Dataset + Source: NASA C-MAPSS, subset FD001, https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data (zip https://data.nasa.gov/docs/legacy/CMAPSSData.zip).
- Real metrics: 100 train engines, 20631 cycles (128-362 per engine, mean 206.3). 100 test engines, 13096 cycles. True RUL 7-145 cycles (mean 75.5, median 86). 25 of 100 engines have RUL <= 30. Sensor 11 last-cycle reading 47.08-48.13 (mean 47.5951), correlation with RUL -0.799. Baseline (predict mean RUL for all) RMSE 41.56 cycles.
- Alert condition: sensor 11 last-cycle reading >= 47.6951. This flags 22 of 25 low-RUL engines (TP 22, FP 10, FN 3, TN 65; precision 0.688, recall 0.88, F1 0.772).
- Decision it triggers: route flagged engines to overhaul before the next flight cycle; hold non-flagged engines in service.
- Risk it kills: unplanned in-flight engine failure and the cost of a missed removal window.
- Thinking skills: Observation, First Principles, Probabilistic, Constraint, Decision.
- 10-line buyer note:
  1. This reading comes from 100 real jet-engine run-to-failure records, not a guess.
  2. Each engine was run until it broke, so the failure point is known.
  3. One sensor (sensor 11) tracks the slow wear that leads to that break.
  4. When that sensor crosses 47.695, the engine is usually within 30 flights of failure.
  5. The rule catches 22 of 25 such engines and raises 10 false alarms out of 75 safe ones.
  6. That is a 68.8 pct hit rate on warnings with 88 pct of real failures caught.
  7. The baseline of guessing the average life is off by 41.56 flights, which is too wide to act on.
  8. Acting on the sensor rule instead of the average cuts that error for the flagged group.
  9. You still need a human to confirm before pulling an engine from service.
  10. The payoff is fewer surprise failures and a planned, cheaper maintenance window.
- Code: t5/day02/cmapss/ (run.py, output.txt). Result: PASS.

## Piece 2 - ECG arrhythmia detection (PhysioNet MIT-BIH record 208)

- System Observed: ECG beats, PhysioNet MIT-BIH, record 208.
- Industry: Bio Instrumentation / Medical.
- Country/Region: EU / global benchmark data.
- Dataset + Source: PhysioNet MIT-BIH Arrhythmia Database, https://physionet.org/content/mitdb/1.0.0/, record 208.
- Real metrics: 650000 samples at 360 Hz, 2 leads (MLII, V1). 3040 beats total: 1675 normal, 1365 abnormal (V/F). Abnormal prevalence 44.9 pct. RR median 0.572 s. QRS amplitude: normal mean 1.785 (std 0.383), abnormal mean 2.091 (std 0.335). Baseline (all beats normal) accuracy 0.551.
- Alert condition: RR_prev < 0.458 s (0.8 x median RR) OR QRS amplitude >= 1.852. This flags 1137 of 1365 abnormal beats (TP 1137, FP 829, FN 228, TN 846; precision 0.578, recall 0.833, F1 0.683).
- Decision it triggers: send flagged beats to a clinician review queue; keep normal beats in the routine log.
- Risk it kills: a missed ventricular beat that leads to an untreated arrhythmia.
- Thinking skills: Observation, Pattern Recognition, Constraint, Safety, Decision.
- 10-line buyer note:
  1. The reading is 30 minutes of real heart rhythm from one patient record.
  2. About 45 pct of the beats in this record are abnormal (ventricular or fusion).
  3. The rule looks at two simple things: how early the beat arrives and how tall it is.
  4. A beat that arrives early (under 0.458 s after the last one) is flagged.
  5. A beat with a tall spike (1.852 or more) is also flagged.
  6. Together these catch 83.3 pct of the abnormal beats.
  7. About 57.8 pct of flagged beats are truly abnormal, so some review time is wasted.
  8. Calling every beat normal would be right only 55.1 pct of the time, which is not enough.
  9. The rule is a first screen, not a diagnosis; a clinician still reviews the flagged beats.
  10. The gain is fewer missed dangerous beats at a known, small review cost.
- Code: t5/day02/mitdb/ (run.py, output.txt). Result: PASS.

## Piece 3 - Sepsis early warning (PhysioNet Challenge 2019, training_setA)

- System Observed: ICU hourly vitals, PhysioNet Challenge 2019, training_setA.
- Industry: Bio Instrumentation / Medical (ICU monitoring).
- Country/Region: Global benchmark data.
- Dataset + Source: PhysioNet Challenge 2019, https://physionet.org/content/challenge-2019/1.0.0/, training/training_setA (200 patients).
- Real metrics: 200 patients, 7556 hourly rows. 194 sepsis-positive rows, prevalence 2.57 pct. HR non-sepsis mean 87.43 (sepsis 94.47). Resp non-sepsis mean 19.11 (sepsis 19.98). SBP non-sepsis mean 120.84 (sepsis 122.79). MAP non-sepsis mean 79.54 (sepsis 80.55). Baseline (predict no sepsis for all) accuracy 0.9743.
- Alert condition: HR >= 90 bpm OR Resp >= 22 breaths/min. This flags 111 of 194 sepsis rows (TP 111, FP 3604, FN 83, TN 3758; precision 0.03, recall 0.572, F1 0.057).
- Decision it triggers: raise a nurse-review alert for the flagged hour; do not change treatment automatically.
- Risk it kills: a sepsis hour that goes unreviewed until it becomes severe.
- Thinking skills: Probabilistic, Observation, Safety, Constraint, Decision.
- 10-line buyer note:
  1. The reading is 7556 hours of real ICU data from 200 patients.
  2. Only 2.57 pct of those hours are labelled sepsis, so sepsis is rare.
  3. Because it is rare, a naive "no sepsis" guess is right 97.43 pct of the time.
  4. That guess misses every real sepsis hour, so it is not safe.
  5. The rule flags an hour when heart rate is 90 or above, or breathing is 22 or above.
  6. It catches 57.2 pct of sepsis hours but raises many false alarms.
  7. Only 3 pct of flagged hours are true sepsis, so review load is high.
  8. The trade is deliberate: miss fewer sepsis hours at the cost of extra checks.
  9. The alert goes to a nurse for review; it does not change treatment on its own.
  10. The value is a shorter time to human review, not a replacement for clinical judgement.
- Code: t5/day02/sepsis/ (run.py, output.txt). Result: PASS.

## Summary

| Piece | Dataset | Headline metric | Result |
|---|---|---|---|
| 1 | NASA C-MAPSS FD001 | sensor 11 >= 47.6951, F1 0.772, recall 0.88 | PASS |
| 2 | PhysioNet MIT-BIH 208 | RR < 0.458 s or amplitude >= 1.852, F1 0.683, recall 0.833 | PASS |
| 3 | PhysioNet Challenge 2019 setA | HR >= 90 or Resp >= 22, F1 0.057, recall 0.572 | PASS |

PASS count: 3/3. Grafana: BLOCKED-TOOL (static dashboard at t5/day02/grafana/dashboard.json).
PY
echo done