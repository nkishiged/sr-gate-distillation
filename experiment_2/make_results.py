"""Regenerates the results tables of the article and its calibration figure from ext_runs.csv and
ext_reliability.csv.
Usage (from the experiment_2 folder): python make_results.py results article_outputs"""
import sys, os, json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
RES, OUT = sys.argv[1], sys.argv[2]; os.makedirs(f"{OUT}/figures", exist_ok=True); os.makedirs(f"{OUT}/tables", exist_ok=True)
R = pd.read_csv(f"{RES}/ext_runs.csv"); L = pd.read_csv(f"{RES}/ext_reliability.csv")
K = ["dataset", "origin", "seed", "teacher", "student"]
TEA = ["Ridge", "EnsembleLOSO", "ClassicalELM", "QELM"]; NAME = {t: t for t in TEA}
STU = ["DLinear", "PatchTST", "N-HiTS"]; DS = ["ETTh1", "ETTm2", "Energy", "Jena"]; STRONG = ["EnsembleLOSO", "Ridge"]
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); a = np.empty(len(p)); q = 0
    for r, i in enumerate(o): q = max(q, (len(p) - r) * p[i]); a[i] = min(q, 1)
    return a
def f(x, d=1): return f"${x:.{d}f}$" if round(x, d) != 0 else f"${0:.{d}f}$"
def pv(x): return "$<0.001$" if x < .001 else f"${x:.3f}$"
def upper95(x):
    x = np.asarray(x, float); g = np.random.default_rng(0)
    return np.percentile(x[g.integers(0, len(x), (5000, len(x)))].mean(1), 95)
def write(n, rows): open(f"{OUT}/tables/{n}.tex", "w").write("\n".join(rows) + "\n")
# Table: admission
L["ratio"] = (L.teacher_test / L.ns_test - 1) * 100
H = R[R.policy == "HardRejectSR"].merge(L[K + ["admit"]], on=K); rows = []
for t in TEA:
    l = L[L.teacher == t]; a = H[(H.teacher == t) & H.admit]
    rows.append(f"{NAME[t]} & {f(l.ratio.median())} & {(l.r_persist >= 1 - 1e-12).sum()} & {l.admit.sum()} & {(a.regret > 0).sum()} & {f(100*a.rel_regret.mean()) if len(a) else '--'} & {f(100*a.rel_regret.max()) if len(a) else '--'} \\\\")
write("admission", rows)
# Table: policies x teachers
rows = []
for p, n in [("NaiveKD", "NaiveKD"), ("LegacyPersist", "LegacyPersist"), ("SoftSR", "SoftSR"), ("HardRejectSR", "\\textbf{HardRejectSR}"), ("ValSelect", "ValSelect"), ("Oracle", "Oracle (not deployable)")]:
    c = [n]
    for t in TEA:
        x = R[(R.policy == p) & (R.teacher == t)]; c += [f(100 * x.rel_regret.mean()), str(int((x.regret > 0).sum()))]
    rows.append(" & ".join(c) + " \\\\")
rows.insert(-1, "\\midrule"); write("policies", rows)
# Table: planned tests
U = R.groupby(["dataset", "origin", "teacher", "student", "policy"])[["regret", "rel_regret"]].mean().reset_index()
def raw(X): return holm([wilcoxon(X[(X.teacher == t) & (X.student == s) & (X.policy == "HardRejectSR")].regret, alternative="less").pvalue for t in STRONG for s in STU])
ph = raw(U); lo = np.max([raw(U[U.dataset != d]) for d in DS], axis=0); rows = []; i = 0; res = {}
for t in STRONG:
    for s in STU:
        q = U[(U.teacher == t) & (U.student == s)].pivot_table(index=["dataset", "origin"], columns="policy", values="rel_regret")
        h, v = q.HardRejectSR, q.HardRejectSR - q.ValSelect; nd = int((U[(U.teacher == t) & (U.student == s) & (U.policy == "HardRejectSR")].groupby("dataset").regret.mean() < 0).sum())
        rows.append((t, f"{NAME[t]} & {s} & {f(100*h.mean())} & {pv(ph[i])} & {nd}/4 & {pv(lo[i])} & {f(100*upper95(h))} & {f(100*v.mean())} & {f(100*upper95(v))} \\\\")); i += 1
