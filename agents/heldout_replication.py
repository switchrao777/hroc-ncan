"""Do the poster's results hold in rats the encoders never saw?

Rules, fixed on 23 Dec 2026 before this test was run on any new rat:
  1. The encoders stay frozen (outputs/latent_sweep/enc_*, trained on rats 9, 10, 11, 3, 4).
     Only each rat's own input scaling is fitted, with latent_sweep.py's recipe. It uses the
     brain signal alone, never the reflex.
  2. Test 1 is the poster's test, unchanged: embedding_coupling.py --control-onward, scored
     against the same data with the reflex shuffled inside each 5-day window.
  3. Test 2 also controls for time of day: each trial is paired with the reflex recorded at the
     same clock time 1 to 4 days away in the same window, which breaks only the trial-by-trial
     pairing. Corrected on 24 Dec 2026: the first version scored this null on fewer trials than
     the real data and with repeated partners, which gave false alarms on data with no true
     effect. Both sides now use the same trials, one partner each, and the same folds, and
     scores are averaged over 10 random splits, since one split moves the count by a few windows.
  4. "fast" is exploratory: both sides minus a running mean of +/-50 trials.
  5. Every processed rat is reported, whatever it shows.

Already seen before these rules were written: run_animal.py's standard output for rat 13,
which includes one related number (response window, phase-1 encoder), and tests 2 and 4 on
the five poster rats.

Before scoring a new rat it re-scores the poster rats named by --check and stops unless they
match the saved poster numbers. With only some of them on disk, name those.

No existing script is edited; this imports their functions. It prints and saves metrics only,
never signals. Outputs: outputs/heldout_replication/summary.csv and summary.txt

Needs outputs/latent_sweep/enc_post_k48.pt, enc_pre_k64.pt and enc_pre_spec_k64.pt, which
are not in git.

Usage:
  python agents/heldout_replication.py --new 13 14         # all five poster rats on disk
  python agents/heldout_replication.py --check 9           # only test the setup
  python agents/heldout_replication.py --check 9 --new 15
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from scipy import stats

from scripts.coupling_analysis import MIN_TRIALS, ridge_cv_r2
from scripts.embedding_coupling import control_onset, partition, within_block
from scripts.final_analysis import BLOCK_DAYS, design, residualise
from scripts.latent_sweep import (ANIMALS as POSTER_RATS, LABEL, OUT as SWEEP, encode_rows,
                                  fit_norm, load_model, prepare, zpath)
from scripts.reflex_measures import find_windows, measures

OUT = Path("outputs/heldout_replication")
SAVED = Path("outputs/embedding_coupling_control/summary.csv")
CAP = 40000                                  # latent_sweep.py --cap default
DAY = 86400.0
MAX_GAP = 300.0                              # s; a same-clock partner must be this close
REPEATS = 10                                 # random splits averaged in the same-clock test
FIELDS = ["animal", "group", "features", "trials", "windows", "r2", "shuffled",
          "above_shuffled", "clock_real", "same_clock", "clock_windows", "above_same_clock",
          "fast", "fast_shuffled", "above_fast_shuffled", "stim", "bg", "cortex", "unique"]


def zs(x):
    return (x - x.mean(0)) / (x.std(0) + 1e-8)


def own_norm(inp, r):
    """This rat's input scaling, by the recipe in latent_sweep.main (no reflex involved)."""
    rng = np.random.default_rng(42)
    ok = np.ones(r["day"].shape[0], bool) if inp == "post" else np.asarray(r["prestim_ok"])
    pool = np.where(ok)[0]
    return fit_norm(inp, prepare(inp, r, np.sort(rng.choice(pool, min(len(pool), CAP),
                                                            replace=False))))


def running_mean(x, half=50):
    c = np.cumsum(np.vstack([np.zeros((1, x.shape[1])), x]), 0)
    i = np.arange(len(x))
    lo, hi = np.maximum(i - half, 0), np.minimum(i + half + 1, len(x))
    return (c[hi] - c[lo]) / (hi - lo)[:, None]


