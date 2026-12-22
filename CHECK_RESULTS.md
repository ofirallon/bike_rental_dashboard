# Executed verification

The application was checked with Python 3.12.10 on Windows. These are executed checks, rather than an acceptance claim based only on opening the app.

## Automated checks

**Current result (`v1.1-submission`): 26 passed, zero failures/errors/skips, in 35.9 seconds**, using the plain command `python -m pytest checks -q` (see "Second review" at the end). The paragraph below records the original `v1.0-submission` run with its 17 checks.

For v1.0, a clean virtual environment was installed using the submitted `requirements.txt`; `python -m pip check` reported **No broken requirements found**. The full suite after the visual update completed with **17 passed, zero failures/errors/skips** in **33.72 seconds**. The submission rerun also passed **17/17** in **8.45 seconds**. Its first attempt had fixture setup errors because the temporary parent directory had not been created; creating that directory resolved the environment issue without changing or skipping tests. UI checks verify neutral actual-count cards against saved outcomes, outcome hiding before Reveal and resetting on model/hour changes. Temporary verification outputs were removed after checks.

The table below records the checks and observed outcomes. Dependencies are pinned in [requirements.txt](requirements.txt).

| Check | Observed result |
|---|---|
| Missing-hour handling | An absent t−1 stays missing despite another earlier CSV row |
| Complete 24-hour mean | Counts 1…24 give 12.5; deleting a required timestamp makes the mean missing |
| Observed zero | Zero remains zero with a false missing flag |
| Target/future boundary | Mutating target/future counts and weather leaves the current inputs and forecasts unchanged |
| Earlier observation | Mutating an eligible earlier count updates the correct input |
| Frozen preprocessing | Later mutations do not change Training medians, scales, encoding or column order |
| Entire Test changed | A separate complete training run with changed Test counts/weather produced identical fitted-model hashes, selected settings, preprocessing and default |
| Audit robustness | Invalid hours/targets and duplicate rows are excluded deterministically with reasons; observed+missing equals expected |
| Calendar convention | Saturday=6, Sunday=0 |
| MAE/RMSE example | MAE=2; RMSE=sqrt(14/3) |
| Coverage/width fixture | Inclusive endpoint gives exactly 2/3 coverage; width is checked independently |
| Poisson fixture | Mean=100 gives central 80% endpoints 87/113 and 95% endpoints 81/120; known log-probability checked |
| Bayesian independent example | Posterior mean [1.6,1.2], covariance [[.4,−.2],[−.2,.6]], future mean 4, coefficient variance 2 and total variance 3 |
| Saved-model reload | Batch validation outputs agree before/after serialization; replay agrees with saved outputs for every method at first/last and a worked Test hour |
| Worked historical inputs | 2012-08-01 08:00 uses counts 487/760/788 and 24-hour mean 300.4167 |
| Point scores and selection | Saved MAE/RMSE independently recomputed; default follows Validation selection; both Validation/Test forecasts present |
| Invalid selections | Out-of-period/unavailable targets, unknown models and mismatching saved references raise clear errors |
| Streamlit workflow | All screens load; Forecast precedes Reveal; model/hour changes clear previous results; interval controls and error inspection work |

The initial v1.0 pytest attempt encountered an inaccessible system temporary directory and was run with a project-local `--basetemp`. Since then `pytest.ini` sets a project-local temporary directory, so the plain command needs no workaround. No test was skipped to obtain a passing result.

## Actual browser and exports

Chromium/Playwright verification exercised the running server, independent of Streamlit AppTest. It forecast 2012-08-01 08:00, verified the hidden outcome before Reveal and the actual **681** after Reveal, switched to Bayesian and checked result clearing, navigated all four screens, opened an error case, and downloaded both the score table and displayed forecast rows. Both downloaded CSVs matched the corresponding saved data. No JavaScript page errors were recorded.

The submission browser check also verified the filename `ridge_forecasts_2012-08-01_2012-08-10.csv` and exact agreement of its downloaded contents with the selected saved rows. No JavaScript page errors were recorded in that check.

The visual update was also exercised at 1440 × 1000 and 390 × 844: all four screens loaded, mobile navigation and stacked input tables worked, and no page-level horizontal overflow or JavaScript page errors were recorded. Checks covered interval plots, model-comparison bars, default badges and the nominal/observed/gap coverage panel.

