#!/usr/bin/env python3
"""
HD-MTX Clearance and Rescue Timing Cohort - validation and benchmark script.

Reproduces every number in the validation report from the delivered tables.
Run:   python benchmark_script.py [path_to_tables_folder] [output_parquet]
Needs: pandas, numpy, pyarrow, scikit-learn.

Seed (train/test split and boosting):   20261225
Reference run: Python 3.13, pandas 3.0, numpy 2.4, scikit-learn 1.9.1, pyarrow 24.0
The trajectory file is read in streaming mode (one row group at a time), so the
full 620 MB file never has to fit in memory. If it is absent the trajectory
checks are reported as SKIPPED.
"""
import sys, os, json, platform
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 20261225
HERE = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "DATASET")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "benchmark_results.parquet")
BR = ["A_standard", "B_no_rescue", "C_gluc_early", "D_gluc_late"]
rows = []

def add(section, cid, name, expected, observed, status, note=""):
    rows.append(dict(section=section, id=cid, name=name, expected=str(expected),
                     observed=str(observed), status=status, note=note))

def ok(c): return "PASS" if c else "FAIL"

P = pd.read_parquet(os.path.join(D, "patients.parquet"))
E = pd.read_parquet(os.path.join(D, "truth_events.parquet"))
O = pd.read_parquet(os.path.join(D, "outcomes.parquet"))
OB = pd.read_parquet(os.path.join(D, "observed_concentrations.parquet"))
IV = pd.read_parquet(os.path.join(D, "interventions.parquet"))

# ---------------- structure ----------------
add("structure", "S01", "patients rows", 20000, len(P), ok(len(P) == 20000))
for nm, df in [("truth_events", E), ("outcomes", O), ("interventions", IV)]:
    add("structure", "S02", f"{nm} rows = patients x 4 branches", 80000, len(df), ok(len(df) == 80000))
add("structure", "S03", "observed_concentrations rows = patients x 4 branches x 6 times", 480000, len(OB), ok(len(OB) == 480000))
add("structure", "S04", "patient_id unique and contiguous 0..19999", "True", bool((P.patient_id.values == np.arange(20000)).all()), ok((P.patient_id.values == np.arange(20000)).all()))
for nm, df in [("truth_events", E), ("outcomes", O), ("interventions", IV)]:
    g = df.groupby("patient_id").branch.nunique()
    add("structure", "S05", f"{nm}: four distinct branches per patient", 4, int(g.min()), ok((g == 4).all()))
add("structure", "S06", "no missing values in patients, truth_events, outcomes", 0,
    int(P.isna().sum().sum() + E.isna().sum().sum() + O.isna().sum().sum()),
    ok(P.isna().sum().sum() + E.isna().sum().sum() + O.isna().sum().sum() == 0))
add("structure", "S07", "no missing concentrations in observed_concentrations", 0, int(OB.concentration_umol_L.isna().sum()), ok(OB.concentration_umol_L.isna().sum() == 0))

# ---------------- physical ranges ----------------
add("physics", "P01", "all PK parameters > 0", "True", bool((P[["CL0_L_h","V1_L","Q2_L_h","V2_L","Q3_L_h","V3_L","BSA_m2","f_BSA","dose_umol","dose_g"]] > 0).all().all()), ok((P[["CL0_L_h","V1_L","Q2_L_h","V2_L","Q3_L_h","V3_L","BSA_m2","f_BSA","dose_umol","dose_g"]] > 0).all().all()))
dg = (P.dose_g - 12 * P.BSA_m2).abs().max()
add("physics", "P02", "dose_g = 12 g/m2 x BSA (max abs error, g)", "<= 0.01", f"{dg:.4f}", ok(dg <= 0.01))
du = (P.dose_umol - P.dose_g * 1e6 / 454.44 * 1.0).abs() / P.dose_umol
add("physics", "P03", "dose_umol = dose_g / 454.44 g/mol (max rel. error)", "<= 1e-3", f"{du.max():.2e}", ok(du.max() <= 1e-3))
fb = (P.f_BSA - P.BSA_m2 / 1.73).abs().max()
add("physics", "P04", "f_BSA = BSA / 1.73 (max abs error)", "<= 0.001", f"{fb:.4f}", ok(fb <= 1e-3))
add("physics", "P05", "f_ddi equals 1.0 for every patient", "True", bool((P.f_ddi == 1.0).all()), ok((P.f_ddi == 1.0).all()), "interaction factor is a constant in this build")
add("physics", "P06", "K_nadir within (0, 1]", "True", bool(((O.K_nadir > 0) & (O.K_nadir <= 1)).all()), ok(((O.K_nadir > 0) & (O.K_nadir <= 1)).all()))
add("physics", "P07", "peak concentration > 0 and AUC > 0", "True", bool(((O.peak_concentration_umol_L > 0) & (O.auc_umol_h_L > 0)).all()), ok(((O.peak_concentration_umol_L > 0) & (O.auc_umol_h_L > 0)).all()))
add("physics", "P08", "observed concentrations >= 0", "True", bool((OB.concentration_umol_L >= 0).all()), ok((OB.concentration_umol_L >= 0).all()))
add("physics", "P09", "aki_stage in {0,1,2,3}", "True", bool(O.aki_stage.isin([0,1,2,3]).all()), ok(O.aki_stage.isin([0,1,2,3]).all()))

