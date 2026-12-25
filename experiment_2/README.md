# Experiment 2: does the check work when the teachers are good?

In our first benchmark, the strict rule never accepted a teacher on the engineering series. We could not tell whether accepting one would have helped. This experiment adds two better teachers and corrects the errors listed in [`../ERRATA.md`](../ERRATA.md).

## Setup

- **Series:** ETTh1, ETTm2, Energy (PJM East load) and Jena (air temperature)
- **Students:** DLinear, PatchTST and N-HiTS, in compact versions
- **Good teachers:** `Ridge` (linear regression) and `EnsembleLOSO` (average of the three architectures trained with the other two seeds)
- **Weak teachers:** `ClassicalELM` (random features) and `QELM` (simulated six-qubit circuit)
- Five forecast origins and three seeds, so 720 decisions and 4,320 policy evaluations

We designed this experiment after seeing the first results, so it is not part of the original plan. We did write down the three main criteria before the full run: they are in `results/config_ext.json`, dated 2026-12-25 17:07:37 UTC. We first tried the code on shortened series, then ran the full experiment once.

## Results

| | HardRejectSR (ours) | ValSelect | NaiveKD |
|---|---|---|---|
| Distillation runs | 295 | 720 | 720 |
| Students made worse, good teachers | 20.3% | 11.1% | 27.5% |
| Students made worse, weak teachers | 0.0% | 5.6% | 80.0% |
| Mean change in error, good teachers | -2.4% | -3.0% | -2.5% |

`NaiveKD` always distills. `ValSelect` trains the student with and without the teacher and keeps the better one on the calibration block. The change in error is relative to the student trained alone, so negative is better.

`ValSelect` does better with good teachers. Our rule needs fewer runs and never harmed a student with the weak ones. When it does accept a teacher, things can still go wrong: 73 of 295 accepted teachers made the student worse, by 30.6% in the worst case.

## Files

| Path | What it is |
|---|---|
| `notebook/competent_teachers.ipynb` | The notebook as we ran it, with its outputs (comments in French) |
| `results/config_ext.json` | Settings and criteria, saved before the run |
| `results/ext_runs.csv` | One line per policy evaluation |
| `results/ext_reliability.csv` | One line per teacher decision |
| `results/ext_tests.csv` | The planned tests |
| `results/blocks/` | Results for each series and origin, with the error of every test window |
| `results/fig_ext_regret.pdf` | The policy figure, shown in two parts in the article |
| `make_results.py` | Rebuilds the results tables and the calibration figure |
| `article_outputs/` | What `make_results.py` produces |
| `verify.py` | Checks the result files against their SHA-256 checksums |

## Running it again

To rebuild the tables from the saved results:

```bash
pip install numpy pandas scipy matplotlib
python verify.py
python make_results.py results article_outputs
```

To run the whole experiment, open the notebook on Kaggle with Internet and a GPU, set `RUN_MODE = "full"` and run all cells. It took us 3.4 hours on an NVIDIA T4. The notebook downloads the data and tells you if a file differs from the one we used. Expect small numerical differences on other hardware.
