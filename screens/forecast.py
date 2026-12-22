import streamlit as st
from forecasting import forecast_hour, verify_saved
from screens.common import show_forecast


def render(ctx):
    st.header('Forecast one hour')
    st.write('Replay a forecast issued at the start of an observed Test hour. Completed earlier hours supply history; the target outcome is revealed separately.')
    observed, bundle = ctx['observations'], ctx['bundle']
    hours = observed.loc[observed.period.eq('Test'), 'timestamp']
    first, last = hours.min().date(), hours.max().date()
    names = ctx['config']['model_order']
    date_col, hour_col, model_col = st.columns([2,1,2])
    day = date_col.date_input('Test date', value=first, min_value=first, max_value=last, format='YYYY-MM-DD')
    day_hours = hours[hours.dt.date.eq(day)].tolist()
    name = model_col.selectbox('Select a model', names, index=names.index(bundle['default']))
    if not day_hours:
        hour_col.selectbox('Hour', ['None'], disabled=True)
        st.info(f'No observed Test hours on {day:%Y-%m-%d}. Missing hours are never forecast as zero; choose another date.')
        return
    hour = hour_col.selectbox('Hour', day_hours, format_func=lambda t: t.strftime('%H:%M'), key=f'hour_{day}',
                              help='Only hours with a recorded count are listed; missing hours are omitted.')
    selection = (day, hour, name, bundle['run_id'])
    if st.session_state.get('forecast_selection') != selection:
        st.session_state.forecast_selection = selection
        st.session_state.pop('forecast_result', None)
        st.session_state.forecast_revealed = False
    if st.button('Forecast', type='primary'):
        try:
            result = forecast_hour(observed, bundle, hour, name)
            verify_saved(result, ctx['tables']['predictions'])
            st.session_state.forecast_result = result
            st.session_state.forecast_revealed = False
        except ValueError as exc:
            st.error(str(exc))
    result = st.session_state.get('forecast_result')
    if result is not None:
        if st.button('Reveal actual count'):
            st.session_state.forecast_revealed = True
        show_forecast(result, observed, st.session_state.get('forecast_revealed', False),ctx['tables']['interval_metrics'])
    else:
        st.info('Press Forecast to construct the inputs and apply the saved model.')
