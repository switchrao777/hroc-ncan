"""Rats 1, 7 and 8: which days and which EEG channel count, and how to run them through the usual scripts.

Rules, fixed on 27 December 2026 from the lab's log files alone, before any of the three recordings was opened

  Rat 1, days     Its EEG was stored rectified and with a tenth of the amplification until day 57.8 (log: "increased amplification
                  on EEG channel (=2nd channel) from 1000 to 10000"). Everything before that entry is left out. Conditioning starts
                  on day 88.8 and the test 10 days earlier, so no tested day is lost.
  Rat 7, days     Everything after the log entry about broken wires in the neck (day 129.8 of 133) is left out.
  Rat 8, days     All days.

  Rats 7 and 8, channel. They have one EMG and six EEG channels, every other rat has one EEG channel.
  1. The main channel is the EEG channel with the largest average response to the nerve stimulus in the last 10 days before
     conditioning. Size of the response: highest minus lowest value of the average trace from 7 to 18 ms after the stimulus, the
     periods of its first two peaks (P1 and N1) in Boulay et al. 2015 (doi 10.1152/jn.00677.2014). Why: that paper found this
     response to be larger over the left hindlimb area, where the electrode of the other rats sits, than over the posterior
     cortex or the right side.
  2. Only channels that work can be chosen: their ongoing activity before the stimulus is between one quarter of and four times
     the median of the six channels.
  3. The rule never looks at the H-reflex, at a prediction or at anything after conditioning has started.
  4. The result of the rat is the result of its main channel. All other working channels run through the same scripts and are
     reported as extra. If the lab's notes name another electrode, its result is already there.
  5. If the first channel leads the second by less than 10%, or if another window (3 to 30 ms, 11 to 18 ms) picks a different
     channel, the output says so. The choice stays the same.

Added on 30 December 2026 at 16:12, after rats 7 and 8 were loaded and their channels picked, but before any test was run on either
  Trials       A trial without its second before the stimulus, or without its response, is left out. Rat 8 has one (trial 201838).
               With more than 0.1% of such trials the script stops.
  Days         In rats 7 and 8 the log says that conditioning was completed after 50 days (day 82.0 and day 69.1), but the recording went
               on in control mode. The main test keeps the rule above and uses these days too, as for rats 9 and 10, whose logs also have
               a "stopped conditioning" entry. The main channel is also run with the days until that entry only, under the name of
               the channel with an "s" (7c6s, 8c7s). Both are reported. The change of the reflex with conditioning is taken from the "s"
               version, because it compares the baseline with the last days of the recording.
  Channel      Rat 8: 8c7 leads 8c4 by 1%, and both other windows pick 8c4. By rule 5 the main channel stays 8c7, and 8c4 is reported.

Changed on 30 December 2026 in the evening, after the meeting with Dr. Carp, before any result of rat 7 or 8 had been seen here
  Days         Days after conditioning had stopped do not count. The result of rats 7 and 8 is now the "s" version (7c6s, 8c7s), and the
               version with all days is reported next to it. The same holds for rat 9: agents/conditioning_days.py. The rules for the
               channels do not change.

How it works: the big table stays as it is. Small databases with views show the existing scripts a normal rat with two channels:
"1" for rat 1, and "7c2" to "7c7", "8c2" to "8c7" for the six EEG channels. No existing script is changed, and no setting differs
from the other rats.

    python agents/last_three_rats.py load --animal 8 --dir FOLDER     moves the files into the database, no second copy
    python agents/last_three_rats.py pick --animal 8                  checks the layout and applies the channel rule
    python agents/last_three_rats.py run  --animal 8 --only-main      the usual steps for the main channel, all days and until conditioning stopped
    python agents/last_three_rats.py run  --animal 8                  the same for the other channels, finished ones are skipped

Prints and saves numbers only, never signals.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from scripts.convert import parse_phases
from scripts.load_animal import DATADIR, SOCK, TEMPL, sql

OUT = Path("outputs/heldout_replication/last_three")
UV, DAYS = 2.441406, 10
WINDOWS = {"7 to 18 ms": (7, 18), "3 to 30 ms": (3, 30), "11 to 18 ms": (11, 18)}     # the first one is the rule
RATS = {                                                                               # size: bytes of the data file on Google Drive
    "1": dict(size=4951868292, channels=2, first="increased amplification on EEG channel"),
    "7": dict(size=23389460104, channels=7, last="broken in the neck", stop="completed 50 days"),
    "8": dict(size=15719798084, channels=7, stop="completed 50 days"),
}


def dsn(name):
    return f"mysql+pymysql://root@localhost/emg_eeg_{name}?unix_socket={SOCK}"


def names(animal):
    n = RATS[animal]["channels"]
    return {2: animal} if n == 2 else {c: f"{animal}c{c}" for c in range(2, n + 1)}


def load(animal, folder):
    """Move (not copy) the files into the database and rebuild only the index. A normal repair would need the space three times."""
    if sql("SELECT 1") != "1":
        sys.exit("STOP: the database does not answer. Start MariaDB first.")
    raw, rat = f"emg_eeg_{animal}all", RATS[animal]
    sql(f"CREATE DATABASE IF NOT EXISTS {raw}")
    for kind, table in (("log", "log_data"), ("data", "channel_data")):
        there = DATADIR / raw / f"{table}.MYD"
        if there.exists() and there.stat().st_size > 1000:
            print(f"[load] {table} is already there")
            continue
        hits = [p for n in (f"emg-eeg{animal}-{kind}.MYD", f"emg-eeg-{animal}-{kind}.MYD") for p in Path(folder).expanduser().rglob(n)]
        if not hits:
            sys.exit(f"STOP: no {kind} file for rat {animal} in {folder}")
        size = hits[0].stat().st_size
        if kind == "data" and size != rat["size"]:
            sys.exit(f"STOP: {hits[0].name} has {size:,} bytes, not {rat['size']:,}. The download is not complete.")
        shutil.copy(TEMPL / f"emg-eeg-9-{kind}.frm", there.with_suffix(".frm"))
        shutil.move(str(hits[0]), there)
        print(f"[load] moved {hits[0].name} into the database ({size / 1e9:.1f} GB). Building the index ...", flush=True)
        sql("FLUSH TABLES")
        sql(f"REPAIR TABLE {table} QUICK USE_FRM", raw)                                # its closing message "Operation failed" is about the old file format
        print(f"[load] {table}: {int(sql(f'SELECT COUNT(*) FROM {table}', raw) or 0):,} rows")
    views(animal)


def views(animal):
    raw, rat = f"emg_eeg_{animal}all", RATS[animal]
    n = int(sql("SELECT nChannels FROM channel_data LIMIT 1", raw) or 0)
    if n != rat["channels"]:
        sys.exit(f"STOP: expected {rat['channels']} channels, the table says {n}")
    when = {}
    for key in ("first", "last", "stop"):
        if key in rat:
            t = sql(f"SELECT time FROM log_data WHERE type = 15 AND text LIKE '%{rat[key]}%' ORDER BY time LIMIT 1", raw)
            if not t.isdigit():
                sys.exit(f"STOP: the log entry '{rat[key]}' was not found")
            when[key] = f"time {'>=' if key == 'first' else '<'} {t}"
    total = int(sql("SELECT COUNT(*) FROM channel_data WHERE fragment = 1", raw) or 0)
    broken = [tuple(map(int, x.split("\t"))) for x in sql("SELECT seq, trial FROM channel_data WHERE fragment IN (0, 1) GROUP BY seq, trial HAVING COUNT(*) <> 2", raw).splitlines()]
    if len(broken) > total / 1000:
        sys.exit(f"STOP: {len(broken):,} of {total:,} trials lack the time before the stimulus or the response")
    if broken:
        print(f"[load] left out, because a part of the recording is missing: {len(broken)} trial(s), {', '.join(str(t) for _, t in broken[:20])}")
    rule = " AND ".join(["1", *(when[k] for k in ("first", "last") if k in when), *(f"NOT (seq = {q} AND trial = {t})" for q, t in broken)])
    for c, channel in names(animal).items():
        for name, where in ((channel, rule), *([(channel + "s", f"{rule} AND {when['stop']}")] if "stop" in when else [])):
            db = f"emg_eeg_{name}"
            sql(f"CREATE DATABASE IF NOT EXISTS {db}")
            sql(f"CREATE OR REPLACE VIEW {db}.log_data AS SELECT * FROM {raw}.log_data")
            data = "data" if n == 2 else f"CONCAT(SUBSTR(data, 1, 2 * nSamples), SUBSTR(data, 1 + {c - 1} * 2 * nSamples, 2 * nSamples))"
            sql(f"CREATE OR REPLACE VIEW {db}.channel_data AS SELECT seq, trial, fragment, time, timeFrac, trialType, 2 AS nChannels, nSamples, freq, "
                f"{data} AS data, extData FROM {raw}.channel_data WHERE {where}")
    count = lambda w: int(sql(f"SELECT COUNT(*) FROM channel_data WHERE fragment = 1 AND {w}", raw) or 0)
    print(f"[load] rat {animal}: {count(rule):,} of {total:,} trials are used, {n} channels, databases for {', '.join(names(animal).values())}")
    if "stop" in when:
        print(f"[load] until conditioning stopped: {count(rule + ' AND ' + when['stop']):,} trials, databases with an 's' at the end")


def pick(animal):
    from sqlalchemy import create_engine, text
    raw, first = create_engine(dsn(f"{animal}all")), next(iter(names(animal).values()))
    bounds, direction = parse_phases(raw)
    if len(bounds) < 2:
        sys.exit("STOP: the log does not say when conditioning starts")
    start, n = bounds[1][0], RATS[animal]["channels"]
    total, act, low, count = np.zeros((n, 150)), [], np.zeros(n), 0
    q = text("SELECT fragment, nSamples, data FROM channel_data WHERE time >= :a AND time < :b AND fragment IN (0, 1)")
    with raw.connect().execution_options(stream_results=True) as c:
        for i, (frag, ns, blob) in enumerate(c.execute(q, {"a": start - DAYS * 86400, "b": start})):
            a = np.frombuffer(blob, "<i2")
            if a.size != n * ns:
                sys.exit(f"STOP: a trial has {a.size} values, expected {n} channels x {ns}")
            a = a.reshape(n, ns)
            if frag == 1:
                total += a
                low += (a < 0).mean(1)
                count += 1
            elif i % 40 < 2:                                                          # every 20th trial is enough for a median
                act.append(a.std(1) * UV)
    if count < 1000:
        sys.exit(f"STOP: only {count} trials in the {DAYS} days before conditioning")
    low, act, avg = 100 * low / count, np.median(act, 0), total / count * UV
    works = (act >= np.median(act[1:]) / 4) & (act <= np.median(act[1:]) * 4)
    works[0] = False
    if low[0] > 1 or (low[works] < 2).any():
        sys.exit("STOP: channel 1 should be rectified EMG (no negative values) and the others not. Negative values in %: " + ", ".join(f"{v:.1f}" for v in low))
    ms = np.arange(150) / 5
    size = {w: np.ptp(avg[:, (ms >= lo) & (ms <= hi)], axis=1) for w, (lo, hi) in WINDOWS.items()}
    best = {w: int(np.argmax(np.where(works, s, -1))) for w, s in size.items()}
    main = best["7 to 18 ms"]
    label = [first if n == 2 else f"{animal}c{i + 1}" for i in range(n)]
    OUT.mkdir(parents=True, exist_ok=True)
    head = ["channel", "works", "ongoing_uV", *(f"response_uV_{w.replace(' ', '_')}" for w in WINDOWS), "main"]
    with (OUT / f"rat{animal}.csv").open("w", newline="") as f:
        csv.writer(f).writerows([head, *([label[i], int(works[i]), f"{act[i]:.1f}", *(f"{s[i]:.2f}" for s in size.values()), int(i == main)] for i in range(1, n))])
    print(f"rat {animal} ({direction}-conditioned), {count:,} trials in the {DAYS} days before conditioning, EMG rectified, EEG not")
    print(f"{'channel':9s}{'works':>7s}{'ongoing uV':>12s}" + "".join(f"{w:>14s}" for w in WINDOWS))
    for i in range(1, n):
        print(f"{label[i]:9s}{'yes' if works[i] else 'no':>7s}{act[i]:12.1f}" + "".join(f"{s[i]:14.2f}" for s in size.values()) + ("   <- main" if i == main else ""))
    order = np.sort(size["7 to 18 ms"][works])[::-1]
    notes = [f"the lead over the second channel is only {100 * (order[0] / order[1] - 1):.0f}%"] if len(order) > 1 and order[0] < 1.1 * order[1] else []
    notes += [f"{w} would pick {label[b]}" for w, b in best.items() if b != main]
    print("Clear choice." if not notes else "Note: " + "; ".join(notes) + ". The rule stands, but tell Suchith.")
    (OUT / f"rat{animal}.json").write_text(json.dumps({"main": label[main], "others": [label[i] for i in range(1, n) if works[i] and i != main],
                                                       "notes": notes, "trials": int(count), "decided": time.strftime("%Y-%m-%d %H:%M")}, indent=1))


def finished(name):
    import zarr
    z = Path(f"data/processed/animal{name}.zarr")
    return z.exists() and {"emg", "ecog", "day", "prestim_emg", "prestim_bands", "prestim_ecog_wave"} <= set(zarr.open(str(z), mode="r").array_keys())


def run(animal, only_main):
    if not (OUT / f"rat{animal}.json").exists():
        sys.exit("STOP: run 'pick' first")
    choice = json.loads((OUT / f"rat{animal}.json").read_text())
    main = [choice["main"]] + ([choice["main"] + "s"] if "stop" in RATS[animal] else [])
    for name in main + ([] if only_main else choice["others"]):
        if finished(name):
            print(f"[run] {name} is already finished")
            continue
        t, z = time.time(), f"data/processed/animal{name}.zarr"
        for cmd in (["scripts/run_animal.py", "--animal", name], ["scripts/add_prestim.py", "--dsn", dsn(name), "--zarr", z],
                    ["scripts/add_prestim_bands.py", "--dsn", dsn(name), "--zarr", z], ["scripts/add_prestim_wave.py", "--animal", name]):
            if subprocess.run([sys.executable, *cmd]).returncode:
                sys.exit(f"STOP: {cmd[0]} failed for {name}")
        print(f"[run] {name} finished in {time.time() - t:.0f} s", flush=True)
    print(f"Main channel: {choice['main']}. Next: python agents/heldout_replication.py --check 9 --new {main[-1]}" + (f" (the result of the rat), then the same with {main[0]} (all days)" if len(main) > 1 else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["load", "pick", "run"])
    ap.add_argument("--animal", required=True, choices=list(RATS))
    ap.add_argument("--dir", default=".", help="folder with the downloaded files")
    ap.add_argument("--only-main", action="store_true", help="skip the extra channels for now")
    args = ap.parse_args()
    {"load": lambda: load(args.animal, args.dir), "pick": lambda: pick(args.animal), "run": lambda: run(args.animal, args.only_main)}[args.step]()