# ---------------- consistency of labels ----------------
m = E.merge(O[["patient_id","branch","delayed_elimination","K_nadir","aki_stage","auc_umol_h_L"]], on=["patient_id","branch"], suffixes=("","_o"))
add("labels", "L01", "delayed_elimination identical in truth_events and outcomes", 0, int((m.delayed_elimination != m.delayed_elimination_o).sum()), ok((m.delayed_elimination == m.delayed_elimination_o).all()))
add("labels", "L02", "delayed_elimination = delayed_48h OR delayed_72h", 0, int((m.delayed_elimination != (m.delayed_48h | m.delayed_72h)).sum()), ok((m.delayed_elimination == (m.delayed_48h | m.delayed_72h)).all()))
add("labels", "L03", "delayed_48h implies delayed_72h in every row", "True", bool((~m.delayed_48h | m.delayed_72h).all()), ok((~m.delayed_48h | m.delayed_72h).all()), "the 72 h criterion contains the 48 h criterion in this cohort")
add("labels", "L04", "K_min (events) equals K_nadir (outcomes)", 0, int((m.K_min - m.K_nadir).abs().gt(1e-9).sum()), ok((m.K_min - m.K_nadir).abs().le(1e-9).all()))
kk = m.K_nadir.values
exp = np.where(kk >= .75, 0, np.where(kk >= .5, 1, np.where(kk >= .33, 2, 3)))
add("labels", "L05", "aki_stage follows K_nadir cut-offs 0.75 / 0.50 / 0.33", 0, int((exp != m.aki_stage.values).sum()), ok((exp == m.aki_stage.values).all()))
add("labels", "L06", "renal_recovery_needed equals (aki_stage >= 1)", 0, int((O.renal_recovery_needed != (O.aki_stage >= 1)).sum()), ok((O.renal_recovery_needed == (O.aki_stage >= 1)).all()))
add("labels", "L07", "glucarpidase flag only in branches C and D", "True",
    bool(IV.groupby("branch").glucarpidase.all().to_dict() == {"A_standard": False, "B_no_rescue": False, "C_gluc_early": True, "D_gluc_late": True} or
         (IV.groupby("branch").glucarpidase.any().to_dict() == {"A_standard": False, "B_no_rescue": False, "C_gluc_early": True, "D_gluc_late": True})),
    ok(IV.groupby("branch").glucarpidase.any().to_dict() == {"A_standard": False, "B_no_rescue": False, "C_gluc_early": True, "D_gluc_late": True}))
tt = IV[IV.glucarpidase].groupby("branch").glucarpidase_time_h.agg(["min", "max"])
add("labels", "L08", "glucarpidase time = 24 h (C) and 48 h (D)", "24 / 48", f"{tt.loc['C_gluc_early','min']:.0f} / {tt.loc['D_gluc_late','min']:.0f}",
    ok(tt.loc["C_gluc_early"].eq(24).all() and tt.loc["D_gluc_late"].eq(48).all()))

# ---------------- counterfactual structure ----------------
a = O[O.branch == "A_standard"].set_index("patient_id").drop(columns="branch")
b = O[O.branch == "B_no_rescue"].set_index("patient_id").drop(columns="branch")
same = bool((a.values == b.values).all())
add("counterfactual", "C01", "branch A and branch B outcomes identical", "reported as found", "identical" if same else "different",
    "INFO", "leucovorin is a label in this build and has no kinetic effect, so A and B carry the same physics")
