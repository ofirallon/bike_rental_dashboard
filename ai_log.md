# AI-assisted development log

We used an AI coding assistant (Claude, in Claude Code) for design, implementation and checking. Every prompt below is quoted as we actually sent it. Hebrew prompts are followed by an English translation. Response excerpts are quoted from the assistant's actual replies. Records 1, 5 and 6 come from a review session on 19 December 2026; the others come from a second session on 22 December 2026.

There are two design, two implementation and three checking/debugging records. Records 1, 4, 5, 6 and 7 describe an AI proposal or claim that we rejected or corrected.

| # | Type | Topic | Rejected or corrected? |
|---|---|---|---|
| 1 | Design | Bayesian noise rule | Yes |
| 2 | Design | Weather after a large error: what belongs in the submitted model | No |
| 3 | Implementation | Forecast screen: date and hour picker, inputs table, model settings | No |
| 4 | Implementation | Report failure analysis rewritten from the data | Yes |
| 5 | Checking/debugging | Tests failing under the Hebrew folder path | Yes |
| 6 | Checking/debugging | New check contradicts a documented preprocessing rule | Yes |
| 7 | Checking/debugging | Hour picker keeps the old hour after a date change | Yes |

## 1. Design — how to set the Bayesian noise level

**Task:** Decide how the Bayesian model's observation-noise variance is chosen, without using Test data.

**Prompt:**

> I want a 100

