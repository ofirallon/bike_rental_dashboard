# AI-assisted development log

We used an AI coding assistant to plan, implement and check parts of this project. This log has ten records: three design, two implementation and five checking/debugging. In eight of them we rejected or corrected something.

| # | Type | What it was about | What we rejected or corrected |
|---|---|---|---|
| 1 | Design | Forecast from the saved model, not from a results file | Our first app only displayed rows of `predictions.csv` |
| 2 | Design | How to set the Bayesian noise variance | Choosing it by Validation MAE |
| 3 | Design | Whether to add rain as an input after a large Test error | – |
| 4 | Implementation | Poisson model that predicted a constant | Unscaled inputs and hidden warnings |
| 5 | Implementation | Date and hour selection on the forecast screen | – |
| 6 | Checking | Interval chart that passed the tests but was unreadable | The AI's first chart layout |
| 7 | Checking | Training and tests failing under a Hebrew folder path | The AI's first fix |
| 8 | Checking | "Constant column uses scale 1" was not true | A rule stated in our documentation |
| 9 | Checking | Old forecast stayed on screen after a date change | The AI's first hour picker |
| 10 | Checking | White page when opening the app | Relying on a manual start command |

**How to read the records**

- Prompts are quoted as we sent them, including typos. Hebrew text is followed by an English translation.
- Response excerpts are quotes, except in record 4, where only a summary was kept. It is marked there.
- "Re-checked" means the result was reproduced on 22 December 2026 from a fresh clone (commit `764699a`) in a new Python 3.12.10 environment. All 26 checks passed there.
- An AI assistant also helped us edit this log, using its earlier versions, the Git history and the re-checks.

---

## 1. Design: forecast from the saved model, not from a results file

**Task.** Compare our first version with the assignment and decide what had to change in the structure.

**Prompt.**

> אתה בודק קשוח של המטלה
> תסתכל על הקריטריונים (ללא מסמך כרגע) ותגיד מה חסר ומה לא חסר
> מה לשפר ומה לא
> תעשה רשימה

*Translation:* "You are a strict grader of the assignment. Look at the criteria (no document for now) and say what is missing and what is not, what to improve and what not. Make a list."

**Response excerpt.**

> מצאתי בתיקייה גם את מסמך המטלה, כך שאפשר לבדוק מול הדרישות עצמן.

*Translation:* "I also found the assignment document in the folder, so the check can be made against the requirements themselves."

**What we corrected.** The review found that our forecast screen looked up a row in `predictions.csv`. It never applied a fitted model, so it could not show that a forecast used only information available at that hour.

**Decision.** The screen now builds the inputs for the chosen hour, applies the saved model and compares the result with the saved forecast. The actual count is read by a separate function, only after the user presses Reveal.

**Code reference.** Before: `app.py` in commit `2504f8c`. After: `forecasting.py` (`forecast_hour`, `reveal_outcome`, `verify_saved`), from commit `c3bc325`.

**Verification.**
- `test_saved_models_replay_all_methods_and_edge_hours` compares all five models with the saved forecasts at the first Test hour, the last Test hour and 2012-08-01 08:00.
- `test_predictor_boundary_and_frozen_saved_models` replaces every count and weather value from the target hour onwards with 99999. The forecasts do not change.

## 2. Design: how to set the Bayesian noise variance

**Task.** Choose the noise variance without using Test data. It controls the width of the prediction intervals.

**Prompt.**

> I want a 100

This followed the assistant's review of our submission, which listed weakly justified choices, including this one.

**Response excerpt.**

> One last quantification so my Bayesian recommendation rests on evidence. I'll compute Validation-only coverage for different noise levels (not Test, to avoid snooping).

**What we rejected.** The earlier AI-assisted design chose a noise multiplier by Validation MAE, which picked ×0.5. MAE measures the point forecast and says almost nothing about interval width:

| Noise multiplier | Validation MAE | Validation coverage of the 80% interval |
|---:|---:|---:|
| 0.25 | 50.233 | 48.0% |
| 0.5 (old choice) | 50.238 | 59.8% |
| **1 (current)** | 50.247 | 71.2% |
| 2 | 50.266 | 81.9% |
| 4 | 50.303 | 90.3% |

**Decision.** Fix the variance at the estimate from the Training OLS residuals (2,359.96) and choose only the prior precision by Validation MAE. We did not switch to ×2 for its better coverage; the report leaves that as a proposed improvement. We made this change after seeing the old Test coverage, and the report says so.

**Code reference.** `train_evaluate.py` (noise rule and sensitivity probes), `grid_sensitivity.csv`, `config.json`; commit `371be1d`.

**Verification.**

| Test result | Old rule | Current rule |
|---|---:|---:|
| MAE | 48.963 | 48.970 |
| Coverage of the 80% interval | 61.6% | 72.4% |
| Coverage of the 95% interval | 74.7% | 83.7% |

Coverage is still below the nominal level. `test_bayesian_noise_rule_labels_and_companion_files` checks the rule and the sensitivity file.