ob = OB.pivot_table(index=["patient_id", "time_h"], columns="branch", values="concentration_umol_L")
add("counterfactual", "C02", "observed concentrations identical in A and B", "reported as found", "identical" if np.allclose(ob.A_standard, ob.B_no_rescue, rtol=0, atol=0) else "different", "INFO")
for br in ["C_gluc_early", "D_gluc_late"]:
    t0 = 24.0 if br == "C_gluc_early" else 48.0
    pre = OB[OB.time_h < t0 - 1e-9].pivot_table(index=["patient_id", "time_h"], columns="branch", values="concentration_umol_L")
    if len(pre):
        same_pre = bool(np.allclose(pre[br], pre["A_standard"], rtol=1e-9, atol=1e-9))
        add("counterfactual", "C03", f"{br}: observed concentrations before the rescue time equal branch A", "True", same_pre, ok(same_pre))
    else:
        add("counterfactual", "C03", f"{br}: observed concentrations before the rescue time equal branch A", "n/a", "no observation time before the rescue", "INFO")
    at = OB[np.isclose(OB.time_h, t0)].pivot_table(index="patient_id", columns="branch", values="concentration_umol_L")
    ratio = float((at[br] / at["A_standard"]).median())
    add("counterfactual", "C04", f"{br}: median ratio of concentration at {t0:.0f} h to branch A", "1.00 if untouched", f"{ratio:.4f}", "INFO",
        "the integration step that ends at the rescue time already contains the enzyme term, see the defects table")
for br in ["C_gluc_early", "D_gluc_late"]:
    x = E[E.branch == br].set_index("patient_id").auc_umol_h_L
    y = E[E.branch == "A_standard"].set_index("patient_id").auc_umol_h_L
    add("counterfactual", "C05", f"{br}: AUC never above branch A (patient-level)", 0, int((x > y + 1e-6).sum()), ok((x <= y + 1e-6).all()))
    xe = E[E.branch == br].set_index("patient_id").delayed_elimination
    ye = E[E.branch == "A_standard"].set_index("patient_id").delayed_elimination
    add("counterfactual", "C06", f"{br}: patients delayed in branch but not in A", 0, int((xe & ~ye).sum()), ok(not (xe & ~ye).any()))

# ---------------- calibration anchors ----------------
fr = float(E[E.branch == "A_standard"].delayed_elimination.mean())
add("calibration", "K01", "delayed elimination fraction, branch A", "0.261 (published, 1,485 cycles)", f"{fr:.4f}", "ANCHOR", f"relative gap {abs(fr-0.261)/0.261*100:.1f}%")
aki = float((O[O.branch == "A_standard"].aki_stage > 0).mean())
add("calibration", "K02", "any-stage AKI fraction, branch A", "0.21 (published, 80 adults)", f"{aki:.4f}", "ANCHOR", f"relative gap {abs(aki-0.21)/0.21*100:.1f}%")

# ---------------- trajectories (streaming) ----------------
tp = os.path.join(D, "truth_trajectories.parquet")
if os.path.exists(tp):
    pf = pq.ParquetFile(tp)
    rows_n = 0; nan = 0; neg = 0; kbad = 0; grid = 0; mass = 0.0; eps = 0; badlen = 0; conc_rel = 0.0
    dose = P.set_index("patient_id").dose_umol; v1 = P.set_index("patient_id").V1_L
    tgrid = np.arange(337.0)
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg).to_pandas()
        rows_n += len(t)
        nan += int(t.isna().sum().sum())
        neg += int((t[["A1_umol","A2_umol","A3_umol","concentration_umol_L"]] < -1e-12).sum().sum())
        kbad += int(((t.K <= 0) | (t.K > 1)).sum())
        g = t.groupby(["patient_id", "branch"], sort=False)
        sz = g.size(); eps += len(sz); badlen += int((sz != 337).sum())
        tm = t.time_h.values.reshape(-1, 337) if len(t) % 337 == 0 else None
        if tm is not None: grid += int((tm != tgrid).any(axis=1).sum())
        tot = (t.A1_umol + t.A2_umol + t.A3_umol).values / dose.reindex(t.patient_id.values).values
        mass = max(mass, float(np.nanmax(tot)))
        sel = t.concentration_umol_L.values >= 0.05
        rel = np.abs(t.concentration_umol_L.values - t.A1_umol.values / v1.reindex(t.patient_id.values).values)[sel] / t.concentration_umol_L.values[sel]
        if rel.size: conc_rel = max(conc_rel, float(rel.max()))
    add("trajectory", "T01", "trajectory rows", 26960000, rows_n, ok(rows_n == 26960000))
    add("trajectory", "T02", "episodes (patient x branch)", 80000, eps, ok(eps == 80000))
    add("trajectory", "T03", "episodes with a length other than 337 rows", 0, badlen, ok(badlen == 0))
    add("trajectory", "T04", "episodes whose time grid is not 0,1,...,336 h", 0, grid, ok(grid == 0))
    add("trajectory", "T05", "missing values", 0, nan, ok(nan == 0))
    add("trajectory", "T06", "negative compartment amounts or concentrations", 0, neg, ok(neg == 0))
    add("trajectory", "T07", "K outside (0, 1]", 0, kbad, ok(kbad == 0))
    add("trajectory", "T08", "largest (A1+A2+A3)/dose over all rows", "<= 1.0", f"{mass:.4f}", ok(mass <= 1.0 + 1e-6))
    add("trajectory", "T09", "concentration vs A1/V1, largest relative gap (C >= 0.05)", "<= 1e-3", f"{conc_rel:.2e}", ok(conc_rel <= 1e-3), "V1 is stored rounded to 4 decimals in patients")