def match(ta, tb, gap=MAX_GAP):
    """One-to-one partners between two sorted lists of times, at most `gap` seconds apart."""
    i = j = 0
    pairs = []
    while i < len(ta) and j < len(tb):
        if abs(ta[i] - tb[j]) <= gap:
            pairs.append((i, j))
            i, j = i + 1, j + 1
        elif ta[i] < tb[j]:
            i += 1
        else:
            j += 1
    return np.array(pairs, int).reshape(-1, 2).T


def clock_partners(t, k):
    """(i, j): trial j is at trial i's clock time, k days on, wrapping inside the window."""
    w = np.mod(t - t[0] + k * DAY, BLOCK_DAYS * DAY)
    order = np.argsort(w, kind="stable")
    i, j = match(w[order], t - t[0])
    return order[i], j


def clock_test(Z, y, t, rng):
    """Real and same-clock R2 on the same trials and folds, averaged over days and splits."""
    got = []
    for k in range(1, BLOCK_DAYS):
        i, j = clock_partners(t, k)
        if len(i) >= MIN_TRIALS:
            X, real, other = zs(Z[i]), zs(y[i]), zs(y[j])
            for seed in rng.integers(2 ** 32, size=REPEATS):
                got.append([ridge_cv_r2(X, v, rng=np.random.default_rng(seed))
                            for v in (real, other)])
    return np.mean(got, 0) if got else np.array([np.nan, np.nan])


