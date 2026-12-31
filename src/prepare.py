"""Build the frozen two-phase table from a pinned UCI 447 archive."""

import argparse, hashlib, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

SHA = "24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2"
HZ = {
    **{f"PS{i}": 100 for i in range(1, 7)},
    "EPS1": 100,
    "FS1": 10,
    "FS2": 10,
    **{f"TS{i}": 1 for i in range(1, 5)},
    "VS1": 1,
}


def build(path):
    if hashlib.file_digest(path.open("rb"), "sha256").hexdigest() != SHA:
        raise ValueError("Unexpected UCI release")
    with zipfile.ZipFile(path) as z:

        def read(name):
            with z.open(name + ".txt") as f:
                return pd.read_csv(f, sep="\t", header=None).to_numpy()

        y = read("profile")
        rows = dict(
            cycle=np.arange(1, 2206),
            run=np.cumsum(np.r_[True, (np.diff(y, axis=0) != 0).any(1)]),
            cooler=y[:, 0],
            acc=y[:, 3],
        )
        for name, hz in HZ.items():
            a = read(name)
            if a.shape != (2205, 60 * hz) or not np.isfinite(a).all():
                raise ValueError(name)
            s = a.reshape(2205, 60, hz).mean(2)
            rows[name + "_A"] = s[:, 1:9].mean(1)
            rows[name + "_B"] = s[:, 30:39].mean(1)
            if name == "PS1":
                pressure = s
            if name == "FS1":
                flow = s
        # R20 guarded decision at 31 s on complete, finite records
        rows["hidden"] = (
            ((pressure[:, 15:31] > 180) | (flow[:, 15:31] < 3)).any(1).astype(int)
        )
        rows["exit49"] = (
            ((pressure[:, 48] > 180) & (flow[:, 48] < 3))
            & ~((pressure[:, 49] > 180) & (flow[:, 49] < 3))
        ).astype(int)
        return pd.DataFrame(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("archive", type=Path)
    ap.add_argument("--out", default="data/phases.csv")
    args = ap.parse_args()
    build(args.archive).to_csv(args.out, index=False, float_format="%.14g")
