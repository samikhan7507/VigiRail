"""Anomaly detection on MetroPT-3 (UCI, CC BY 4.0), evaluated strictly in time order.

    python train_real.py path/to/metropt_1min.csv.gz

Fit: before 16 Mar 2020. Alarm threshold: 16-31 Mar. Test: 1 Apr onwards.
"""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Company failure reports, as listed on the UCI dataset page.
FAILURES = [("2020-04-18 00:00", "2020-04-18 23:59"), ("2020-05-29 23:30", "2020-05-30 06:00"),
            ("2020-06-05 10:00", "2020-06-07 14:30"), ("2020-07-15 14:30", "2020-07-15 19:00")]
WINDOW, PERSIST, QUANTILE = "30min", 30, 0.995


def features(df):
    roll = df.rolling(WINDOW, min_periods=15)
    spread = roll[["TP2", "Motor_current", "Oil_temperature"]].std().add_suffix("_std")
    return roll.mean().join(spread).dropna()


def alarms(score, limit):
    """Minutes where the score stayed above the limit for PERSIST minutes, grouped into episodes."""
    on = (score > limit).astype(float).rolling(f"{PERSIST}min").sum() >= PERSIST
    times = score.index[on]
    episodes = []
    for t in times:
        if episodes and t - episodes[-1][1] <= pd.Timedelta("6h"):
            episodes[-1][1] = t
        else:
            episodes.append([t, t])
    return episodes


def evaluate(score, limit):
    episodes, used, events = alarms(score, limit), set(), []
    for start, end in FAILURES:
        start, end = pd.Timestamp(start), pd.Timestamp(end)
        hits = [i for i, (a, b) in enumerate(episodes) if b >= start - pd.Timedelta("24h") and a <= end]
        used.update(hits)
        lead = None
        if hits:
            first = max(episodes[hits[0]][0], start - pd.Timedelta("24h"))
            lead = round((start - first).total_seconds() / 3600, 1)
        events.append({"start": str(start), "detected": bool(hits), "lead_hours": lead})
    days = score.index.normalize().nunique()
    false = len(episodes) - len(used)
    return {"detected": sum(e["detected"] for e in events), "total_failures": len(FAILURES),
            "false_alarms": false, "false_alarms_per_week": round(false / days * 7, 2), "events": events}


def main(path):
    df = pd.read_csv(path, compression="gzip", parse_dates=["timestamp"], index_col="timestamp").sort_index()
    x = features(df)
    fit, val, test = x[:"2020-03-15"], x["2020-03-16":"2020-03-31"], x["2020-04-01":]
    scaler = StandardScaler().fit(fit)
    z = scaler.transform
    forest = IsolationForest(n_estimators=200, random_state=42).fit(z(fit))
    pca = PCA(n_components=0.95).fit(z(fit))

    def pca_error(a):
        v = z(a)
        return ((v - pca.inverse_transform(pca.transform(v))) ** 2).mean(axis=1)

    scorers = {"Isolation forest": lambda a: -forest.score_samples(z(a)),
               "PCA reconstruction": pca_error,
               "Rule: compressor load time": lambda a: a["DV_eletric"].to_numpy()}
    report = {"dataset": "MetroPT-3 (UCI), 1-minute averages, CC BY 4.0", "test_from": "2020-04-01",
              "rows": len(df), "sklearn": sklearn.__version__, "models": {}, "series": {}}
    for name, fn in scorers.items():
        limit = min(float(pd.Series(fn(val), index=val.index).quantile(QUANTILE)), 0.99 if name.startswith("Rule") else float("inf"))
        score = pd.Series(fn(test), index=test.index)
        report["models"][name] = {"threshold": round(limit, 4), **evaluate(score, limit)}
        daily = (score / limit).resample("1D").quantile(0.95).dropna()
        report["series"][name] = [[str(d.date()), round(float(v), 2)] for d, v in daily.items()]
    out = Path(__file__).parent / "app" / "data"
    out.mkdir(exist_ok=True)
    (out / "metropt_report.json").write_text(json.dumps(report))
    joblib.dump({"scaler": scaler, "forest": forest, "pca": pca, "columns": list(x.columns)}, out / "metropt_model.joblib")
    print(json.dumps(report["models"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
