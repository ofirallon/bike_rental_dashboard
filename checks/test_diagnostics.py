"""Checks for grouped diagnostics, preprocessing edge rules and app/saved-result agreement."""
import numpy as np
import pandas as pd
from evaluation import interval_audit, largest_errors, residual_summary
from features import FLAGS, HISTORY, Preprocessor, build_features
from forecasting import forecast_hour, verify_saved
from models import MODEL_NAMES


def interval_fixture():
    rows = pd.DataFrame(dict(
        timestamp=pd.to_datetime(['2012-08-01 08:00', '2012-08-02 08:00', '2012-08-03 08:00', '2012-08-01 09:00']),
        workingday=[1, 1, 0, 0], cnt=[5, 10, 11, 3], lower_80=0., upper_80=10., lower_95=0., upper_95=10.))
    return pd.concat([rows.assign(model='Poisson'), rows.assign(model='Bayesian')], ignore_index=True)


def test_grouped_coverage_uses_group_n_and_marks_empty_group_unavailable():
    audit = interval_audit(interval_fixture())
    one = audit.loc[audit.model.eq('Poisson') & audit.level.eq(80)].set_index(['grouping', 'group'])
    assert one.loc[('overall', 'all'), 'n'] == 4 and np.isclose(one.loc[('overall', 'all'), 'coverage'], 3/4)
    assert one.loc[('overall', 'all'), 'mean_width'] == 10
    # The count of 10 equals the upper endpoint and is covered; 11 is not.
    assert one.loc[('hour', '8'), 'n'] == 3 and np.isclose(one.loc[('hour', '8'), 'coverage'], 2/3)
    assert one.loc[('hour', '9'), 'n'] == 1 and one.loc[('hour', '9'), 'coverage'] == 1
    assert one.loc[('hour', '10'), 'n'] == 0 and np.isnan(one.loc[('hour', '10'), 'coverage'])
    assert np.isnan(one.loc[('hour', '10'), 'mean_width'])
    assert one.loc[('workingday', '1'), 'n'] == 2 and one.loc[('workingday', '1'), 'coverage'] == 1
    assert one.loc[('workingday', '0'), 'n'] == 2 and one.loc[('workingday', '0'), 'coverage'] == .5
    assert set(audit.model) == {'Poisson', 'Bayesian'} and set(audit.level) == {80, 95}


def test_hourly_residuals_are_signed_means_with_unavailable_empty_hours():
    rows = pd.DataFrame(dict(
        timestamp=pd.to_datetime(['2012-08-01 07:00', '2012-08-02 07:00', '2012-08-01 08:00', '2012-08-01 08:00']),
        error=[10., -4., 5., 999.], model=['Ridge', 'Ridge', 'Ridge', 'Lasso']))
    summary = residual_summary(rows, 'Ridge')
    assert list(summary.hour) == list(range(24)) and (summary.model == 'Ridge').all()
    by_hour = summary.set_index('hour')
    assert by_hour.loc[7, 'mean_residual'] == 3 and by_hour.loc[7, 'n'] == 2  # opposite signs partly cancel
    assert by_hour.loc[8, 'mean_residual'] == 5 and by_hour.loc[8, 'n'] == 1  # other models are ignored
    assert by_hour.loc[0, 'n'] == 0 and np.isnan(by_hour.loc[0, 'mean_residual'])


def test_largest_errors_order_is_deterministic_for_ties():
    frame = pd.DataFrame(dict(
        timestamp=['2012-08-05 10:00', '2012-08-01 10:00', '2012-08-03 10:00', '2012-08-02 10:00', '2012-08-04 10:00'],
        abs_error=[7., 7., 9., 7., 1.], period='Test', model='Ridge'))
    frame = pd.concat([frame, frame.assign(model='Lasso', abs_error=100.), frame.assign(period='Validation', abs_error=100.)])
    top = largest_errors(frame, 'Ridge', k=4)
    assert list(top.timestamp) == ['2012-08-03 10:00', '2012-08-01 10:00', '2012-08-02 10:00', '2012-08-05 10:00']
    pd.testing.assert_frame_equal(top, largest_errors(frame.sample(frac=1, random_state=3), 'Ridge', k=4))


def test_preprocessing_rules_for_constant_and_unavailable_history():
    ts = pd.date_range('2011-01-01', periods=26, freq='h')
    observed = pd.DataFrame(dict(timestamp=ts, cnt=np.arange(1, 27), holiday=0, workingday=0, temp=.5, hum=.6, windspeed=.1))
    raw = build_features(observed)
    prep = Preprocessor.fit(raw)
    # Constant weather columns use scale 1; a column with no Training history uses replacement 0 and keeps its flag.
    assert prep.scales['prev_hour_temp'] == 1 and prep.scales['prev_hour_hum'] == 1
    assert prep.medians['prev_week_cnt'] == 0 and raw['prev_week_cnt_missing_flag'].eq(1).all()
    x = prep.transform(raw)
    assert (x['prev_week_cnt'] == 0).all() and x['prev_week_cnt_missing_flag'].eq(1).all()
    assert np.isfinite(x).all().all()
    assert list(x) == prep.feature_names and set(FLAGS) <= set(x) and set(HISTORY) <= set(x)


