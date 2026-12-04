"""Frozen, one-time held-out evaluation. Never fit or tune on these scopes."""

import hashlib
import json
import os
from pathlib import Path
import platform
from time import perf_counter
import numpy as np
import pandas as pd
import psycopg
from sklearn.metrics import accuracy_score, confusion_matrix, roc_auc_score, roc_curve, precision_recall_curve
from app.detection.ml_model import load_verified
from app.detection.rules import detect
from app.services import redact


def metrics(y, scores, threshold):
    pred = np.asarray(scores) >= threshold
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()

    def ratio(a, b):
        return float(a / b) if b else None

    return dict(
        accuracy=float(accuracy_score(y, pred)),
        precision=ratio(tp, tp + fp),
        recall=ratio(tp, tp + fn),
        f1=ratio(2 * tp, 2 * tp + fp + fn),
        fpr=ratio(fp, fp + tn),
        fnr=ratio(fn, fn + tp),
        roc_auc=float(roc_auc_score(y, scores)) if len(set(y)) == 2 else None,
        tn=int(tn),
        fp=int(fp),
        fn=int(fn),
        tp=int(tp),
    )


def figures(out, scope, y, scores, report):
    os.environ.setdefault("MPLCONFIGDIR", str(Path(".tools/mplconfig").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for name in ("roc", "precision_recall"):
        fig, ax = plt.subplots(figsize=(6, 4))
        if len(set(y)) == 2:
            for mode, values in scores.items():
                if name == "roc":
                    x, v, _ = roc_curve(y, values)
                    ax.plot(x, v, label=mode)
                else:
                    p, r, _ = precision_recall_curve(y, values)
                    ax.plot(r, p, label=mode)
            ax.legend()
            ax.set_xlabel("False positive rate" if name == "roc" else "Recall")
            ax.set_ylabel("Recall" if name == "roc" else "Precision")
        else:
            ax.text(
                0.5, 0.5, "Unavailable: this scope contains one class", ha="center", va="center", wrap=True
            )
        ax.set_title(f'{scope} · n={len(y)} · {name.replace("_"," ")}')
        fig.tight_layout()
        fig.savefig(out / f"{scope}_{name}.png", dpi=150)
        plt.close(fig)
    rows = []
    for mode, result in report["baselines"].items():
        rows.append(
            {"mode": mode, **{k: result[k] for k in ("accuracy", "precision", "recall", "f1", "fpr", "fnr")}}
        )
        fig, ax = plt.subplots(figsize=(4, 3.5))
        matrix = np.array([[result["tn"], result["fp"]], [result["fn"], result["tp"]]])
        ax.imshow(matrix, cmap="Blues")
        for (r, c), v in np.ndenumerate(matrix):
            ax.text(c, r, str(v), ha="center", va="center", color="black")
        ax.set_xticks([0, 1], ["Pred benign", "Pred SQLi"])
        ax.set_yticks([0, 1], ["True benign", "True SQLi"])
        ax.set_title(f"{scope} · {mode} · n={len(y)}")
        fig.tight_layout()
        fig.savefig(out / f"{scope}_{mode}_confusion.png", dpi=150)
        plt.close(fig)
    ax = pd.DataFrame(rows).set_index("mode").plot.bar(figsize=(9, 4), ylim=(0, 1))
    ax.set_title(f"{scope} ablation · n={len(y)} · unavailable values omitted")
    ax.legend(ncol=3)
    plt.tight_layout()
    plt.savefig(out / f"{scope}_ablation.png", dpi=150)
    plt.close()


def main():
    meta = json.loads(Path("models/metadata.json").read_text())
    model = load_verified(Path("models/pipeline.joblib"), meta["artifact_sha256"])
    data = Path("data/processed/samples.parquet")
    assert hashlib.sha256(data.read_bytes()).hexdigest() == meta["data_hash"]
    frame = pd.read_parquet(data)
    out = Path("reports/metrics") / (meta["version"] + "-protocol2")
    if out.exists():
        raise SystemExit("Evaluation already exists; refusing to overwrite or retune held-out results")
    out.mkdir(parents=True)
    evaluation_plan = {
        "model": meta,
        "environment": platform.platform(),
        "seed": 42,
        "policy": "thresholds frozen before evaluating any test/heldout/adversarial rows",
        "fit_performed": False,
        "evaluation_protocol": "v2: validation-selected ML threshold; legacy fixed-0.5 baseline retained separately",
        "latency_policy": "loaded-model per-sample inference; deterministic sample up to 256 rows; excludes DB/network and model deserialization",
    }
    (out / "evaluation_plan.json").write_text(json.dumps(evaluation_plan, indent=2), encoding="utf-8")
    scopes = list(frame[frame.split.isin(["test", "heldout", "adversarial"])].groupby(["source_id", "split"]))
    from scripts.prevention import ATTACKS

    synthetic = pd.DataFrame(
        [
            {
                "payload": r["payload"],
                "is_sqli": int(r["category"] != "benign"),
                "category": r["category"],
                "row_id": f"fixture:{i}",
            }
            for i, r in enumerate(ATTACKS)
        ]
    )
    scopes.append((("D8", "SYNTHETIC_COVERAGE"), synthetic))
    summaries = []
    comparison = []
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as conn:
        for (source, split), group in scopes:
            group = group.reset_index(drop=True)
            scope = source + "_" + split
            print("Evaluating", scope, "n=", len(group), flush=True)
            y = group.is_sqli.to_numpy()
            rule = np.array([detect(p)["score"] for p in group.payload])
            ml = model.predict_proba(group.payload.tolist())[:, 1]
            cfg = meta["thresholds"]
            scores = {"rules": rule, "ml": ml, "combined": cfg["rule_weight"] * rule + cfg["ml_weight"] * ml}
            thresholds = {"rules": cfg.get("rules_flag", 0.35), "ml": cfg["ml_flag"], "combined": cfg["flag"]}
            latency = {name: [] for name in scores}
            indices = np.random.default_rng(42).choice(len(group), size=min(256, len(group)), replace=False)
            for i in indices:
                payload = group.iloc[i].payload
                started = perf_counter()
                rs = detect(payload)["score"]
                rt = (perf_counter() - started) * 1000
                started = perf_counter()
                ms = float(model.predict_proba([payload])[0, 1])
                mt = (perf_counter() - started) * 1000
                started = perf_counter()
                _ = cfg["rule_weight"] * rs + cfg["ml_weight"] * ms
                combine = (perf_counter() - started) * 1000
                latency["rules"].append(rt)
                latency["ml"].append(mt)
                latency["combined"].append(rt + mt + combine)
            report = {
                "scope": scope,
                "sources": [source],
                "run_id": meta["model_run_id"],
                "model_version": meta["version"],
                "data_hash": meta["data_hash"],
                "data_kind": "synthetic" if source == "D8" else "real",
                "label_basis": "generator"
                if source == "D8"
                else "source labels with deterministic sanitation"
                if source != "D4"
                else "normal context plus explicit SQLi structural evidence; not human verified",
                "n": len(group),
                "positive": int(y.sum()),
                "negative": int((y == 0).sum()),
                "baselines": {},
            }
            for mode, values in scores.items():
                result = metrics(y, values, thresholds[mode])
                prediction = values >= thresholds[mode]
                result["threshold"] = thresholds[mode]
                result["p50_ms"] = float(np.percentile(latency[mode], 50))
                result["p95_ms"] = float(np.percentile(latency[mode], 95))
                result["latency_sample_count"] = len(indices)
                result["per_category_recall"] = {
                    str(category): float(prediction[rows.index][rows.is_sqli.to_numpy() == 1].mean())
                    if (rows.is_sqli == 1).any()
                    else None
                    for category, rows in group.groupby("category")
                }
                for kind, mask in [
                    ("fp", (prediction == 1) & (y == 0)),
                    ("fn", (prediction == 0) & (y == 1)),
                ]:
                    errors = group.loc[mask, ["row_id", "category", "payload"]].head(20).copy()
                    errors["payload"] = errors.payload.map(redact)
                    errors["rule_score"] = rule[errors.index]
                    errors["ml_score"] = ml[errors.index]
                    errors["note"] = (
                        "Source-label mismatch: SQL-like legitimate syntax can trigger rules/ngrams"
                        if kind == "fp"
                        else "Source-label mismatch: absent rule signature or unfamiliar character pattern; label review remains necessary"
                    )
                    errors.to_csv(out / f"{scope}_{mode}_{kind}.csv", index=False)
                    result[kind + "_saved_count"] = len(errors)
                report["baselines"][mode] = result
                comparison.append(
                    {
                        "scope": scope,
                        "mode": mode,
                        "data_kind": report["data_kind"],
                        "n": len(group),
                        "positive": report["positive"],
                        "negative": report["negative"],
                        **{k: v for k, v in result.items() if not isinstance(v, dict)},
                    }
                )
                for metric, value in result.items():
                    if isinstance(value, (int, float)) or value is None:
                        conn.execute(
                            "insert into evaluation_metrics values(%s,%s,%s,%s) on conflict do nothing",
                            (meta["model_run_id"], scope, "v2_" + mode + "_" + metric, value),
                        )
            figures(out, scope, y, scores, report)
            (out / f"{scope}.json").write_text(
                json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
            )
            summaries.append(report)
    pd.DataFrame(comparison).to_csv(out / "comparison.csv", index=False)
    Path("reports/metrics/active.json").write_text(
        json.dumps(
            {
                "model_version": meta["version"],
                "evaluation_dir": out.as_posix(),
                "data_hash": meta["data_hash"],
                "scopes": summaries,
            },
            indent=2,
            allow_nan=False,
        ),
        encoding="utf-8",
    )
    print("Frozen evaluation complete:", out, "; no fit/tuning performed", flush=True)


if __name__ == "__main__":
    main()
