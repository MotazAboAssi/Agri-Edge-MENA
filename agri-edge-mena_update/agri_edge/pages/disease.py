"""Disease Classification — real backend prediction via POST /predict."""
from __future__ import annotations

import streamlit as st

from .. import state, icons, api
from ..components import T, app_bar, heading, stepper, dock, banner, esc


def _size(n: int) -> str:
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{max(1, round(n / 1024))} KB"


def _guess_content_type(name: str) -> str:
    lower = (name or "").lower()
    if lower.endswith(".png"):
        return "image/png"
    if lower.endswith(".webp"):
        return "image/webp"
    return "image/jpeg"


def _clear_prediction() -> None:
    ss = st.session_state
    ss.disease_result = None
    ss.disease_error = None


def _stage(data: bytes, name: str, content_type: str | None = None) -> None:
    ss = st.session_state
    errs = api.validate_image_bytes(data, name)
    if errs:
        ss.photo = None
        ss.photo_meta = None
        ss.photo_content_type = None
        ss.disease_result = None
        ss.disease_error = errs[0]
        ss.photo_mode = None
        ss.errors = {"photo"}
        st.rerun()
    ss.photo = data
    ss.photo_meta = {"name": name, "size": len(data)}
    ss.photo_content_type = content_type or _guess_content_type(name)
    ss.photo_mode = None
    ss.disease_result = None
    ss.disease_error = None
    ss.skipped.discard("disease")
    ss.errors.discard("photo")
    st.rerun()


def _run_prediction() -> None:
    ss = st.session_state
    if not ss.photo:
        ss.errors = {"photo"}
        return
    errs = api.validate_image_bytes(ss.photo, (ss.photo_meta or {}).get("name", "leaf.jpg"))
    if errs:
        ss.disease_result = None
        ss.disease_error = errs[0]
        ss.errors = {"photo"}
        return
    try:
        with st.spinner(T("disease_running")):
            result = api.predict_disease(
                ss.photo,
                filename=(ss.photo_meta or {}).get("name", "leaf.jpg"),
                content_type=ss.photo_content_type,
            )
        ss.disease_result = result
        ss.disease_error = None
        ss.errors.discard("photo")
    except Exception as exc:
        ss.disease_result = None
        ss.disease_error = str(exc)


def _error_message(code_or_msg: str | None) -> str:
    mapping = {
        "empty": T("invalid_image"),
        "too_large": T("image_too_large"),
        "bad_type": T("bad_image_type"),
        "too_many_pixels": T("image_too_many_pixels"),
        "invalid_image": T("invalid_image"),
        "prediction_required": T("disease_need_prediction"),
    }
    if not code_or_msg:
        return T("disease_error")
    if code_or_msg in mapping:
        return mapping[code_or_msg]
    # network / http / malformed / other
    low = str(code_or_msg).lower()
    if "malformed" in low or "json" in low or "missing" in low:
        return f'{T("malformed_response")} ({code_or_msg})'
    if "connection" in low or "timed out" in low or "failed to establish" in low or "unreachable" in low:
        return f'{T("api_unavailable")} ({code_or_msg})'
    return f'{T("disease_error")} ({code_or_msg})'


def _render_prediction(result: dict) -> None:
    probs = result.get("probabilities", {}) if isinstance(result, dict) else {}
    conf = result.get("confidence")
    try:
        conf_pct = f"{float(conf) * 100:.2f}%"
    except Exception:
        conf_pct = str(conf)
    rows = ""
    for name in api.CLASS_NAMES:
        val = probs.get(name)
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
        f'<div class="row"><span>{esc(T("predicted_class"))}</span><span class="chip info">{esc(str(result.get("class_name","")))}</span></div>'
        f'<div class="row"><span>{esc(T("confidence"))}</span><span class="mono">{esc(conf_pct)}</span></div>'
        f'<div class="mono">{esc(T("model_meta"))}: {esc(str(result.get("model","")))} / run {esc(str(result.get("run","")))}</div>'
        f'<div class="t-sm" style="margin-top:12px">{esc(T("probabilities"))}</div>{rows}</div>',
        unsafe_allow_html=True,
    )


def render() -> None:
    ss = st.session_state
    app_bar(1)
    heading(T("disease_title"), T("disease_sub"), "h-lg")
    stepper(1)

    if ss.photo:
        meta = ss.photo_meta or {}
        try:
            st.image(ss.photo, width="stretch")
        except Exception:
            banner(T("invalid_image"), "err")
        st.markdown(
            f'<div class="row"><div><div class="t-sm" style="margin:0">{esc(T("photo_selected"))}</div>'
            f'<div class="mono">{esc(meta.get("name", ""))} · {esc(_size(meta.get("size", len(ss.photo))))}</div></div>'
            f'<span class="chip ok">{esc(T("staged_chip"))}</span></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if c1.button(T("replace"), key="replace", width="stretch"):
            ss.photo, ss.photo_meta, ss.photo_mode, ss.photo_content_type = None, None, "gallery", None
            _clear_prediction()
            st.rerun()
        if c2.button(T("remove"), key="remove", width="stretch"):
            ss.photo, ss.photo_meta, ss.photo_mode, ss.photo_content_type = None, None, None, None
            _clear_prediction()
            st.rerun()

        b1, b2 = st.columns([2, 1])
        if b1.button(T("disease_submit"), key="run_predict", type="primary", width="stretch"):
            _run_prediction()
            st.rerun()
        if ss.disease_result and b2.button(T("disease_retry"), key="retry_predict", width="stretch"):
            _run_prediction()
            st.rerun()

        if ss.disease_error:
            banner(_error_message(ss.disease_error), "err")
        elif ss.disease_result:
            banner(T("disease_ready"), "ok")
            _render_prediction(ss.disease_result)
        else:
            st.markdown(f'<p class="body-md">{esc(T("staged_msg"))}</p>', unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div class="upload"><span class="ico">{icons.camera()}</span>'
            f'<div class="t-lg">{esc(T("add_photo"))}</div><p class="body-sm">{esc(T("photo_hint"))}</p></div>',
            unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if c1.button(T("take_photo"), key="mode_cam", type="primary", width="stretch"):
            ss.photo_mode = "camera"
        if c2.button(T("gallery"), key="mode_gal", width="stretch"):
            ss.photo_mode = "gallery"
        if ss.photo_mode == "camera":
            shot = st.camera_input(T("take_photo"), label_visibility="collapsed")
            if shot:
                _stage(shot.getvalue(), getattr(shot, "name", "camera.jpg"), getattr(shot, "type", None))
        elif ss.photo_mode == "gallery":
            up = st.file_uploader(T("upload_label"), type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
            if up:
                _stage(up.getvalue(), up.name, getattr(up, "type", None))
        st.markdown(f'<p class="body-sm">{esc(T("photo_note"))}</p>', unsafe_allow_html=True)
        if ss.disease_error:
            banner(_error_message(ss.disease_error), "err")
        if "photo" in ss.errors:
            banner(T("photo_required"), "err")

    p = dock()
    if p["back"]:
        state.go("context")
    if p["skip"]:
        ss.skipped.add("disease")
        ss.errors.discard("photo")
        state.go("watering")
    if p["next"]:
        if not ss.photo:
            ss.errors = {"photo"}
            st.rerun()
        if not ss.disease_result:
            ss.errors = {"photo"}
            ss.disease_error = ss.disease_error or "prediction_required"
            st.rerun()
        ss.skipped.discard("disease")
        ss.errors.discard("photo")
        state.go("watering")
