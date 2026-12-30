"""Rat 9 without the days after its conditioning had stopped.

Rule, decided with Dr. Carp on 30 December 2026: days after conditioning had stopped do not count. The log of rat 9 says "Start HRdown" on
day 24 and "Stopped conditioning" 8 days later, and the recording went on for 12 more days. This script copies the trials before that entry
into data/processed/animal9s.zarr. The original file and the poster's results stay as they are, and both versions are reported.

Rat 10 has the same entry on the same day, but its log says that conditioning started again 21 days later. It is not changed here.

    python agents/conditioning_days.py
    python agents/heldout_replication.py --check 9 --new 9s        "new" is only the name of the option: the encoders were trained on rat 9

Prints numbers only, never signals.
"""
import sys
from pathlib import Path

import numpy as np
import zarr

STOP = 1149256364                                                    # "Stopped conditioning. Needs to set up another unit.", time in the log
SRC, OUT = Path("data/processed/animal9.zarr"), Path("data/processed/animal9s.zarr")


def main():
    if OUT.exists():
        sys.exit(f"STOP: {OUT} is already there")
    r = zarr.open(str(SRC), mode="r")
    time, day = np.asarray(r["time"]), np.asarray(r["day"])
    keep, n = time < STOP, len(time)
    if not 0 < keep.sum() < n or any(r[k].shape[0] != n for k in r.array_keys()):
        sys.exit("STOP: this file does not look like rat 9")
    w = zarr.open(str(OUT), mode="w")
    for k in r.array_keys():
        x = np.asarray(r[k])[keep]
        w.create_array(k, shape=x.shape, chunks=r[k].chunks, dtype=x.dtype)
        w[k][:] = x
    w.attrs.update(dict(r.attrs))
    print(f"rat 9: {keep.sum():,} of {n:,} trials are before conditioning stopped, days {day[keep].min()} to {day[keep].max()} of {day.min()} to {day.max()}")


if __name__ == "__main__":
    main()