def test_app_path_matches_saved_predictions_on_missing_input_hours(fitted):
    observed, bundle, saved = fitted['observations'], fitted['bundle'], fitted['predictions']
    test = observed.loc[observed.period.eq('Test')]
    raw = build_features(observed).loc[pd.DatetimeIndex(test.timestamp)]
    missing = list(raw.index[raw[FLAGS].sum(axis=1) > 0])
    assert len(missing) > 50  # the Test period really contains hours with missing history
    rng = np.random.default_rng(0)
    hours = [missing[i] for i in rng.choice(len(missing), 10, replace=False)]
    hours += [raw.index[i] for i in rng.choice(len(raw), 3, replace=False)]
    for hour in hours:
        for name in MODEL_NAMES:
            result = forecast_hour(observed, bundle, hour, name)
            verify_saved(result, saved)
            if hour in missing:
                flags = result['inputs'].set_index('input')
                assert flags.loc[HISTORY, 'missing'].any()
                filled = flags.loc[flags.missing & flags.index.isin(HISTORY)]
                assert np.allclose(filled.replacement.astype(float), [bundle['preprocessor'].medians[c] for c in filled.index])


def test_intervals_unavailable_without_distribution_and_baseline_lookup(fitted):
    observed, bundle = fitted['observations'], fitted['bundle']
    hour = pd.Timestamp('2012-08-01 08:00')
    for name in ['Seasonal Baseline', 'Ridge', 'Lasso']:
        result = forecast_hour(observed, bundle, hour, name)
        assert all(np.isnan(result[c]) for c in ['lower_80', 'upper_80', 'lower_95', 'upper_95', 'obs_var', 'coef_var', 'tot_var'])
    for name in ['Poisson', 'Bayesian']:
        assert np.isfinite(forecast_hour(observed, bundle, hour, name)['lower_95'])
    baseline = forecast_hour(observed, bundle, hour, 'Seasonal Baseline')
    groups = pd.read_csv(fitted['folder'] / 'baseline_groups.csv').set_index(['hour', 'workingday'])
    look = baseline['lookup']
    assert look['found'] and (look['hour'], look['workingday']) == (8, 1)
    assert np.isclose(look['mean'], groups.loc[(8, 1), 'mean']) and look['n'] == groups.loc[(8, 1), 'n']
    assert np.isclose(baseline['scored_forecast'], look['mean'])


def test_bayesian_noise_rule_labels_and_companion_files(fitted):
    folder, config = fitted['folder'], fitted['config']
    candidates = pd.read_csv(folder / 'validation_results.csv')
    # Noise is the Training OLS estimate (multiplier 1), not tuned by Validation MAE.
    bayesian = candidates.loc[candidates.Model.eq('Bayesian')]
    assert len(bayesian) == 3 and set(bayesian.Parameters.map(lambda s: __import__('json').loads(s)['noise_multiplier'])) == {1.0}
    assert np.isclose(config['selected_settings']['Bayesian']['sigma2_noise'], config['bayesian_noise_estimation']['training_estimate'])
    # The Ridge input-set experiment rows carry an explicit label and input-set name.
    assert set(candidates.experiment) == {'principal', 'ridge_input_set_calendar_only'}
    assert set(candidates.loc[candidates.experiment.eq('ridge_input_set_calendar_only'), 'input_set']) == {'Calendar only'}
    assert set(candidates.loc[candidates.experiment.eq('principal') & candidates.Model.eq('Ridge'), 'input_set']) == {'Full required inputs'}
    # Validation-only sensitivity: the submitted selection reproduces validation_results.csv; nothing is adopted from the probe.
    sensitivity = pd.read_csv(folder / 'grid_sensitivity.csv')
    chosen = sensitivity.loc[sensitivity.selected_in_submission & ~sensitivity.model.str.contains('noise multiplier')]
    assert len(chosen) == 5 and np.allclose(chosen.difference_to_selected, 0)
    saved = candidates.loc[candidates.selected].set_index(['experiment', 'Model']).MAE
    assert np.isclose(chosen.loc[chosen.model.eq('Ridge'), 'validation_MAE'].iloc[0], saved[('principal', 'Ridge')])
    assert np.isclose(chosen.loc[chosen.model.eq('Ridge, calendar only'), 'validation_MAE'].iloc[0], saved[('ridge_input_set_calendar_only', 'Ridge')])
    noise = sensitivity.loc[sensitivity.setting.eq('noise_multiplier')].sort_values('value')
    assert noise.validation_coverage_80.is_monotonic_increasing and noise.validation_coverage_95.is_monotonic_increasing
    # Generalisation gap agrees with the saved Test metrics and is reported for all five methods.
    gap = pd.read_csv(folder / 'generalization_gap.csv').set_index('Model')
    metrics = pd.read_csv(folder / 'metrics.csv').set_index('Model')
    assert list(gap.index) == list(MODEL_NAMES)
    assert np.allclose(gap.Test_MAE, metrics.loc[gap.index, 'MAE'])
    assert (gap.Training_hours == 11539).all() and (gap.Max_Test_forecast > 0).all()
