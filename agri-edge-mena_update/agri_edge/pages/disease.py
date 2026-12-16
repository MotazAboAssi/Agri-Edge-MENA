"""Disease Classification — client-side tomato leaf photo staging."""
import streamlit as st
from .. import state, icons
from ..components import T, app_bar, heading, stepper, dock, banner, esc


def _stage(data: bytes, name: str) -> None:
    st.session_state.photo = data
    st.session_state.photo_meta = {"name": name, "size": len(data)}
    st.session_state.photo_mode = None
    st.session_state.skipped.discard("disease")
    st.rerun()


def _size(n: int) -> str:
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{max(1, round(n / 1024))} KB"


def render() -> None:
    ss = st.session_state
    app_bar(1)
    heading(T("disease_title"), T("disease_sub"), "h-lg")
    stepper(1)

    if ss.photo:
        meta = ss.photo_meta or {}
        st.image(ss.photo, width="stretch")
        st.markdown(
            f'<div class="row"><div><div class="t-sm" style="margin:0">{esc(T("photo_selected"))}</div>'
            f'<div class="mono">{esc(meta.get("name", ""))} · {esc(_size(meta.get("size", len(ss.photo))))}</div></div>'
            f'<span class="chip ok">{esc(T("staged_chip"))}</span></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if c1.button(T("replace"), key="replace", width="stretch"):
            ss.photo, ss.photo_meta, ss.photo_mode = None, None, "gallery"
            st.rerun()
        if c2.button(T("remove"), key="remove", width="stretch"):
            ss.photo, ss.photo_meta, ss.photo_mode = None, None, None
            st.rerun()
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
                _stage(shot.getvalue(), getattr(shot, "name", "camera.jpg"))
        elif ss.photo_mode == "gallery":
            up = st.file_uploader(T("upload_label"), type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
            if up:
                _stage(up.getvalue(), up.name)
        st.markdown(f'<p class="body-sm">{esc(T("photo_note"))}</p>', unsafe_allow_html=True)
        if "photo" in ss.errors:
            banner(T("photo_required"), "err")

    p = dock()
    if p["back"]:
        state.go("context")
    if p["skip"]:
        ss.skipped.add("disease")
        state.go("watering")
    if p["next"]:
        if not ss.photo:
            ss.errors = {"photo"}
            st.rerun()
        ss.skipped.discard("disease")
        state.go("watering")
