"""Assessment Results (disease uses real /predict response when available)."""
import streamlit as st

from .. import state, rules
from ..components import T, app_bar, heading, banner, chip, esc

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


def _prediction_block(pred: dict) -> None:
    probs = pred.get("probabilities", {}) if isinstance(pred, dict) else {}
    try:
        conf_pct = f"{float(pred.get('confidence')) * 100:.2f}%"
    except Exception:
        conf_pct = str(pred.get("confidence"))
    rows = ""
    for name in ("Healthy", "Late Blight", "Leaf Mold"):
        val = probs.get(name)
        if val is None:
            continue
        try:
            pct = float(val) * 100
            label = f"{pct:.2f}%"
            width = max(0.0, min(100.0, pct))
        except Exception:
            label = str(val)
            width = 0.0
        rows += (
            f'<div class="row"><span>{esc(name)}</span><span class="mono">{esc(label)}</span></div>'
            f'<div style="background:var(--surface-low);border-radius:999px;height:8px;overflow:hidden;margin:4px 0 10px 0;">'
            f'<div style="width:{width:.2f}%;height:8px;background:var(--primary);"></div></div>'
        )
    st.markdown(
        f'<div class="card"><div class="t-lg" style="margin-top:0">{esc(T("prediction_result"))}</div>'
        f'<div class="row"><span>{esc(T("predicted_class"))}</span><span class="chip info">{esc(str(pred.get("class_name","")))}</span></div>'
        f'<div class="row"><span>{esc(T("confidence"))}</span><span class="mono">{esc(conf_pct)}</span></div>'
        f'<div class="mono">{esc(T("model_meta"))}: {esc(str(pred.get("model","")))} / run {esc(str(pred.get("run","")))}</div>'
        f'<div class="t-sm" style="margin-top:12px">{esc(T("probabilities"))}</div>{rows}</div>',
        unsafe_allow_html=True,
    )


def render() -> None:
    ss = st.session_state
    app_bar()
    pred = ss.get("disease_result")
    has_real_disease = bool(pred) and "disease" not in ss.skipped
    has_real_watering = bool(ss.get("watering_result")) and "watering" not in ss.skipped
    if (not has_real_disease and "disease" not in ss.skipped) or ("watering" not in ss.skipped and not has_real_watering) or ss.get("scenario"):
        st.markdown(f'<span class="badge-mock">{esc(T("mock_badge"))}</span>', unsafe_allow_html=True)
    heading(T("r_title"), T("r_sub"), "h-lg")

    ids = [sid for sid, *_ in rules.SCENARIOS]
    names = {sid: (ar if state.is_rtl() else en) for sid, en, ar in rules.SCENARIOS}
    watering_res = ss.get("watering_result")
    base = rules.evaluate(ss.answers, ss.skipped, bool(ss.photo), None, pred, watering_res)
    cur = ss.scenario or base["auto"]
    with st.expander(T("r_preview")):
        pick = st.selectbox(T("r_preview"), ids, index=ids.index(cur), format_func=lambda s: f"{ids.index(s)+1}. {names[s]}",
                            label_visibility="collapsed", key="scenario_ctl")
        ss.scenario = None if pick == base["auto"] else pick
    res = rules.evaluate(ss.answers, ss.skipped, bool(ss.photo), ss.scenario, pred, watering_res)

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
        if ss.photo:
            st.image(ss.photo, caption=T("submitted_photo"), width="stretch")
        if pred:
            _prediction_block(pred)
        elif d.evidence or d.steps:
            with st.expander(T("r_explain")):
                st.markdown(f"<ul class='body-md'>{_bul(d.evidence + d.steps)}</ul>", unsafe_allow_html=True)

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
            st.markdown(body or '<p class="body-md">—</p>', unsafe_allow_html=True)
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
