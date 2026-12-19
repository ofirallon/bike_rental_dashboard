# AI-assisted development log

These records quote actual messages from the project conversations. Prompts marked as excerpts reproduce only the relevant part. Records 1–6 come from the original development; records 7–9 come from a later review-and-hardening session on 19 December 2026 and quote that session's actual prompts and responses. Two early records follow the same visual-change request through implementation and checking; they are not presented as invented separate chats. There are three design/planning, two implementation and four checking/debugging records. Records 5, 6 and 8 describe corrections to earlier AI proposals or claims.

## 1. Design/planning — requirements and prediction architecture

**Task:** Identify the components required for an auditable historical replay.

**Actual prompt:**

> אתה בודק קשוח של המטלה
> תסתכל על הקריטריונים (ללא מסמך כרגע) ותגיד מה חסר ומה לא חסר
> מה לשפר ומה לא
> תעשה רשימה

**Response excerpt:**

> מצאתי בתיקייה גם את מסמך המטלה, כך שאפשר לבדוק מול הדרישות עצמן.

**Decision:** Ground the design in the assignment. Separate saved-model prediction from outcome reveal, chronological model selection from Test assessment, and software evidence from the written report.

**Code/change references:** forecasting.py: forecast_hour, reveal_outcome, verify_saved; train_evaluate.py; features.py.

**Executed verification/outcome:** The recorded 17-check suite covers prediction boundaries, frozen selection and saved-model replay. checks/test_replay.py compares all five methods against saved outputs at first/last and worked Test hours. Outcomes are recorded in CHECK_RESULTS.md.

## 2. Design/planning — interface hierarchy

**Task:** Produce a prioritized UI plan that preserves the analyst's forecast workflow.

**Actual prompt:**

> כעובד UX UI
> אני רוצה שתעשה לוג של כל הדברים בUX UI שלא טובים
> אני רוצה רשימה שאשלח למתכנת שלי

**Response excerpt:**

> אעבור על המסכים והפקדים ואכין רשימת תיקוני UX/UI שאפשר להעביר למתכנת, עם הבעיה, התיקון המוצע ורמת העדיפות.

**Decision:** Separate visual corrections from prediction behaviour. Prioritize neutral outcomes, readable input sources, explicit period scopes, measured coverage and mobile layouts. Keep Forecast-before-Reveal and the Validation-selected default.

**Code/change references:** screens/presentation.py; screens/common.py; screens/compare.py; screens/inspect.py.

**Executed verification/outcome:** Browser checks exercised all four screens at 1440 × 1000 and 390 × 844. Stacked input rows and mobile navigation worked; no page-level horizontal overflow at 390px or JavaScript page errors were recorded. The summary is retained in CHECK_RESULTS.md.

## 3. Implementation — requested visual corrections

**Task:** Implement the selected 13 visual changes and three additional charts.

**Actual prompt excerpt:**

> אתה מומחה UX UI
>
> תתקן את הדברים הוויזואלים האלה

**Response excerpt:**

> הוספתי שפה חזותית משותפת: צבעים רגועים, כותרות קומפקטיות, כרטיסי מדדים ניטרליים וטבלאות עם פירוט קריא במובייל.

**Decision:** Share presentation helpers instead of duplicating styles. Use neutral metric cards, semantic input tables and interval/model-comparison/coverage charts. Format display numbers while retaining full saved precision and unavailable interval fields.

**Code/change references:** .streamlit/config.toml; screens/presentation.py; screens/common.py: interval_chart and show_forecast; screens/compare.py; screens/inspect.py.

**Executed verification/outcome:** The full suite passed 17/17 after the visual update. The revealed actual metric matched saved outcomes. Downloaded score and forecast CSVs matched saved source rows; changing the model/hour cleared the previous forecast and outcome.

## 4. Implementation — technical report from measured evidence

**Task:** Create the report without modifying fitted models or the app.

**Actual prompt:**

> create me now the last thing that is needed for this excercise
> the PDF
> and tell me if there is something more that needs to be done
> (dont do anything else)

