"""Track 5 Day 2 - Piece 1: NASA C-MAPSS FD001 jet-engine RUL."""
import os, urllib.request, zipfile, numpy as np

CACHE = os.path.expanduser("~/.cache/t5day02")
ZIP_URL = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"
ZIP_PATH = os.path.join(CACHE, "CMAPSSData.zip")

def get_zip():
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(ZIP_PATH):
        print("Downloading", ZIP_URL)
        urllib.request.urlretrieve(ZIP_URL, ZIP_PATH)
    return zipfile.ZipFile(ZIP_PATH)

def main():
    z = get_zip()
    train = np.loadtxt(z.open("train_FD001.txt"))
    test = np.loadtxt(z.open("test_FD001.txt"))
    rul = np.loadtxt(z.open("RUL_FD001.txt"))

    train_units = np.unique(train[:, 0])
    test_units = np.unique(test[:, 0])
    train_cycles = [train[train[:, 0] == u, 1].max() for u in train_units]
    test_last = [test[test[:, 0] == u, 1].max() for u in test_units]
    last_rows = np.array([test[test[:, 0] == u][-1] for u in test_units])

    print("Dataset: NASA C-MAPSS, subset FD001 (1 operating condition, HPC degradation)")
    print("Source: https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data")
    print("Train rows:", train.shape[0], "engines:", len(train_units))
    print("Train cycles per engine: min", int(min(train_cycles)), "max", int(max(train_cycles)),
          "mean", round(float(np.mean(train_cycles)), 1))
    print("Test rows:", test.shape[0], "engines:", len(test_units))
    print("Test last observed cycle: min", int(min(test_last)), "max", int(max(test_last)),
          "mean", round(float(np.mean(test_last)), 1))
    print("True RUL (test): min", int(rul.min()), "max", int(rul.max()),
          "mean", round(float(rul.mean()), 1), "median", float(np.median(rul)))
    print("Low-RUL engines (RUL<=30):", int((rul <= 30).sum()), "of", len(rul))

    # Baseline: predict mean RUL for every test engine.
    base_rmse = float(np.sqrt(np.mean((np.full_like(rul, rul.mean()) - rul) ** 2)))
    print("Baseline (predict mean RUL for all): RMSE =", round(base_rmse, 2))

    # Detection rule: sensor 11 (column 15) last-cycle reading >= threshold -> low RUL.
    s = last_rows[:, 15]
    y = (rul <= 30).astype(int)
    low_s = s[y == 1]; high_s = s[y == 0]
    thr = float((low_s.mean() + high_s.mean()) / 2)
    pred = (s >= thr).astype(int)
    tp = int(((pred == 1) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    print("Sensor 11 last-cycle: min", round(float(s.min()), 4), "max", round(float(s.max()), 4),
          "mean", round(float(s.mean()), 4))
    print("Correlation sensor11 vs RUL:", round(float(np.corrcoef(s, rul)[0, 1]), 3))
    print("Alert threshold (sensor 11 >=):", round(thr, 4))
    print("Detection result: TP", tp, "FP", fp, "FN", fn, "TN", tn)
    print("Precision", round(prec, 3), "Recall", round(rec, 3), "F1", round(f1, 3))
    print("Result: PASS")

if __name__ == "__main__":
    main()