write("tests", [r for t, r in rows if t == "EnsembleLOSO"] + ["\\midrule"] + [r for t, r in rows if t == "Ridge"])
# Table: accuracy, harm and number of distillation runs
rows = []; st = R.teacher.isin(STRONG); g = L.r_stu; soft = L.assign(run=g >= .5); hard = L.assign(run=L.admit); allr = L.assign(run=True)
for p, n, q in [("NaiveKD", "NaiveKD", allr), ("LegacyPersist", "LegacyPersist", allr), ("SoftSR", "SoftSR", soft), ("HardRejectSR", "\\textbf{HardRejectSR}", hard), ("ValSelect", "ValSelect", allr)]:
    c = [n]
    for m in (st, ~st):
        x = R[(R.policy == p) & m]; y = q[q.teacher.isin(STRONG) == bool(m is st)]
        c += [f(100 * x.rel_regret.mean()), f"{100 * (x.regret > 0).mean():.1f}", str(int(y.run.sum()))]
    rows.append(" & ".join(c) + " \\\\")
write("tradeoff", rows)
A = R[(R.policy == "HardRejectSR") & st].merge(L[K + ["admit", "teacher_cal", "ns_cal"]], on=K); A = A[A.admit]; adv = 100 * (1 - A.teacher_cal / A.ns_cal); rows = []
for lo_, hi, n in [(-1, 5, "0--5"), (5, 10, "5--10"), (10, 20, "10--20"), (20, 101, "above 20")]:
    x = A[(adv > lo_) & (adv <= hi)]; rows.append(f"{n} & {len(x)} & {100 * (x.regret > 0).mean():.0f} & {f(100 * x.rel_regret.mean())} \\\\")
write("margin", rows)
# Table: standalone errors
g = L.groupby(["dataset", "student"]).ns_test.mean().unstack(); rows = []
rt = L[L.teacher == "Ridge"].groupby("dataset").teacher_test.mean(); et = L[L.teacher == "EnsembleLOSO"].groupby("dataset").teacher_test.mean(); pt = L.groupby("dataset").persistence_test.mean()
for d in DS: rows.append(f"{d} & " + " & ".join(f"{x:.2f}" for x in [pt[d], *[g.loc[d, s] for s in STU], rt[d], et[d]]) + " \\\\")
write("errors", rows)
# Figures
plt.rcParams.update({"pdf.fonttype": 42, "font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666666", "xtick.color": "#444444", "ytick.color": "#444444", "axes.labelcolor": "#191919"})
N = R[R.policy == "NaiveKD"].merge(L, on=K); N["cal"] = 100 * (N.teacher_cal / N.ns_cal - 1); N["rr"] = 100 * N.rel_regret
fig, x = plt.subplots(figsize=(4.6, 2.9))
for t, c, m in [("Ridge", "#257de0", "o"), ("EnsembleLOSO", "#f47230", "^")]:
    z = N[N.teacher == t]; x.scatter(z.cal, z.rr, s=16, c=c, marker=m, alpha=.7, lw=.3, ec="white", label=NAME[t], zorder=3)
x.axvline(0, c="#191919", lw=1, ls="--"); x.axhline(0, c="#666666", lw=.8); x.grid(c="#eeeeee", lw=.6); x.set_axisbelow(True)
x.set_xlabel("Teacher error relative to standalone student, calibration (%)"); x.set_ylabel("Relative regret after\ndistillation, test (%)")
x.text(-1.5, x.get_ylim()[1] * .96, "admitted", ha="right", va="top", fontsize=7.5); x.text(1.5, x.get_ylim()[1] * .96, "rejected", ha="left", va="top", fontsize=7.5)
x.legend(frameon=False, fontsize=7.5, loc="lower right"); fig.tight_layout(); fig.savefig(f"{OUT}/figures/fig_calibration.pdf", bbox_inches="tight"); fig.savefig(f"{OUT}/figures/fig_calibration.png", dpi=170, bbox_inches="tight")
S = N[N.teacher.isin(STRONG)]; A = S[S.admit]; print("scatter ranges", S.cal.min(), S.cal.max(), S.rr.min(), S.rr.max(), "spearman", S.cal.corr(S.rr, method="spearman"))
