# Errors in the first benchmark (release v1.0)

We found these problems after publishing the first version. The original files are unchanged, but their conclusions should not be reused. The article uses only `experiment_2/`.

1. **The Jena series was out of order.** Its dates are written `DD.MM.YYYY`, and we sorted them as text. Days from different years ended up mixed together. This affects the Jena results and every average that includes them.

2. **The calibration block was used twice**, once to stop the training of the students and once to judge the teachers. This can favour the student trained alone.

3. **"Zero negative transfer" did not mean much.** On ETTh1, ETTm2, Energy and Jena, the strict rule accepted no teacher at all (0 of 540 decisions), so it always returned the student trained alone. Of its 67 acceptances over all six series, 66 were on AAPL and one on ExchangeRate.

4. **Hypothesis H1.** The archived analysis has 18 tests and 14 of them are significant. The other four all involve the ClassicalELM teacher.

5. **Some files are missing.** `results/per_window_errors.npz` and the PNG copies of the figures appear in the checksum list but were not uploaded, so `scripts/verify_checksums.py` reports them as missing.

Points 1 and 2 are fixed in `experiment_2/`.