The [screen recording](artifacts/demo.mp4) is a narrated recording of the v1.1 app and its saved models, made on 22 December 2026. It lasts 3 min 0 s at 1920 × 1080. Still frames were checked for the forecast and Reveal (664.37, then 681), the inputs table with source times, model comparison, the `ridge_forecasts_2012-08-01_2012-08-10.csv` download and the 2012-10-02 08:00 error case. Optional machine-readable test outputs, browser automation tools, intermediate screenshots and downloaded CSV copies were removed during project cleanup; their executed outcomes are recorded above.

The UCI download helper was also executed into a separate workspace directory. Its SHA-256 matched the original local `hour.csv`: `e03de4ee4ef4dc376ac6e04bf829673c6269e8eba5c60fa121640fa2f829504f`.

## Measured results and remaining model limitations

- Frozen default: **Ridge**, chosen by Validation MAE **50.2291**, not by Test ranking. Its Test MAE is **48.9561**, RMSE **73.4159** on 3,632 observed hours.
- Poisson no longer emits a constant prediction. Validation MAE is **83.9816**, compared with **189.2985** in the original failed fit; Test MAE is **86.6548**. Its Test mean negative log count probability is **25.7216**. It remains worse than the linear methods on point scores.
- Calendar-only Ridge Validation MAE **115.1796** versus full-input **50.2291** gives a measured difference **64.9505**. Both variants were tuned independently on the same 2,208 Validation targets.
- Training/Validation binned total variation is **0.259588**, using fixed Training-derived boundaries saved in configuration.
- Bayesian noise variance is fixed at the Training OLS estimate (**2,359.96**, multiplier 1); only the prior precision (.001) is chosen by Validation MAE (**50.2472**). Its Test MAE is **48.9703**, and its Test coverage is **72.41%** for the nominal 80% interval and **83.67%** for nominal 95% (mean widths 124.86 / 190.96). Poisson coverage is **23.43% / 34.77%**. These remain undercoverage; the app reports them rather than claiming calibration or retuning on Test. (The v1.0 submission chose the noise multiplier by Validation MAE, which picked ×0.5 and gave 61.62% / 74.67%.)
- The source data are historical system-wide counts. This app does not claim live forecasts or station-level allocation. Gaussian negative endpoints are retained and labelled as an approximation.
- The ten AI development records (three design, two implementation, five checking/debugging) quote actual prompts and replies and identify their changes and observed verification outcomes.

## Sensitivity check

`grid_sensitivity.csv` is written by `train_evaluate.py`. It fits lower-penalty candidates on Training and scores them only on Validation; nothing is adopted into the frozen bundle and no Test result is used. For every method the Validation MAE is monotone and flat towards zero penalty: below the submitted Ridge penalty 0.1 it moves by less than 0.001, and the largest gain for any method is 0.021 rentals per hour (Poisson, penalty 1e-6). The submitted selections are therefore at the grid edge but on a plateau; the rule "lowest Validation MAE within the submitted grid" is kept.

The same file shows why the Bayesian noise level is fixed rather than selected by MAE (prior fixed at .001, Validation hours):

| Noise × Training estimate | Validation MAE | Validation 80% coverage | Validation 95% coverage |
|---:|---:|---:|---:|
| 0.25 | 50.2330 | 48.0% | 62.5% |
| 0.5 | 50.2377 | 59.8% | 73.5% |
| **1 (used)** | 50.2472 | 71.2% | 83.8% |
| 2 | 50.2661 | 81.9% | 91.5% |
| 4 | 50.3034 | 90.3% | 97.2% |

Validation MAE changes by under 0.06 while coverage changes by about 40 points. Inflating the noise (for example ×2) is left as a proposed validation exercise, not adopted.

Bayesian negative lower endpoints, counted directly from the saved Test predictions: 879/3,632 at 80% and 1,098/3,632 at 95%. Of the latter, 911 occur at hours 00:00–06:00. Distribution endpoints are retained, not clipped.

## Post-review additions

After an external review of the submission, the following changes were made.

**Robustness (no result changes)**