else:
    add("trajectory", "T00", "trajectory file present", "present", "absent", "SKIPPED")

# ---------------- benchmark ----------------
dA = E[E.branch == "A_standard"].set_index("patient_id").delayed_elimination.astype(int)
Aobs = OB[OB.branch == "A_standard"].pivot_table(index="patient_id", columns="time_h", values="concentration_umol_L")
Aobs.columns = [f"c{int(c)}" for c in Aobs.columns]
X = pd.concat([P.set_index("patient_id"), Aobs], axis=1)
for c in Aobs.columns: X[c] = np.log10(X[c].clip(lower=1e-6))
sets = {
    "BSA and dose only": ["BSA_m2", "dose_g"],
    "BSA, dose, CL0, V1": ["BSA_m2", "dose_g", "CL0_L_h", "V1_L"],
    "observed C24 only": ["c24"],
    "observed C24 + C42": ["c24", "c42"],
    "observed C24 + C42 + C48": ["c24", "c42", "c48"],
    "BSA, dose, CL0, V1 + C24": ["BSA_m2", "dose_g", "CL0_L_h", "V1_L", "c24"],
}
for nm, cols in sets.items():
    Xtr, Xte, ytr, yte = train_test_split(X[cols], dA, test_size=0.3, random_state=SEED, stratify=dA)
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(Xtr, ytr)
    gb = HistGradientBoostingClassifier(random_state=SEED).fit(Xtr, ytr)
    add("benchmark", "B01", f"delayed elimination, logistic regression, {nm}", "AUC", f"{roc_auc_score(yte, lr.predict_proba(Xte)[:,1]):.4f}", "RESULT")
    add("benchmark", "B02", f"delayed elimination, gradient boosting, {nm}", "AUC", f"{roc_auc_score(yte, gb.predict_proba(Xte)[:,1]):.4f}", "RESULT")

# confounded assignment demonstration
c24 = Aobs["c24"]
treat = (c24 >= c24.quantile(0.95)).values  # top 5% of observed C24 receive early rescue (log10 values)
Cc = E[E.branch == "C_gluc_early"].set_index("patient_id").delayed_elimination.astype(int)
y_obs = np.where(treat, Cc.values, dA.values)
naive = y_obs[treat].mean() - y_obs[~treat].mean()
true_eff = (Cc.values[treat] - dA.values[treat]).mean()
add("benchmark", "B10", "rule: branch C if C24 is in the top 5%; naive treated-minus-untreated gap in delayed rate", "see report", f"{naive:+.4f}", "RESULT")
add("benchmark", "B11", "same patients: true effect of branch C versus A in the treated group (paired)", "see report", f"{true_eff:+.4f}", "RESULT",
    "the naive gap has the opposite sign or a different size than the paired truth, which is the reason counterfactual labels exist")

meta = dict(python=platform.python_version(), pandas=pd.__version__, numpy=np.__version__, seed=SEED)
res = pd.DataFrame(rows)
res.attrs["run"] = json.dumps(meta)
res.to_parquet(OUT, index=False)
print(res.status.value_counts().to_string())
print("written", OUT)
