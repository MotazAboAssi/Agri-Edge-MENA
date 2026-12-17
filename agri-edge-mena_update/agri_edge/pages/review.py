"""Final Submission — submits real disease/watering assessments when included."""
import streamlit as st

from .. import state, api
from ..components import T, app_bar, heading, chip, dock, esc, ctx_parts


def _submit() -> bool:
    ss = st.session_state
    if ss.get("watering_request_inflight"):
        return False
    ss.watering_error = None

    # Disease: already predicted on disease page (real API). No re-submit here.
    if "disease" not in ss.skipped:
        if not (ss.photo and ss.disease_result):
            ss.disease_error = ss.disease_error or "prediction_required"
            state.go("disease")
            return False

    # Watering: real backend assessment
    if "watering" not in ss.skipped:
        ss.watering_request_inflight = True
        try:
            with st.spinner(T("submitting")):
                answers = api.build_watering_answers(ss.answers)
                ss.watering_result = api.assess_watering(answers, strict=False)
                ss.watering_error = None
        except Exception as exc:
            ss.watering_result = None
            ss.watering_error = str(exc)
            return False
        finally:
            ss.watering_request_inflight = False
    else:
        ss.watering_result = None
        ss.watering_error = None

    ss.scenario = None
    state.go("results")
    return True


def render() -> None:
    ss = st.session_state
    app_bar()
    heading(T("ready"), level="h-sm")
    heading(T("final_sub"), T("final_sub_text"), "h-lg")

    disease_done = bool(ss.photo) and bool(ss.disease_result) and "disease" not in ss.skipped
    disease_label = T("completed") if ss.disease_result else T("photo_staged")
    watering_done = bool(ss.watering_result) and "watering" not in ss.skipped
    watering_label = T("completed") if watering_done else T("completed")
    mods = [
        (T("st_disease"), "disease", disease_done, disease_label),
        (T("st_watering"), "watering", ("watering" not in ss.skipped), watering_label),
        (T("st_nutrient"), "nutrient", "nutrient" not in ss.skipped, T("completed")),
    ]
    rows = "".join(
        f'<div class="row"><span class="t-sm" style="margin:0">{esc(name)}</span>'
        f'{chip(ok_text, "ok") if ok else chip(T("skipped"), "skip")}</div>'
        for name, _, ok, ok_text in mods)
    st.markdown(f'<div class="card"><div class="t-lg" style="margin-top:0">{esc(T("included"))}</div>{rows}</div>',
                unsafe_allow_html=True)

    ctx = " · ".join(ctx_parts(("C01", "C02", "C04")))
    st.markdown(f'<p class="body-md">{esc(T("skipped_note"))} {esc(T("crop"))}: {esc(ctx)}.</p>', unsafe_allow_html=True)

    if ss.get("watering_error"):
        st.markdown(f'<div class="banner err">{esc(T("watering_error"))} ({esc(str(ss.watering_error))})</div>', unsafe_allow_html=True)
    if ss.get("disease_error") and "disease" not in ss.skipped and not ss.disease_result:
        st.markdown(f'<div class="banner err">{esc(T("disease_error"))} ({esc(str(ss.disease_error))})</div>', unsafe_allow_html=True)

    p = dock(skip=False, next_label=T("submit"), next_key="submit")
    if p["back"]:
        state.go("nutrient")
    if p["next"]:
        _submit()