- `pytest.ini` uses a project-local `.pytest_tmp/` directory, so `python -m pytest checks -q` no longer fails when the system temp directory is not writable.
- Training and the checks run when the project path contains non-ASCII characters. Single-threaded BLAS is requested through environment variables set before numpy is imported (`train_evaluate.py`, `checks/conftest.py`), the `threadpoolctl` limit is attempted afterwards and skipped with a printed note if the platform cannot apply it, and the final status line no longer fails on a console that cannot encode the path. Without the thread limit one Poisson fit was about 20 times slower; with it the results are identical to the single-thread run.
- The Seasonal Baseline forecast shows its calendar lookup group (hour, working day, saved Training mean, group size).

**Method and evidence changes (results regenerated; Ridge, Lasso, Poisson and baseline predictions are bit-identical to v1.0)**

- Bayesian noise variance is fixed at the Training OLS estimate and only the prior precision is selected by Validation MAE (see the sensitivity section above).
- New saved companions `grid_sensitivity.csv` and `generalization_gap.csv`, and explicit labels `ridge_input_set_calendar_only` / `input_set` in `validation_results.csv`.
- `report.pdf` / `report_source.html` updated with the regenerated Bayesian numbers, the Poisson generalisation evidence, the grid-edge plateau, app-panel references and expanded design justifications.

**Checks**

- Eight new checks (`checks/test_diagnostics.py`, `checks/test_app.py`): grouped interval coverage with its own n and an unavailable empty hour; signed hourly residuals with unavailable empty hours; deterministic largest-error ties; constant-column and no-history preprocessing rules; app-path forecasts equal to the saved predictions for ten Test hours with missing inputs plus three other hours across all five methods; intervals labelled unavailable for Seasonal Baseline, Ridge and Lasso and available for Poisson and Bayesian; the on-screen baseline lookup; and the Bayesian noise rule, labels, sensitivity file and generalisation gap.
- **One defect found by the new checks and fixed:** a column that is constant in floating point had a standard deviation of about 1e-16 instead of 0, so the documented "constant column → scale 1" rule did not apply. A 1e-12 tolerance now applies it. No real Training column is affected (smallest real scale 0.1254).

Result: **25 passed, zero failures/errors/skips in 51.9 seconds** using the plain command `python -m pytest checks -q` in the original virtual environment, which sits under a non-ASCII folder path. A fresh environment installed from `requirements.txt` at an ASCII path also passed. Regeneration reproduced the committed result files; the run identifier and timing columns differ by design. The earlier 17-check record above describes v1.0.

## Second review (v1.1-submission)

A second external review, made before the changes above, was checked point by point against the current repository. These changes followed:

- **Submission tag:** `v1.0-submission` still pointed to the earlier version. A new tag `v1.1-submission` marks the final version; the README and report name it, and the old tag is left unchanged.
- **Source data:** the original `hour.csv` (UCI, CC BY 4.0) is now committed. The app checks its SHA-256 against `config.json`.
- **Forecast screen:**
  - The Test hour is chosen with a date picker plus an hour list for that date. Only observed hours are listed.
  - Model settings are shown next to the forecast instead of in a closed expander.
  - The inputs table shows calendar values and counts as whole numbers and "Not needed" when no Training replacement was used. Its caption uses the column names shown on screen.
- **Error inspection:** if a largest-error case cannot be replayed, the screen shows the error message instead of stopping.
- **Report:**
  - The Bayesian noise-rule change is now disclosed as made after the earlier Test coverage was seen, so Bayesian Test coverage is not a fully untouched holdout.
  - Failure case 1 is linked to the hourly residual pattern.
  - The report was rebuilt with the same 15-page layout.
- **Documentation:** the AI log was rewritten as ten records covering the original development and both review sessions, each quoting the actual prompt (Hebrew prompts with an English translation) and naming the commit and check involved. The README gives a wider regeneration-time range.
- **New check:** in `checks/test_app.py`, changing the date clears the result, and the worked hour 2012-08-01 08:00 shows the counts 487/760/788, the mean 300.4167, whole-number calendar values and the model settings. Its first run failed: the hour widget kept the previous date's hour for one rerun. After that fix, it passed.

**Fresh clone:** the committed repository was cloned into an empty folder and installed into a new virtual environment from `requirements.txt`. `train_evaluate.py` then finished in 29.6 seconds and reproduced `predictions.csv` exactly. Apart from timing columns, `metrics.csv` and `validation_results.csv` were identical. That run passed 25 checks; the 26th was added afterwards.

**Result:** 26 passed, zero failures/errors/skips, in 35.9 seconds in the original environment.
