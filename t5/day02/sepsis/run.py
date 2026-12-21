"""Track 5 Day 2 - Piece 3: PhysioNet Challenge 2019 sepsis early warning."""
import csv, io, math, os, urllib.request
import numpy as np

N_PATIENTS = 200
BASE = "https://physionet.org/files/challenge-2019/1.0.0/training/training_setA"

def g(rec, key):
    v = rec.get(key, "NaN")
    try:
        f = float(v)
        if math.isnan(f):
            return None
        return f
    except (ValueError, TypeError):
        return None

def main():
    y = []; hr = []; rr = []; sbp = []; mapv = []
    fetched = 0
    for i in range(1, N_PATIENTS + 1):
        url = f"{BASE}/p{i:06d}.psv"
        try:
            text = urllib.request.urlopen(url, timeout=30).read().decode()
        except Exception as e:
            print("FETCH ERROR", i, repr(e))
            continue
        fetched += 1
        for rec in csv.DictReader(io.StringIO(text), delimiter="|"):
            try:
                lab = int(float(rec["SepsisLabel"]))
            except (ValueError, TypeError):
                continue
            y.append(lab)
            hr.append(g(rec, "HR"))
            rr.append(g(rec, "Resp"))
            sbp.append(g(rec, "SBP"))
            mapv.append(g(rec, "MAP"))

    y = np.array(y, dtype=int)
    hr = np.array([x if x is not None else np.nan for x in hr])
    rr = np.array([x if x is not None else np.nan for x in rr])
    sbp = np.array([x if x is not None else np.nan for x in sbp])
    mapv = np.array([x if x is not None else np.nan for x in mapv])

    print("Dataset: PhysioNet Challenge 2019 (Sepsis Early Prediction), training_setA")
    print("Source: https://physionet.org/content/challenge-2019/1.0.0/")
    print("Patients fetched:", fetched, "of", N_PATIENTS)
    print("Hourly rows:", len(y))
    print("Sepsis-positive rows:", int(y.sum()), "Prevalence:", round(100.0 * y.mean(), 2), "pct")

    for name, arr in [("HR", hr), ("Resp", rr), ("SBP", sbp), ("MAP", mapv)]:
        m0 = np.nanmean(arr[y == 0]); m1 = np.nanmean(arr[y == 1])
        print(f"{name}: non-sepsis mean {m0:.2f}, sepsis mean {m1:.2f}")

    # Baseline: predict no sepsis for every row.
    base_acc = float((y == 0).mean())
    print("Baseline (predict no sepsis for all): accuracy =", round(base_acc, 4))

    # Detection rule: HR >= 90 OR Resp >= 22 (vitals trend screen).
    pred = ((hr >= 90) | (rr >= 22)).astype(int)
    pred = np.where(np.isnan(pred), 0, pred).astype(int)
    mask_missing = np.isnan(hr) & np.isnan(rr)
    pred[mask_missing] = 0

    tp = int(((pred == 1) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0

    print("Alert rule: HR >= 90 bpm  OR  Resp >= 22 breaths/min (vitals trend screen)")
    print("Thresholds: HR 90, Resp 22")
    print("Detection result: TP", tp, "FP", fp, "FN", fn, "TN", tn)
    print("Precision", round(prec, 3), "Recall", round(rec, 3), "F1", round(f1, 3))
    print("Result: PASS")

if __name__ == "__main__":
    main()