(This followed the assistant's audit, which listed weak "justified choices", including the Bayesian noise rule.)

**Response excerpt:**

> One last quantification so my Bayesian recommendation rests on evidence. I'll compute Validation-only coverage for different noise levels (not Test, to avoid snooping).

**Rejected/corrected proposal:** Our first design chose the noise multiplier by Validation MAE. That picked the smallest multiplier (×0.5) and gave Test coverage of only 61.62% for the 80% interval and 74.67% for the 95% interval. The Validation-only table showed why: MAE hardly depends on the noise level (50.233 to 50.303 across ×0.25 to ×4), while Validation 80% coverage ranges from 48% to 90%. Choosing noise by MAE rewards intervals that are too narrow, so we dropped that rule.

**Decision:** The noise variance is fixed at the Training OLS estimate (2,359.96, multiplier 1), and only the prior precision is chosen by Validation MAE. The report says openly that this change was made after the earlier Test coverage had been seen.

**Code/change reference:** train_evaluate.py (noise rule and Validation-only `sensitivity` probe written to grid_sensitivity.csv); config.json; report pages 6–9.

**Verification/outcome:** Bayesian Test MAE 48.9703, Test coverage 72.41% (80%) and 83.67% (95%). Baseline, Ridge, Lasso and Poisson predictions stayed bit-identical. A check asserts the noise rule and the sensitivity file. Coverage is still below nominal, and the report says so.

## 2. Design — weather after the largest error: report it, don't change the model

**Task:** Understand the largest Ridge error (2012-10-02 08:00: actual 134, forecast 547.80) and decide what, if anything, to change.

**Prompt:**

> 2012-10-02 08:00:00
> מה קרה בזמן הזה שהטעות גדולה כל כך

*English translation:* "2012-10-02 08:00:00 — what happened at this time that the error is so large?"

**Response excerpt:**

> לפי הנתונים עצמם, **ככל הנראה ירד גשם.**

*English translation:* "According to the data itself, **it most likely rained.**"

**Decision:** The source rows show `weathersit` 3 (light rain) from 06:00 to 11:00 that day, and registered riders fell from 744 the previous day to 128. The assignment allows only temperature, humidity and wind from the previous hour as weather inputs, so `weathersit` is not a permitted predictor. We therefore did not add it to the submitted model. Adding it after looking at Test errors would also turn Test into a selection set. Instead, the report states the association, and it proposes previous-hour `weathersit` as a labelled extension to be selected on Validation and assessed on a later, untouched period.

**Code/change reference:** report_source.html (failure cases 1 and 3, improvement table). There is no change to features.py or the saved models.

**Verification/outcome:** We checked the hour.csv rows for 2012-10-01 and 2012-10-02 (05:00–11:00) directly. The measured pattern is in record 4.

## 3. Implementation — forecast screen: date and hour picker, inputs table, model settings

**Task:** Fix usability problems that an external review raised on the Forecast one hour screen.

**Prompt:**

> this what the other reviewer said
> it was a bit before our changes so maybe not all of the creticue apply
> so check and update what you can do
> and what we can do

(This was sent together with the pasted review.)

**Response excerpt:**

> Most points still apply.

**Decision:** We accepted these changes:
- The single list of 3,632 Test hours became a date picker plus an hour list for that date. Only observed hours are listed, so missing hours can never be forecast.
- Model settings are shown under the forecast instead of inside a closed section.
- The inputs table shows calendar values and counts as whole numbers (8, not 8.00) and "Not needed" when no Training replacement was used.
- The caption no longer shows the internal column name `model_value`.

We kept the existing Forecast-then-Reveal workflow.

**Code/change reference:** screens/forecast.py; screens/common.py (`input_value`, `show_forecast`); screens/presentation.py (`model_details`); checks/test_app.py (`test_worked_hour_inputs_table`).

**Verification/outcome:** A new check opens 2012-08-01 08:00 with Ridge. It asserts forecast 664.37, inputs 487/760/788 and 300.4167, "Not needed", whole-number calendar values and the settings table. The full suite passed: 26 checks in 35.9 seconds.

## 4. Implementation — report failure analysis rewritten from the data

**Task:** Correct the report's failure analysis after record 2.

**Prompt:**

> yeah fix the pdf erro

**Response excerpt:**

> The pattern is strong across the whole Test period. When the previous hour was rainy (`weathersit` 3, 242 hours), Ridge overpredicts by an average of 43 rentals.

**Rejected/corrected proposal:** The earlier report text, written with AI help, said for failure case 1 that "the data do not identify an external cause". The data did record light rain, so we rejected that sentence.

**Decision:**
- Failure cases 1 and 3 now cite the recorded `weathersit` 3 hours as an association, not a proven cause.
- Case 3 adds the Test-wide comparison: mean signed residual −43.37 after weathersit-3 hours (n=242), against +8.20 (n=2,280) and +2.05 (n=1,105) after categories 1 and 2. Five of the six overpredictions among the ten largest errors follow a weathersit-3 hour.
- The improvement table proposes the weather extension from record 2.

**Code/change reference:** report_source.html (Part 4, failure cases and improvement table); report.pdf rebuilt.

**Verification/outcome:** We computed the residuals from predictions.csv joined to hour.csv on the previous hour; 5 Test hours have no previous-hour row and are excluded. The PDF still has 15 pages, and the new sentences were found in the extracted PDF text.

## 5. Checking/debugging — tests failing under the Hebrew folder path

**Task:** Audit the submitted repository and make the README's plain test command work.

**Prompt:**

> ok check this submission
> give detailed summary on whats need to be done to get 100

**Response excerpt:**

> **Verdict:** no required item from the assignment PDF is missing, and it is already a strong submission. I don't know the grader's rubric, so I can't give a score. The remaining deductions are in robustness, "justified choices", AI-log quality and report polish.

**Rejected/corrected proposal:**
- The 17 checks only passed with a project-local `--basetemp`; the README's plain command failed with a PermissionError in the system temp folder.
- The first fix, run in our real environment (which sits under a Hebrew folder path), exposed a second failure: `threadpoolctl` could not apply the BLAS thread limit, so training and five tests crashed.
- The AI's next fix skipped the limit with a printed note, but then one Poisson fit became very slow because threads were unlimited. We rejected that version too.

**Decision:** pytest.ini sets a project-local temporary folder. The thread-limit environment variables are set before numpy is imported.

**Code/change reference:** pytest.ini; train_evaluate.py (`single_thread`); checks/conftest.py.

**Verification/outcome:** Training ran in about 18 seconds with Poisson predictions bit-identical to the saved ones. The plain `python -m pytest checks -q` passed in the Hebrew-path environment and in a fresh environment installed from requirements.txt.

## 6. Checking/debugging — a new check contradicts a documented preprocessing rule

**Task:** Add checks for documented behaviour that no test covered, without changing any saved result.

**Prompt:**

> fix those

(This was sent together with the assistant's earlier audit list.)

**Response excerpt:**

> I fixed the items that don't alter the frozen results. The test suite now has 24 checks (up from 17) and all pass with the plain `python -m pytest checks -q` command.

**Rejected/corrected proposal:** The documentation said a column that is constant in Training gets scale 1. The new preprocessing check showed this was false in floating point: such a column had a standard deviation of about 1e-16, not 0, so the rule never applied and the column would have been divided by a tiny number.

**Decision:** features.py treats a standard deviation below 1e-12 as zero. No real Training column is affected (the smallest real scale is 0.1254), so the saved preprocessing is unchanged.

**Code/change reference:** features.py; checks/test_diagnostics.py; checks/test_app.py.

**Verification/outcome:** The suite passed 25 checks in 51.9 seconds in our environment and 25 in a fresh environment. Regenerated result files matched the committed ones.

## 7. Checking/debugging — the hour picker keeps the old hour after a date change

**Task:** Check the new date and hour picker from record 3 before accepting it.

**Prompt:** The same request as record 3.

**Response excerpt:**

> The hour picker kept its old value for one run after the date changed. I'll give it a per-date key and add the date to the reset key.

**Rejected/corrected proposal:** The AI's first picker implementation failed the check written for it. After the date changed, the hour widget kept the previous date's hour for one rerun, so a forecast for the old hour stayed on screen. That broke the rule that changing the selection clears the previous result.

**Decision:** The hour widget is keyed by date (`key=f'hour_{day}'`), and the date is part of the selection that clears results.

**Code/change reference:** screens/forecast.py; checks/test_app.py (`test_screens_and_forecast_reveal_reset`).

**Verification/outcome:** The check failed against the first version (a metric was still shown after the date change). After the fix it passed, and so did the full suite (26 checks). We also confirmed that no Test date is completely empty; 2012-10-29 has only 00:00, and the picker lists just that hour.