## 3. Design: should rain become an input after a large Test error?

**Task.** Understand the largest Ridge error in the Test period and decide whether the model should change.

**Prompt.**

> 2012-10-02 08:00:00
> מה קרה בזמן הזה שהטעות גדולה כל כך

*Translation:* "2012-10-02 08:00:00 – what happened at this time that the error is so large?"

**Response excerpt.**

> לפי הנתונים עצמם, **ככל הנראה ירד גשם.**

*Translation:* "According to the data itself, **it most likely rained.**"

**Decision.** Do not add `weathersit` to the submitted model, for two reasons:
- The assignment's weather inputs are temperature, humidity and wind from the previous hour. `weathersit` is not one of them.
- We found the pattern by looking at Test errors. Changing the model because of it would turn Test into a selection set.

It could be tried later as an extra input, selected on Validation and assessed on a new period.

**Code reference.** No model change: the input list in `features.py` (`HISTORY`) and the saved models stay as they were.

**Verification.** We checked the answer against `hour.csv` and `predictions.csv`:
- At that hour the forecast was 547.80 and the actual count was 134. The source records `weathersit` 3 (light rain or snow) from 06:00 to 11:00. Registered riders fell to 128, from 744 at the same hour the day before.
- The pattern is wider than one hour. After a `weathersit` 3 hour, Ridge forecasts too many rentals on average:

| `weathersit` in the previous hour | Test hours | Mean error (actual − forecast) |
|---:|---:|---:|
| 1 | 2,280 | +8.20 |
| 2 | 1,105 | +2.05 |
| 3 | 242 | −43.37 |

Five Test hours have no previous-hour row and are left out. This is an association, not proof that rain caused the errors.

---

## 4. Implementation: a Poisson model that predicted a constant

**Task.** Repair the Poisson model, which was much worse than the other regressions.

**Prompt.**

> תתקן את זה תעבור שלב שלב

*Translation:* "Fix this, go step by step." It was sent with the list of repairs from the review in record 1.

**Response (summary kept in the first version of this log, not a quote).** Add Training-only scaling, and refuse a failed Poisson fit rather than hiding warnings.

**What we corrected.** Our first version passed unscaled history values to `PoissonRegressor`. The solver stopped after one iteration with all coefficients at zero, so every hour got the same forecast. We had not noticed because `train_evaluate.py` contained `warnings.filterwarnings('ignore')`.

**Decision.**
- Scale the history inputs with means and standard deviations learned on Training only, and use the same inputs for all four regressions.
- Allow up to 2,000 iterations.
- Stop with an error if the fit does not converge or keeps no coefficients.

**Code reference.** Before: `models.py` and `train_evaluate.py` in commit `2504f8c`. After: `features.py` (`Preprocessor`) and `models.py` (`fit_poisson`), from commit `c3bc325`.

**Verification.** Re-checked by fitting on unscaled inputs with the original penalties and default solver settings:

| | Unscaled inputs | Submitted model |
|---|---:|---:|
| Solver iterations | 1 | 637 (converged) |
| Different forecasts on 2,208 Validation hours | 1 | varies by hour |
| Validation MAE | 189.30 | 83.98 |

Scaling alone was not enough: with the default limit of 100 iterations, the scaled fit still gave a convergence warning. Poisson remains weaker than Ridge (Validation MAE 50.23), and we report it that way.

## 5. Implementation: choosing a date and an hour on the forecast screen

**Task.** Fix usability problems from an outside review of the *Forecast one hour* screen.

**Prompt.**

> this what the other reviewer said
> it was a bit before our changes so maybe not all of the creticue apply
> so check and update what you can do
> and what we can do

The review text was pasted with the prompt.

**Response excerpt.**

> Most points still apply.

**Decision.** We accepted these changes:
- A date picker and a list of that date's hours replace one list of 3,632 hours. Only observed hours are listed, so a missing hour cannot be selected.
- The model settings are visible next to the forecast.
- The inputs table shows counts as whole numbers, and "Not needed" when no missing value had to be replaced.

We kept the order Forecast, then Reveal.

**Code reference.** `screens/forecast.py`, `screens/common.py`, `screens/presentation.py`; commit `a160f4e`.

**Verification.** `test_worked_hour_inputs_table` opens 2012-08-01 08:00 with Ridge. It checks the counts 487, 760 and 788, the 24-hour mean 300.4167, the "Not needed" label and the settings table. Testing the new picker also exposed the bug in record 9.

---

## 6. Checking: a chart that passed the tests but was unreadable

**Task.** Look at the AI's visual changes in a real browser before accepting them.

**Prompt (excerpt).**

> אתה מומחה UX UI
>
> תתקן את הדברים הוויזואלים האלה

*Translation:* "You are a UX/UI expert. Fix these visual things."

**Response excerpt.**

> בצילומים זיהיתי שני פרטים שדורשים תיקון נוסף: גרף רווחי החיזוי דחוס מדי, והכותרת העליונה נחתכת מעט.

