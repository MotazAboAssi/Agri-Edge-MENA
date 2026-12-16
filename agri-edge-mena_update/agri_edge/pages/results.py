"""Assessment Results (V4 contract, mock backend data)."""
from pathlib import Path
import streamlit as st
from .. import state, rules
from ..components import T, app_bar, heading, banner, chip, esc

ASSETS = Path(__file__).resolve().parents[2] / "assets"
KIND_CHIP = {"info": "info", "warn": "warn", "err": "err", "ok": "ok"}


def _bul(items: list) -> str:
    return "".join(f"<li>{esc(state.pick(i))}</li>" for i in items)


def _module_card(heading_key: str, m: rules.Module) -> None:
    st.markdown(f'<div class="t-lg">{esc(T(heading_key))}</div>', unsafe_allow_html=True)
    if m.state == "skipped":
        st.markdown(f'<div class="card low"><span class="chip skip">{esc(T("skipped"))}</span>'
                    f'<p class="body-md" style="margin-top:8px">{esc(T("skipped_note"))}</p></div>', unsafe_allow_html=True)
        return
    meta = ""
    if m.status_id:
        meta = (f'<div class="mono" style="margin:6px 0">status_id: {esc(m.status_id)}'
                + (f' · {esc(m.rule_id)}' if m.rule_id else "") + "</div>")
    st.markdown(
        f'<div class="card"><div class="h-sm" style="margin-top:0">{esc(state.pick(m.title))}</div>{meta}'
        f'<p class="body-md" style="color:var(--on-surface)">{esc(state.pick(m.text))}</p></div>',
        unsafe_allow_html=True)


def render() -> None:
    ss = st.session_state
    app_bar()
    st.markdown(f'<span class="badge-mock">{esc(T("mock_badge"))}</span>', unsafe_allow_html=True)
    heading(T("r_title"), T("r_sub"), "h-lg")

    ids = [sid for sid, *_ in rules.SCENARIOS]
    names = {sid: (ar if state.is_rtl() else en) for sid, en, ar in rules.SCENARIOS}
    base = rules.evaluate(ss.answers, ss.skipped, bool(ss.photo), None)
    cur = ss.scenario or base["auto"]
    with st.expander(T("r_preview")):
        pick = st.selectbox(T("r_preview"), ids, index=ids.index(cur), format_func=lambda s: f"{ids.index(s)+1}. {names[s]}",
                            label_visibility="collapsed", key="scenario_ctl")
        ss.scenario = None if pick == base["auto"] else pick
    res = rules.evaluate(ss.answers, ss.skipped, bool(ss.photo), ss.scenario)

    if res["banner"]:
        banner(state.pick(res["banner"][1]), res["banner"][0])

    d, w, n = res["disease"], res["watering"], res["nutrient"]
    def st_chip(m): return chip(T("skipped"), "skip") if m.state == "skipped" else chip(T("completed"), "ok")
    st.markdown(
        f'<div class="card"><div class="t-lg" style="margin-top:0">{esc(T("r_summary"))}</div>'
        f'<div class="mono">rule_version: v4.0</div><p class="body-md">{esc(T("r_summary_text"))}</p>'
        f'<div class="row"><span>{esc(T("m_disease"))}</span>{st_chip(d)}</div>'
        f'<div class="row"><span>{esc(T("m_watering"))}</span>{st_chip(w)}</div>'
        f'<div class="row"><span>{esc(T("m_nutrients"))}</span>{st_chip(n)}</div></div>', unsafe_allow_html=True)

    # Disease classification
    _module_card("st_disease", d)
    if d.state != "skipped":
        c1, c2 = st.columns(2)
        c1.image(ss.photo or str(ASSETS / "leaf_sample.jpg"), caption=T("submitted_photo"), width="stretch")
        c2.image(str(ASSETS / "gradcam_overlay.png"), caption=T("gradcam"), width="stretch")
        with st.expander(T("r_explain")):
            st.markdown(f"<ul class='body-md'>{_bul(d.steps)}</ul>", unsafe_allow_html=True)

    # Watering
    _module_card("st_watering", w)
    if w.state != "skipped" and (w.evidence or w.steps):
        with st.expander(T("r_evidence")):
            st.markdown(f"<ul class='body-md'>{_bul(w.evidence + w.steps)}</ul>", unsafe_allow_html=True)

    # Nutrients
    _module_card("st_nutrient", n)
    if n.state != "skipped":
        with st.expander(T("r_evidence")):
            body = ""
            for key, items in (("observed_evidence", n.evidence), ("context_warnings", n.warnings),
                               ("missing_or_conflicting_fields", n.missing)):
                if items:
                    body += f'<div class="mono">{key}</div><ul class="body-md">{_bul(items)}</ul>'
            st.markdown(body or f'<p class="body-md">—</p>', unsafe_allow_html=True)
        if n.steps:
            with st.expander(T("r_next")):
                st.markdown(f"<ul class='body-md'>{_bul(n.steps)}</ul>", unsafe_allow_html=True)

    with st.expander(T("r_sources")):
        st.json({k: v for k, v in ss.answers.items()}, expanded=False)

    banner(T("r_disclaimer"), "warn")
    st.markdown(f'<p class="body-sm">{esc(T("r_note"))}</p>', unsafe_allow_html=True)
    if st.button(T("r_restart"), type="primary", width="stretch", key="restart"):
        state.reset()
        st.rerun()