def stricter(F, M, pre, H, day, t, seed=42):
    """Per window: real and same-clock R2 on the same trials, then fast R2 and its shuffle."""
    rng, rows = np.random.default_rng(seed), []
    block = (day // BLOCK_DAYS).astype(np.int64)
    for b in sorted(set(block.tolist())):
        sel = np.where(block == b)[0]
        if len(sel) < MIN_TRIALS:
            continue
        sel = sel[np.argsort(t[sel], kind="stable")]
        X = design(M[sel], pre[sel])
        y, Z, tt = zs(residualise(H[sel], X)), zs(residualise(F[sel], X)), t[sel]
        yf, Zf = zs(y - running_mean(y[:, None])[:, 0]), zs(Z - running_mean(Z))
        rows.append((*clock_test(Z, y, tt, rng),
                     ridge_cv_r2(Zf, yf, rng=rng), ridge_cv_r2(Zf, rng.permutation(yf), rng=rng)))
    return np.array(rows)


def one_rat(a, group, sets, models, choice, dev):
    import zarr
    r = zarr.open(zpath(a), mode="r")
    emg, day = np.asarray(r["emg"]), np.asarray(r["day"])
    m_sl, h_sl, *_ = find_windows(emg)
    M, H, bg = measures(emg, m_sl, h_sl)
    keep = (M > 3 * bg) & np.asarray(r["prestim_ok"])
    keep &= day >= control_onset(day, np.asarray(r["phase"]))
    idx = np.where(keep)[0]
    M, H, day = M[idx], H[idx], day[idx]
    pre, t = np.asarray(r["prestim_emg"])[idx], np.asarray(r["time"])[idx].astype(float)
    rows = []
    for s in sets:
        F = (np.asarray(r["prestim_bands"])[idx] if s == "bands"
             else encode_rows(s, r, idx, own_norm(s, r), models[s], dev))
        r2, nl = within_block(F, M, pre, H, day)
        q, p = stricter(F, M, pre, H, day, t), partition(F, M, pre, H, day)
        ok = np.isfinite(q[:, 1])
        rows.append(dict(zip(FIELDS, [
            a, group, s, len(idx), len(r2), np.nanmean(r2), np.nanmean(nl), int((r2 > nl).sum()),
            np.nanmean(q[:, 0]), np.nanmean(q[:, 1]), int(ok.sum()), int((q[ok, 0] > q[ok, 1]).sum()),
            np.nanmean(q[:, 2]), np.nanmean(q[:, 3]), int((q[:, 2] > q[:, 3]).sum()),
            p["stim"], p["bg"], p["cortex"], p["unique"]])))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", nargs="*", default=[], help="rats the encoders never saw")
    ap.add_argument("--check", nargs="+", default=POSTER_RATS, choices=POSTER_RATS,
                    help="poster rats to re-score first; they must match the saved numbers")
    args = ap.parse_args()
    if set(args.new) & set(POSTER_RATS):
        ap.error("the encoders were trained on rats " + ", ".join(POSTER_RATS))
    from src.utils.seed import get_device
    dev = get_device()
    choice = json.loads((SWEEP / "choice.json").read_text())
    sets = [s for s in LABEL if s in choice] + ["bands"]
    models = {s: load_model(s, choice[s], dev) for s in sets if s != "bands"}
    OUT.mkdir(parents=True, exist_ok=True)

    with SAVED.open() as f:
        saved = {(x["animal"], x["features"]): x for x in csv.DictReader(f)}
    rows, worst, same = [], 0.0, True
    for a in args.check:
        rows += one_rat(a, "poster", sets, models, choice, dev)
        for x in rows[-len(sets):]:
            ref = saved[(a, x["features"])]
            worst = max(worst, abs(float(ref["r2"]) - x["r2"]))
            same &= int(ref["windows"]) == x["windows"]
    L = [f"Poster rats {', '.join(args.check)} re-scored: largest R2 difference {worst:.4f}, "
         f"window counts {'identical' if same else 'DIFFERENT'}"]
    print(L[0], flush=True)
    if worst > 0.002 or not same:
        sys.exit("STOP: this does not reproduce the poster, so new rats are not scored")
    if not args.new:
        return
    for a in args.new:
        rows += one_rat(a, "new", sets, models, choice, dev)

    name = dict(LABEL, bands="1 s before, 6 band powers")
    L += ["", f"{'features':27s}{'rat':>5s}{'R2':>9s}{'shuffled':>10s}{'above':>8s}{'p':>9s}"
              f"{'same clock':>12s}{'above':>8s}{'p':>9s}{'fast':>9s}{'shuffled':>10s}"]
    sign = lambda k, n: stats.binomtest(k, n, 0.5, alternative="greater").pvalue if n else np.nan
    for s in sets:
        for x in [q for q in rows if q["features"] == s and q["group"] == "new"]:
            L.append(f"{name[s]:27s}{'A' + x['animal']:>5s}{x['r2']:9.4f}{x['shuffled']:10.4f}"
                     f"{x['above_shuffled']:>4d}/{x['windows']:<3d}"
                     f"{sign(x['above_shuffled'], x['windows']):9.4f}{x['same_clock']:12.4f}"
                     f"{x['above_same_clock']:>4d}/{x['clock_windows']:<3d}"
                     f"{sign(x['above_same_clock'], x['clock_windows']):9.4f}"
                     f"{x['fast']:9.4f}{x['fast_shuffled']:10.4f}")
    L += ["", "p: one-sided sign test over that rat's windows."]
    together = set(args.check) == set(POSTER_RATS)
    if together:
        L += ["", "All rats together, rat = unit (the poster rats trained the encoders, so this "
              "is not an independent test):"]
    for s in sets if together else []:
        x = [q for q in rows if q["features"] == s]
        for label, d in (("real - shuffled", [q["r2"] - q["shuffled"] for q in x]),
                         ("real - same clock", [q["clock_real"] - q["same_clock"] for q in x]),
                         ("fast - shuffled", [q["fast"] - q["fast_shuffled"] for q in x])):
            d = np.array(d)
            t = stats.ttest_1samp(d, 0.0)
            L.append(f"  {name[s]:27s}{label:19s}mean {d.mean():+.4f}  t({len(d) - 1})="
                     f"{t.statistic:5.2f}  p={t.pvalue:.3f}  positive in {(d > 0).sum()}/{len(d)}")
    text = "\n".join(L)
    print("\n".join(L[1:]))
    (OUT / "summary.txt").write_text(text + "\n")
    with (OUT / "summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows([{k: (f"{v:.5f}" if isinstance(v, float) else v) for k, v in x.items()}
                     for x in rows])
    print(f"\nsaved -> {OUT}/summary.csv, summary.txt")


if __name__ == "__main__":
    main()