**Response excerpt:**

> I’ll create `report.pdf` from the current code, saved results, and assignment requirements. I’ll also list any remaining submission tasks, without changing the app or doing any other work.

**Decision:** Recompute the worked replay and Bayesian calculation from saved objects. Use three actual largest-error cases, distinguish evidence from hypotheses, and report poor interval coverage.

**Code/change references:** report.pdf; report_source.html; predictions.csv; interval_metrics.csv; artifacts/models.joblib; forecasting.py.

**Executed verification/outcome:** At 2012-08-01 08:00, Ridge predicts 664.374197 against actual 681. Bayesian mean is 664.319021 and total predictive variance is 1,187.950644. Report values were checked against saved outputs; PDF checks covered page placement, text extraction and numerical values.

## 5. Checking/debugging — reject the first chart/header layout

**Task:** Check the visual implementation from record 3 in a real browser.

**Actual prompt excerpt (the same request as record 3):**

> תתקן את הדברים הוויזואלים האלה

**Response excerpt identifying the correction:**

> בצילומים זיהיתי שני פרטים שדורשים תיקון נוסף: גרף רווחי החיזוי דחוס מדי, והכותרת העליונה נחתכת מעט.

**Rejected/corrected proposal:** The first AI implementation used a 130px interval plot and insufficient top padding. Screenshots showed overlapping interval rows and a clipped header. That proposal was rejected even though numerical/UI checks passed.

**Decision and code/change references:** Increase plot/container heights to 220/240px in screens/common.py and clear the framework header using top padding in screens/presentation.py. Do not change interval endpoints to solve a layout problem.

**Executed verification/outcome:** Repeated Chromium checks showed separated 80%/95% interval rows, a readable header and stacked mobile inputs. The final recorded full suite passed 17 tests in 33.72 seconds. Temporary screenshots were removed after visual review.

## 6. Checking/debugging — correct manual startup guidance

**Task:** Diagnose the recurring white page and provide reliable startup.

**Actual prompt:**

> fix white screen

**Response excerpt:**

> The server is stopped again; nothing is responding on port 8501. I’ll verify the app in Chrome and add a simple launcher so you can start it reliably from the project folder.

**Rejected/corrected proposal:** Earlier AI assistance supplied a valid manual Streamlit command, but instructions alone did not ensure that the server stayed running or started from the correct directory. This workflow was corrected with a directory-aware launcher. The original command itself was not syntactically or numerically wrong.

**Decision and code/change references:** start.cmd selects its own folder, uses the local environment, starts port 8501, opens the browser and keeps startup failures visible. README.md and howtorun.txt explain keeping the window open. Model code was not changed to disguise a stopped server.

**Executed verification/outcome:** Initially the health URL refused the connection and no server listened on port 8501. After startup, health returned 200; all four screens, a loaded-model forecast and page reload worked in Chrome with no JavaScript errors or failed local requests. The launcher also worked when invoked from the parent folder.

## 7. Checking/debugging — independent review of the finished submission

**Task:** Audit the submitted repository against the assignment and list what stands between it and full marks.

**Actual prompt:**

> ok check this submission
> give detailed summary on whats need to be done to get 100

**Response excerpt:**

> **Verdict:** no required item from the assignment PDF is missing, and it is already a strong submission. I don't know the grader's rubric, so I can't give a score. The remaining deductions are in robustness, "justified choices", AI-log quality and report polish.

**Decision:** Treat the review as a to-do list, not a verdict. The user then asked for a score (the AI gave an estimate of about 92/100 and said it was a judgment, not a computed grade) and then asked to fix the listed items.

**Code/change references:** pytest.ini; train_evaluate.py (`single_thread`, environment variables set before numpy is imported); checks/conftest.py; checks/test_replay.py; .gitignore.

