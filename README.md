# When Not to Distill

Code and results for our work on teacher selection before knowledge distillation, applied to time-series forecasting.

The idea is simple. Before distilling, we compare the teacher with the student trained alone, on data neither of them was trained on. If the teacher has the larger error, we skip distillation and keep the student as it is.

## What is in this repository

- **[`experiment_2/`](experiment_2/)** is the experiment reported in the article. Start here.
- `notebooks/`, `results/`, `figures/` and `scripts/` belong to our first benchmark (release v1.0). We later found errors in it, described in [`ERRATA.md`](ERRATA.md). We keep the files so that the history stays visible, but please do not reuse their conclusions.

## What we found

We used four public series, five forecast origins, three students, four teachers and three seeds, which makes 720 decisions.

- The two good teachers were accepted in 81% of cases, the two weak ones in 3 cases out of 360.
- With the good teachers, the mean error went down in five of six teacher-student pairs, by 0.7% to 5.0%.
- We needed 295 distillation runs instead of 720.
- One accepted teacher in four still made the student worse, so this is not a safety guarantee.
- Training both versions and keeping the better one was slightly more accurate, but it takes all 720 runs.
- Four of the five significant gains are no longer significant if a particular series is removed.

## Check the results yourself

No GPU and no retraining needed:

```bash
cd experiment_2
pip install numpy pandas scipy matplotlib
python verify.py
python make_results.py results article_outputs
```

The first script checks that the result files are intact. The second rebuilds the results tables of the article and its calibration figure.

## License and citation

The code is under the MIT License (see `LICENSE`), the result data and figures under CC-BY-4.0. We do not redistribute the time series: the notebook downloads them from their original sources. To cite this work, see `CITATION.cff`.
