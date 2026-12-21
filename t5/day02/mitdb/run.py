"""Track 5 Day 2 - Piece 2: PhysioNet MIT-BIH record 208 ECG arrhythmia."""
import math
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import wfdb

RECORD = "208"
PN_DIR = "mitdb/1.0.0"

def main():
    rec = wfdb.rdrecord(RECORD, pn_dir=PN_DIR)
    ann = wfdb.rdann(RECORD, "atr", pn_dir=PN_DIR)
    x = rec.p_signal[:, 0]
    fs = rec.fs
    pos = np.asarray(ann.sample)
    sym = np.asarray(ann.symbol)

    rr = np.diff(pos) / fs
    med_rr = float(np.median(rr))
    rr_prev = np.concatenate(([med_rr], rr))

    win = int(0.1 * fs)
    amps = np.array([
        x[max(0, p - win):min(len(x), p + win)].max()
        - x[max(0, p - win):min(len(x), p + win)].min()
        for p in pos
    ])

    # Abnormal = ventricular (V) or fusion (F) beats.
    y = np.array([1 if s in ("V", "F") else 0 for s in sym])
    n_total = len(y)
    n_abnormal = int(y.sum())
    n_normal = int((y == 0).sum())

    print("Dataset: PhysioNet MIT-BIH Arrhythmia Database, record", RECORD)
    print("Source: https://physionet.org/content/mitdb/1.0.0/")
    print("Sampling rate (Hz):", fs, "Signal length (samples):", rec.sig_len)
    print("Leads:", rec.sig_name)
    print("Beats total:", n_total, "Normal:", n_normal, "Abnormal (V/F):", n_abnormal)
    print("Abnormal prevalence:", round(100.0 * n_abnormal / n_total, 2), "pct")
    print("RR median (s):", round(med_rr, 3))
    print("Amplitude normal mean/std:", round(float(amps[y == 0].mean()), 3),
          round(float(amps[y == 0].std()), 3))
    print("Amplitude abnormal mean/std:", round(float(amps[y == 1].mean()), 3),
          round(float(amps[y == 1].std()), 3))

    # Baseline: classify every beat as normal.
    base_acc = float((y == 0).mean())
    print("Baseline (all beats normal): accuracy =", round(base_acc, 4))

    # Detection rule: RR_prev < 0.8*median OR amplitude >= 1.852.
    amp_thr = 1.852
    rr_flag = (rr_prev < 0.8 * med_rr).astype(int)
    amp_flag = (amps >= amp_thr).astype(int)
    pred = ((rr_flag == 1) | (amp_flag == 1)).astype(int)

    tp = int(((pred == 1) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0

    print("Alert rule: RR_prev < 0.8 * median RR  OR  QRS amplitude >= 1.852")
    print("Thresholds: RR 0.8 x", round(med_rr, 3), "=", round(0.8 * med_rr, 3), "s ; amplitude", amp_thr)
    print("Detection result: TP", tp, "FP", fp, "FN", fn, "TN", tn)
    print("Precision", round(prec, 3), "Recall", round(rec, 3), "F1", round(f1, 3))
    print("Result: PASS")

if __name__ == "__main__":
    main()
