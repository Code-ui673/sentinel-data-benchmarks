"""Validate PTB-XL Feature Cohort and run a patient-grouped baseline.

Runtime: Python 3.11.9, numpy 1.26.4, pandas 2.2.3, pyarrow 24.0.0,
scikit-learn 1.9.0. Seed 21799. Preregistration SHA-256:
30c7f737f2a1648f0724c5ec9f6ffa13e8aea78c689c1c0dfc11695f9e5d9655
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
MEASUREMENT_PROTOCOL = '{\n  "product": "PTB-XL Feature Cohort",\n  "edition": "1.0",\n  "source_version": "1.0.3",\n  "source_doi": "10.13026/kfzx-aw45",\n  "sample_rate": 100,\n  "sample_count": 1000,\n  "expected_records": 21799,\n  "expected_patients": 18869,\n  "expected_folds": [2175, 2181, 2192, 2174, 2174, 2173, 2176, 2173, 2183, 2198],\n  "confidence_threshold_exclusive": 0,\n  "heart_rate_bounds": [25, 250],\n  "qrs_bounds_ms": [40, 200],\n  "qtc_bounds_ms": [250, 650],\n  "st_after_j_ms": 60,\n  "baseline_before_qrs_ms": 40,\n  "template_noise_half_width_ms": 100,\n  "detector_band_hz": [0.5, 35],\n  "detector_filter_order": 3,\n  "noise_floor_mv": 0.001,\n  "model_c": 1.0,\n  "model_max_iter": 1000,\n  "seed": 21799,\n  "bootstrap_replicates": 500,\n  "sample_per_fold": 100,\n  "reference_macro_auroc": 0.874,\n  "reference_half_width": 0.008,\n  "reference_neural_macro_auroc": 0.930,\n  "reference_neural_half_width": 0.006,\n  "comparison_close_tolerance": 0.03,\n  "prediction": "Retain all records. CD-positive median measured QRS exceeds CD-negative median. Model discriminates better than chance. A published waveform model can score higher. Missing measurements are retained and reported."\n}\n\r\n'
SPEC = json.loads(MEASUREMENT_PROTOCOL)
CLASSES = ["NORM", "MI", "STTC", "CD", "HYP"]


def read_tables(package):
    return {name: pd.read_parquet(package / f"{name}.parquet")
            for name in ("cohort", "features", "labels_binary")}


def validate(package, tables):
    meta, features, labels = (tables[k] for k in ("cohort", "features", "labels_binary"))
    cohort_size = SPEC["expected_records"]
    dictionary = pd.read_csv(package / "data_dictionary.csv", keep_default_na=False)
    assert list(dictionary) == ["table", "field", "type", "unit", "description", "source_field"]
    assert not dictionary.duplicated(["table", "field"]).any()
    dictionary_names = set()
    for name, frame in tables.items():
        assert len(frame) == cohort_size and frame.ecg_id.is_unique
        assert frame.ecg_id.notna().all() and frame.ecg_id.is_monotonic_increasing
        assert frame.ecg_id.tolist() == meta.ecg_id.tolist()
        schema = pq.read_schema(package / f"{name}.parquet")
        csv_dtypes = {"device": "string", "sex": "string", "signal_quality": "string", "split": "string"}
        csv = pd.read_csv(package / f"{name}.csv", dtype={k: v for k, v in csv_dtypes.items() if k in frame})
        assert list(csv) == list(frame) == schema.names
        for col in schema:
            dtype = dictionary.loc[dictionary.table.eq(name) & dictionary.field.eq(col.name), "type"]
            expected_type = f"list<{col.type.value_type}>" if pa.types.is_list(col.type) else str(col.type)
            assert dtype.tolist() == [expected_type], (name, col.name, dtype.tolist(), expected_type)
            expected = frame[col.name]
            observed = csv[col.name]
            if col.name in ("superclass", "diagnostic_class"):
                assert [json.loads(value) for value in observed] == expected.map(list).tolist()
            elif col.name == "recording_date":
                pd.testing.assert_series_equal(pd.to_datetime(observed).astype(expected.dtype),
                                               expected, check_dtype=False)
            elif pd.api.types.is_numeric_dtype(expected) or name == "features":
                assert np.allclose(pd.to_numeric(observed).to_numpy(dtype=float),
                                   pd.to_numeric(expected).to_numpy(dtype=float), equal_nan=True)
            else:
                pd.testing.assert_series_equal(observed.astype("string"),
                                               expected.astype("string"), check_dtype=False)
            dictionary_names.add((name, col.name))
    assert dictionary_names == set(zip(dictionary.table, dictionary.field))
    assert dictionary.description.str.strip().ne("").all()
    assert dictionary.source_field.str.strip().ne("").all()
    assert meta.patient_id.notna().all() and meta.patient_id.nunique() == SPEC["expected_patients"]
    assert meta.strat_fold.between(1, 10).all()
    assert meta.groupby("strat_fold").size().tolist() == SPEC["expected_folds"]
    assert meta.groupby("patient_id").strat_fold.nunique().max() == 1
    assert meta.groupby("patient_id").split.nunique().max() == 1
    assert np.array_equal(meta.split, np.select([meta.strat_fold <= 8, meta.strat_fold == 9],
                                                ["train", "val"], default="test"))
    assert set(meta.signal_quality) <= {"low", "human_validated", "not_human_validated"}
    assert labels[CLASSES].isin([0, 1]).all().all()
    for name in CLASSES:
        assert labels[name].tolist() == meta.superclass.map(lambda row: int(name in row)).tolist()
    assert meta.superclass.map(lambda row: len(row) == len(set(row)) and set(row) <= set(CLASSES)).all()
    assert meta.diagnostic_class.map(lambda row: len(row) == len(set(row))).all()

    checks = {
        "heart_rate_mean": SPEC["heart_rate_bounds"],
        "qrs_duration": SPEC["qrs_bounds_ms"],
        "qtc_bazett": SPEC["qtc_bounds_ms"],
        "qrs_axis": [-180, 180],
    }
    available = features.drop(columns=["ecg_id", "n_beats_detected"])
    assert available.notna().any().all(), "At least one feature has no observed values"
    assert meta.loc[available.isna().any(axis=1), "signal_quality"].eq("low").all()
    assert np.isfinite(available.select_dtypes(include="number").to_numpy()[available.select_dtypes(include="number").notna().to_numpy()]).all()
    for field, (lower, upper) in checks.items():
        assert features[field].dropna().between(lower, upper).all()
    for field in ["heart_rate_std", "rr_mean", "rr_std", "hrv_sdnn", "hrv_rmssd", "pr_interval",
                  "qt_interval", "n_beats_detected"]:
        assert features[field].dropna().ge(0).all()
    for field in available:
        if field.startswith("r_amp_"):
            assert available[field].dropna().ge(0).all()
        if field.startswith("s_amp_"):
            assert available[field].dropna().le(0).all()
    assert np.allclose(features.rr_std, features.hrv_sdnn, equal_nan=True)
    qt_rows = features.qtc_bazett.notna()
    assert (features.loc[qt_rows, ["rr_mean", "qt_interval"]] > 0).all().all()
    recomputed = features.loc[qt_rows, "qt_interval"] / np.sqrt(features.loc[qt_rows, "rr_mean"] / 1000)
    assert np.allclose(recomputed, features.loc[qt_rows, "qtc_bazett"])
    cd = features.loc[labels.CD.eq(1), "qrs_duration"].dropna()
    noncd = features.loc[labels.CD.eq(0), "qrs_duration"].dropna()
    assert cd.median() > noncd.median(), "Preregistered CD QRS direction check failed"
    return {
        "records": cohort_size, "patients": int(meta.patient_id.nunique()),
        "schema_fields": len(dictionary),
        "fold_counts": {str(k): int(v) for k, v in meta.groupby("strat_fold").size().items()},
        "split_counts": {k: int(v) for k, v in meta.split.value_counts().items()},
        "label_counts": {k: int(v) for k, v in labels[CLASSES].sum().items()},
        "records_without_positive_superclass": int(labels[CLASSES].sum(axis=1).eq(0).sum()),
        "multilabel_records": int(labels[CLASSES].sum(axis=1).gt(1).sum()),
        "missing_metadata": {k: int(v) for k, v in meta.isna().sum().items()},
        "missing_features": {k: int(v) for k, v in available.isna().sum().items()},
        "complete_feature_rows": int(available.notna().all(axis=1).sum()),
        "zero_detected_beats": int(features.n_beats_detected.eq(0).sum()),
        "cd_qrs_ms": [float(cd.median()), int(len(cd))],
        "no_cd_qrs_ms": [float(noncd.median()), int(len(noncd))],
        "quality_counts": {k: int(v) for k, v in meta.signal_quality.value_counts().items()},
    }


def comparison_verdict(score, reference, half_width):
    difference = score - reference
    if abs(difference) <= half_width:
        return "Match."
    if abs(difference) <= half_width + SPEC["comparison_close_tolerance"]:
        return "Close."
    if difference < 0:
        return "Lower."
    return "Off."


def fit_baseline(features, targets):
    return make_pipeline(
        SimpleImputer(strategy="median", keep_empty_features=True),
        StandardScaler(),
        OneVsRestClassifier(LogisticRegression(
            C=SPEC["model_c"], max_iter=SPEC["model_max_iter"], random_state=SPEC["seed"]
        )),
    ).fit(features, targets)


def metrics_for_fold(y, p, fold):
    rows = []
    for i, label in enumerate(CLASSES):
        rows.append({
            "fold": fold, "target": label, "records": len(y),
            "positives": int(sum(y[:, i])), "auroc": roc_auc_score(y[:, i], p[:, i]),
            "average_precision": average_precision_score(y[:, i], p[:, i]),
        })
    rows.append({
        "fold": fold, "target": "macro", "records": len(y), "positives": None,
        "auroc": roc_auc_score(y, p, average="macro"),
        "average_precision": average_precision_score(y, p, average="macro"),
    })
    return rows


def score_ci(y, p, patients):
    """Percentile 95% CI from resampling whole patients within the test fold."""
    patient_keys, groups = np.unique(patients, return_inverse=True)
    indices = [np.flatnonzero(groups == i) for i in range(len(patient_keys))]
    rng = np.random.default_rng(SPEC["seed"])
    aucs = []
    for _ in range(SPEC["bootstrap_replicates"]):
        sample = rng.integers(0, len(indices), len(indices))
        rows = np.concatenate([indices[i] for i in sample])
        if (y[rows].min(axis=0) == y[rows].max(axis=0)).any():
            continue
        aucs.append(roc_auc_score(y[rows], p[rows], average="macro"))
    return [float(x) for x in np.quantile(aucs, [0.025, 0.975])]


def benchmark(tables, output):
    meta, features, labels = (tables[k] for k in ("cohort", "features", "labels_binary"))
    has_label = labels[CLASSES].sum(axis=1).gt(0).to_numpy()
    x = features.drop(columns="ecg_id").to_numpy(dtype=float)
    y = labels[CLASSES].to_numpy(dtype=int)
    train = meta.strat_fold.le(8).to_numpy() & has_label
    model = fit_baseline(x[train], y[train])
    results = []
    for fold in (9, 10):
        use = meta.strat_fold.eq(fold).to_numpy() & has_label
        p = model.predict_proba(x[use])
        results.extend(metrics_for_fold(y[use], p, fold))
    folds = pd.DataFrame(results)
    folds["positives"] = folds.positives.astype("Int64")
    folds.to_parquet(output / "benchmark_results.parquet", index=False)
    test_scores = folds.loc[folds.fold.eq(10) & folds.target.eq("macro")].iloc[0]
    refs = [
        ("Wavelet+NN", SPEC["reference_macro_auroc"], SPEC["reference_half_width"]),
        ("ResNet1D-Wang", SPEC["reference_neural_macro_auroc"], SPEC["reference_neural_half_width"]),
    ]
    return {
        "train_records": int(train.sum()), "waveform_feature_count": x.shape[1],
        "test_macro_auc_interval": score_ci(y[use], p, meta.patient_id.to_numpy()[use]),
        "fold_scores": results,
        "comparisons": [
            {"method": name, "reference": value, "half_width": half,
             "verdict": comparison_verdict(test_scores.auroc, value, half),
             "delta": float(test_scores.auroc - value)}
            for name, value, half in refs
        ],
    }


def run(package, output):
    output.mkdir(parents=True, exist_ok=True)
    tables = read_tables(package)
    report = validate(package, tables)
    report["benchmark"] = benchmark(tables, output)
    report["preregistration_sha256"] = hashlib.sha256(MEASUREMENT_PROTOCOL.encode("utf-8")).hexdigest()
    (output / "validation_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "records", "patients", "split_counts", "label_counts", "cd_qrs_ms", "no_cd_qrs_ms",
        "quality_counts", "complete_feature_rows",
    )}), flush=True)
    print(json.dumps(report["benchmark"], indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE.parent / "DATASET", help="Directory of the three tables and dictionary")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    run(args.data, args.output)

