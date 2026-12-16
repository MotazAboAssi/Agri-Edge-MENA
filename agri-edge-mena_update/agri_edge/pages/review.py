"""Final Submission — single submit of all staged data."""
import time
import streamlit as st
from .. import state
from ..components import T, app_bar, heading, chip, dock, esc, ctx_parts
from ..questions import QS, label


def render() -> None:
    ss, A, lg = st.session_state, st.session_state.answers, state.lang()
    app_bar()
    heading(T("ready"), level="h-sm")
    heading(T("final_sub"), T("final_sub_text"), "h-lg")

    mods = [
        (T("st_disease"), "disease", bool(ss.photo) and "disease" not in ss.skipped, T("photo_staged")),
        (T("st_watering"), "watering", "watering" not in ss.skipped, T("completed")),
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

    p = dock(skip=False, next_label=T("submit"), next_key="submit")
    if p["back"]:
        state.go("nutrient")
    if p["next"]:
        with st.spinner(T("submitting")):
            time.sleep(1.0)  # mock network latency — swap for a real API call
        ss.scenario = None
        state.go("results")
