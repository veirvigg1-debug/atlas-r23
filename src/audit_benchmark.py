"""Frozen state detection with disjoint reference fitting, calibration and testing."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import StratifiedKFold, GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from prepare import HZ


def columns(view):
    return [
        f"{sensor}_{phase}"
        for sensor in (["EPS1"] if view == "power" else HZ)
        for phase in ("A", "B")
    ]


def splits(df, seed):
    y = df.hidden.to_numpy()
    cv = StratifiedKFold(3, shuffle=True, random_state=seed)
    for i, (_, te) in enumerate(cv.split(df, y), 1):
        yield "random", i, te
    for cooler in (3, 20, 100):
        yield "cooler", cooler, np.flatnonzero(df.cooler.to_numpy() == cooler)


def reference(df, te, seed):
    candidates = np.flatnonzero(df.hidden.to_numpy() == 0)
    ref = np.setdiff1d(candidates, te)
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=seed)
    a, b = next(splitter.split(ref, groups=df.run.to_numpy()[ref]))
    return ref[a], ref[b]


def scores(train, query, seed):
    scale = StandardScaler().fit(train)
    x = scale.transform(train)
    z = scale.transform(query)
    yield "threshold", np.max(abs(z), axis=1)
    forest = IsolationForest(n_estimators=200, random_state=seed, n_jobs=1).fit(x)
    yield "IF", -forest.score_samples(z)
    pca = PCA(n_components=x.shape[1] // 2, svd_solver="full").fit(x)
    yield "PCA", np.mean((z - pca.inverse_transform(pca.transform(z))) ** 2, axis=1)


def metrics(g):
    y = g.hidden.to_numpy(bool)
    alarm = g.alarm.to_numpy(bool)
    tp, fp, tn, fn = [
        int(v.sum()) for v in (alarm & y, alarm & ~y, ~alarm & ~y, ~alarm & y)
    ]

    def rate(a, n):
        return a / n if n else np.nan

    return dict(
        tp=tp,
        fp=fp,
        tn=tn,
        fn=fn,
        fnr=rate(fn, fn + tp),
        far=rate(fp, fp + tn),
        precision=rate(tp, tp + fp),
        recall=rate(tp, tp + fn),
    )


def summarize(pred, keys):
    return pd.DataFrame(
        [dict(zip(keys, k), **metrics(g)) for k, g in pred.groupby(keys, sort=False)]
    )


def run(df, seed=23091):
    if (
        len(df) != 2205
        or not np.array_equal(df.cycle, np.arange(1, 2206))
        or not np.isfinite(df.to_numpy()).all()
        or not df.hidden.isin([0, 1]).all()
    ):
        raise ValueError("Invalid ordered phase table")
    outputs = []
    ledger = []
    with threadpool_limits(limits=1):
        for scheme, fold, te in splits(df, seed):
            fit, cal = reference(df, te, seed)
            role = np.full(len(df), "excluded", dtype=object)
            role[fit] = "fit"
            role[cal] = "calibrate"
            role[te] = "test"
            ledger.append(
                df[["cycle", "run", "cooler"]].assign(
                    split=scheme, fold=fold, role=role
                )
            )
            for view in ("power", "full"):
                x = df[columns(view)].to_numpy()
                for name, s in scores(x[fit], x[np.r_[cal, te]], seed):
                    limit = np.quantile(s[: len(cal)], 0.95, method="higher")
                    test = s[len(cal) :]
                    outputs.append(
                        df.iloc[te][["cycle", "run", "cooler", "hidden"]].assign(
                            split=scheme,
                            fold=fold,
                            view=view,
                            model=name,
                            score=test,
                            limit=limit,
                            alarm=(test > limit).astype(int),
                        )
                    )
    return pd.concat(outputs, ignore_index=True), pd.concat(ledger, ignore_index=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", default="data/phases.csv")
    ap.add_argument("--out", type=Path, default=Path("reports"))
    ap.add_argument("--seed", type=int, default=23091)
    args = ap.parse_args()
    pred, ledger = run(pd.read_csv(args.csv), args.seed)
    args.out.mkdir(exist_ok=True, parents=True)
    keys = ["split", "view", "model"]
    pooled = summarize(pred, keys)
    for name, table in [
        ("predictions", pred),
        ("roles", ledger),
        ("metrics", pooled),
        ("by_fold", summarize(pred, keys + ["fold"])),
        ("by_cooler", summarize(pred, keys + ["cooler"])),
    ]:
        table.assign(seed=args.seed).to_csv(
            args.out / (name + ".csv"), index=False, na_rep="NA"
        )
    print(pooled.to_string(index=False))