*Translation:* "In the screenshots I found two details that need a further fix: the prediction-interval chart is too compressed, and the top header is slightly clipped."

**What we rejected.** The first layout drew the interval chart 130 px high, so the 80% and 95% rows overlapped. The automated checks passed, because they test values and not appearance.

**Decision.** Make the chart taller and add space above the header. The interval values stay the same.

**Code reference.** `screens/common.py` (chart height 220, container 240), `screens/presentation.py` (top padding); commit `c3bc325`.

**Verification.** We repeated the browser check at 1440 × 1000 and 390 × 844. The two interval rows were separate, the header was fully visible, and the page did not scroll sideways on the narrow screen.

## 7. Checking: training and tests failing under a Hebrew folder path

**Task.** Make the test command in the README work as written.

**Prompt.**

> ok check this submission
> give detailed summary on whats need to be done to get 100

**Response excerpt.**

> **Verdict:** no required item from the assignment PDF is missing, and it is already a strong submission. I don't know the grader's rubric, so I can't give a score. The remaining deductions are in robustness, "justified choices", AI-log quality and report polish.

**What we rejected.** There were three problems, one behind the other:
1. The README command failed with a `PermissionError` in the system temporary folder. The tests had passed only with an extra option.
2. With that fixed, training crashed in our real project folder. Its path contains Hebrew letters, and `threadpoolctl` could not set the thread limit there.
3. The AI's first fix skipped the limit and printed a note. Training then ran, but without a limit one Poisson fit was about 20 times slower. We did not accept that version.

**Decision.** Set the thread limit through environment variables before NumPy is imported, and use a temporary folder inside the project for the tests.

**Code reference.** `pytest.ini`, `train_evaluate.py` (top of file and `single_thread`), `checks/conftest.py`; commit `371be1d`.

**Verification.** Training under the Hebrew path took about 18 seconds, and the Poisson forecasts were identical to the saved ones. `python -m pytest checks -q` passed there and in a new environment without Hebrew in the path.

## 8. Checking: "a constant column uses scale 1" was not true

**Task.** Add tests for rules that our documentation stated but no test covered.

**Prompt.**

> fix those

It was sent with the assistant's list of missing checks.

**Response excerpt.**

> I fixed the items that don't alter the frozen results. The test suite now has 24 checks (up from 17) and all pass with the plain `python -m pytest checks -q` command.

**What we corrected.** Our documentation said that a column with one constant value in Training gets scale 1, to avoid dividing by zero. The new test showed that this did not always happen. Because of floating-point rounding, the standard deviation of a constant column can be about 1e-16 instead of 0. The rule was skipped, and the column would have been divided by that tiny number.

**Decision.** Treat any standard deviation up to 1e-12 as zero.

**Code reference.** `features.py` (`Preprocessor.fit`), `checks/test_diagnostics.py`; commit `371be1d`.

**Verification.** `test_preprocessing_rules_for_constant_and_unavailable_history` covers the rule. Re-checked: 20 copies of 0.6 give a standard deviation of 1.1e-16. No real column was affected, since the smallest Training scale is 0.1254, so the saved results did not change.

## 9. Checking: the old forecast stayed on screen after a date change

**Task.** Test the new date and hour picker from record 5 before accepting it.

**Prompt.** The same request as record 5.

**Response excerpt.**

> The hour picker kept its old value for one run after the date changed. I'll give it a per-date key and add the date to the reset key.

**What we rejected.** The AI's first picker. After a date change, the hour list kept the previous date's hour for one refresh. The old forecast therefore stayed visible under the new date.

**Decision.** Give the hour list a separate key for each date, and clear the forecast whenever the date changes.

**Code reference.** `screens/forecast.py` (`key=f'hour_{day}'` and `selection`), `checks/test_app.py`; commit `a160f4e`.

**Verification.** `test_screens_and_forecast_reveal_reset` changes the date and requires the forecast to disappear. It failed on the first picker and passed after the fix. Re-checked: removing both parts of the fix from a copy of the project makes the test fail again, with the old forecast still displayed.

## 10. Checking: a white page when opening the app

**Task.** Find out why the browser sometimes showed an empty page.

**Prompt.**

> fix white screen

**Response excerpt.**

> The server is stopped again; nothing is responding on port 8501. I’ll verify the app in Chrome and add a simple launcher so you can start it reliably from the project folder.

**What we corrected.** The app code was not the problem: the Streamlit server was not running. Earlier AI help had given us only a command to type. It was correct, but it worked only from the right folder and while its window stayed open.

**Decision.** Add a launcher that moves to its own folder, starts the server and keeps the window open if startup fails. Leave the app and model code unchanged.

**Code reference.** `start.cmd`, `howtorun.txt`, `README.md`; commit `1c95d67`.

**Verification.** Before the fix, nothing answered on port 8501. With the launcher, the server's health check returned 200, all four screens opened and a forecast worked. The launcher also worked when started from the parent folder.