**Executed verification/outcome:** The review found that the 17 submitted checks only passed with a project-local `--basetemp`, so the README's plain test command failed with a PermissionError in the system temp folder. Running the fix in the original virtual environment, which sits under a Hebrew folder path, exposed a second failure that the ASCII-path review environment had hidden: `threadpoolctl` could not apply the BLAS thread limit and training and five tests crashed. The first fix (skip the limit with a printed note) then made one Poisson fit very slow, because threads were unlimited; setting the thread environment variables before numpy is imported restored an 18-second run with Poisson predictions bit-identical to the saved ones.

## 8. Checking/debugging — new checks contradict a documented preprocessing rule

**Task:** Add checks for behaviour the documentation promises but no test exercised, without changing any saved result.

**Actual prompt:**

> fix those

(pasted together with the AI's own earlier audit summary, which listed the items.)

**Response excerpt:**

> I fixed the items that don't alter the frozen results. The test suite now has 24 checks (up from 17) and all pass with the plain `python -m pytest checks -q` command.

**Rejected/corrected proposal:** The documentation said a column that is constant in Training gets scale 1. The new preprocessing check showed this was not true in floating point: such a column had a standard deviation of about 1e-16, not 0, so the rule never applied and the column would have been divided by a tiny number. The earlier claim was rejected, not the numbers.

**Decision and code/change references:** features.py now treats a standard deviation below 1e-12 as zero. No real Training column is affected (smallest real scale 0.1254), so the saved preprocessing values are unchanged. New checks are in checks/test_diagnostics.py and checks/test_app.py: grouped coverage, hourly residuals, largest-error tie order, preprocessing edge rules, app-path forecasts equal to saved predictions on missing-input hours, labels for unavailable intervals, the Seasonal Baseline lookup display and the Bayesian noise rule with the new result files.

**Executed verification/outcome:** The final suite passed 25 tests in 51.9 seconds in the original Hebrew-path environment and 25 tests in 62.4 seconds in a fresh ASCII-path environment installed from requirements.txt. Regenerated result files matched the committed ones.

## 9. Design/planning — Bayesian noise rule, grid edge and the Poisson fit

**Task:** Close the remaining "justified choices" gaps without selecting anything on Test data.

**Actual prompt:**

> I want a 100

**Response excerpt:**

> One last quantification so my Bayesian recommendation rests on evidence. I'll compute Validation-only coverage for different noise levels (not Test, to avoid snooping).

**Rejected/corrected proposal:** The submitted design chose the Bayesian noise level by Validation MAE, which picked the smallest multiplier (×0.5) and produced Test coverage of 61.62% for the nominal 80% interval and 74.67% for nominal 95%. The Validation-only noise table showed that MAE barely depends on the noise level (50.233 to 50.303 across ×0.25 to ×4) while Validation 80% coverage ranges from 48% to 90%. Selecting noise by MAE therefore rewards overconfident intervals, so that rule was replaced.

**Decision:** Fix the noise variance at the Training OLS estimate (multiplier 1) and select only the prior precision by Validation MAE. Keep the submitted penalty grids: every curve is monotone towards zero penalty, so widening the grid under the strict lowest-Validation-MAE rule only moves the edge. Instead, save Validation-only evidence of the plateau (grid_sensitivity.csv) and a per-method Training/Validation/Test comparison (generalization_gap.csv) to document that Poisson fits Training well (MAE 37.5) but generalises poorly (Validation 84.0, Test 86.7, largest Test forecast 2,533 against a largest actual count of 977).

**Code/change references:** train_evaluate.py (noise rule, `sensitivity` probe, `generalization_gap.csv`); config.json; README.md; CHECK_RESULTS.md; report_source.html and report.pdf (pages 6–9 rewritten with the regenerated numbers).

**Executed verification/outcome:** New Bayesian Test MAE 48.9703 with Test coverage 72.41% (80%) and 83.67% (95%); Baseline, Ridge, Lasso and Poisson predictions and the other result files are bit-identical to the submitted ones. The new Bayesian rule, the labels and both new CSVs are asserted by a check. The report was rebuilt with the same 15-page layout. The coverage remains below nominal, and the report says so.
