"""Figma-aligned UI helpers for the Streamlit shell.

Section 1: visual shell/navigation only. No questionnaire logic.
"""

from __future__ import annotations

import base64
import html
from pathlib import Path

import streamlit as st

from agriedge.i18n import MAIN_STEPS, direction, is_rtl, step_label, t
from agriedge.models import AssessmentResult, Language, Screen

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "icons"


def _img_data_uri(name: str) -> str:
    path = ASSETS / name
    if not path.exists():
        return ""
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    suffix = path.suffix.lower().lstrip(".")
    mime = "svg+xml" if suffix == "svg" else "png"
    return f"data:image/{mime};base64,{data}"


def inject_css(lang: Language) -> None:
    rtl = is_rtl(lang)
    align = "right" if rtl else "left"
    opposite = "left" if rtl else "right"
    font_body = "'IBM Plex Sans Arabic', 'Inter', sans-serif" if rtl else "'Inter', sans-serif"
    font_heading = "'IBM Plex Sans Arabic', 'Plus Jakarta Sans', sans-serif" if rtl else "'Plus Jakarta Sans', sans-serif"
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=JetBrains+Mono:wght@500&display=swap');

:root {{
  --bg: #F7FAF4;
  --surface: #FFFFFF;
  --surface-2: #F1F5EF;
  --surface-3: #EBEFE9;
  --primary: #153328;
  --primary-2: #2C4A3E;
  --text: #181D19;
  --muted: #414845;
  --muted-2: #55615B;
  --border: #C1C8C3;
  --accent: #B4690E;
  --warn: #FFEEE1;
  --danger: #FFDAD6;
  --success: #D6F9E8;
  --radius: 16px;
}}
html, body, [class*="css"] {{
  font-family: {font_body};
  color: var(--text);
  background: var(--bg);
}}
.stApp {{
  background: var(--bg);
  direction: {direction(lang)};
}}
.block-container {{
  max-width: 430px;
  padding: 12px 20px 24px 20px;
  margin: 0 auto;
}}
header[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ display: none; }}
[data-testid="stToolbar"] {{ visibility: hidden; height: 0; }}

/* top brand row */
.brand-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
  gap: 8px;
  direction: {direction(lang)};
}}
.brand-left {{
  display: flex;
  align-items: center;
  gap: 8px;
}}
.brand-badge {{
  width: 32px; height: 32px;
  border-radius: 999px;
  background: var(--primary);
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 14px; font-weight: 700;
  flex: 0 0 32px;
}}
.brand-name {{
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  font-family: {font_body};
}}
.step-chip {{
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--muted);
  border-radius: 999px;
  padding: 4px 12px;
  font-size: 12px;
  font-family: 'JetBrains Mono', monospace;
  white-space: nowrap;
}}

/* headings */
.page-title {{
  font-family: {font_heading};
  font-size: 26px;
  line-height: 32px;
  font-weight: 700;
  color: var(--text);
  margin: 8px 0 4px 0;
  text-align: {align};
}}
.page-subtitle {{
  font-size: 14px;
  line-height: 20px;
  color: var(--muted);
  margin: 0 0 16px 0;
  white-space: pre-line;
  text-align: {align};
}}
.section-card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 17px;
  margin-bottom: 16px;
}}
.section-title {{
  font-family: {font_heading};
  font-size: 17px;
  font-weight: 600;
  color: var(--text);
  margin: 0;
  text-align: {align};
}}
.section-header {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 12px;
  direction: {direction(lang)};
}}
.section-icon {{
  width: 17px; height: 17px; color: var(--primary);
  display:flex; align-items:center; justify-content:center;
}}

/* stepper */
.stepper {{
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin: 8px 0 20px 0;
  direction: ltr; /* stepper visual order kept stable; labels are localized */
}}
.step-item {{ flex: 1; text-align: center; }}
.step-top {{
  display: flex; align-items: center; justify-content: center;
  margin-bottom: 4px;
}}
.step-line {{
  flex: 1; height: 2px; background: var(--border);
}}
.step-line.active {{ background: var(--primary); }}
.step-line.hidden {{ background: transparent; }}
.step-num {{
  width: 28px; height: 28px; border-radius: 999px;
  border: 1px solid var(--border);
  background: #fff; color: var(--muted);
  display:flex; align-items:center; justify-content:center;
  font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 500;
  flex: 0 0 28px;
}}
.step-num.active {{ background: var(--primary); color: #fff; border-color: var(--primary); }}
.step-num.done {{ background: #D8E6DD; color: var(--primary); border-color: #D8E6DD; }}
.step-label {{
  font-size: 12px; line-height: 16px; color: var(--muted);
  white-space: pre-line; padding: 0 4px;
}}
.step-label.active {{ color: var(--primary); font-weight: 600; font-size: 13px; }}

/* notice */
.notice {{
  border-radius: 16px;
  padding: 14px 16px;
  border: 1px solid #F0D9BF;
  background: #FFF8F1;
  color: #673900;
  font-size: 14px;
  line-height: 20px;
  margin: 8px 0 16px 0;
  text-align: {align};
}}
.notice strong {{ display:block; margin-bottom:4px; color:#482600; }}

/* result/status */
.status-pill {{
  display: inline-block;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--muted);
  font-size: 12px;
  font-family: 'JetBrains Mono', monospace;
}}
.summary-row {{
  display:flex; justify-content:space-between; gap:12px;
  padding: 10px 0; border-bottom: 1px solid #E3E7E2;
  direction: {direction(lang)};
}}
.summary-row:last-child {{ border-bottom: none; }}
.summary-q {{ color: var(--muted); font-size: 13px; line-height: 18px; text-align:{align}; }}
.summary-a {{ color: var(--text); font-size: 13px; font-weight: 600; line-height: 18px; text-align:{opposite}; }}

/* Streamlit widget tweaks */
div[data-testid="stRadio"] > label,
div[data-testid="stSelectbox"] > label,
div[data-testid="stFileUploader"] > label {{
  font-family: {font_heading} !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  color: var(--text) !important;
}}
div[data-testid="stRadio"] div[role="radiogroup"] label {{
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 10px 14px;
  margin-bottom: 8px;
}}
div[data-testid="stButton"] > button {{
  border-radius: 999px;
  min-height: 48px;
  font-weight: 600;
  border: 1px solid var(--border);
}}
div[data-testid="stButton"] > button[kind="primary"] {{
  background: var(--primary);
  color: #fff;
  border-color: var(--primary);
}}
.footer-note {{
  color: var(--muted);
  font-size: 12px;
  text-align: center;
  margin-top: 8px;
}}
.small-muted {{ color: var(--muted); font-size: 13px; line-height: 20px; text-align:{align}; }}
</style>
""",
        unsafe_allow_html=True,
    )


def render_brand_header(lang: Language, *, step_current: int | None = None, step_total: int | None = None) -> None:
    chip = ""
    if step_current and step_total:
        chip = f'<div class="step-chip">{html.escape(t("step_of", lang).format(current=step_current, total=step_total))}</div>'
    st.markdown(
        f"""
<div class="brand-row">
  <div class="brand-left">
    <div class="brand-badge">A</div>
    <div class="brand-name">{html.escape(t("app_name", lang))}</div>
  </div>
  {chip}
</div>
""",
        unsafe_allow_html=True,
    )


def render_stepper(active: Screen, lang: Language) -> None:
    # Visual order left-to-right as in Figma; labels localized.
    labels = [step_label(s, lang) for s in MAIN_STEPS]
    active_idx = MAIN_STEPS.index(active) if active in MAIN_STEPS else -1
    parts = ['<div class="stepper">']
    for i, label in enumerate(labels):
        num_class = "step-num"
        label_class = "step-label"
        left = "step-line"
        right = "step-line"
        if i == 0:
            left = "step-line hidden"
        if i == len(labels) - 1:
            right = "step-line hidden"
        if i < active_idx:
            num_class += " done"
            left = "step-line active" if i != 0 else left
            right = "step-line active"
        if i == active_idx:
            num_class += " active"
            label_class += " active"
            left = "step-line active" if i != 0 else left
            # right remains muted unless next completed (none)
        parts.append(
            f"""<div class="step-item">
  <div class="step-top">
    <div class="{left}"></div>
    <div class="{num_class}">{i+1}</div>
    <div class="{right}"></div>
  </div>
  <div class="{label_class}">{html.escape(label)}</div>
</div>"""
        )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_page_title(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="page-title">{html.escape(title)}</div>'
        f'<div class="page-subtitle">{html.escape(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def render_notice(title: str, body: str) -> None:
    st.markdown(
        f'<div class="notice"><strong>{html.escape(title)}</strong>{html.escape(body)}</div>',
        unsafe_allow_html=True,
    )


def render_section_header(title: str, icon: str = "●") -> None:
    st.markdown(
        f"""<div class="section-header">
  <div class="section-icon">{html.escape(icon)}</div>
  <div class="section-title">{html.escape(title)}</div>
</div>""",
        unsafe_allow_html=True,
    )


def render_summary_rows(rows: list[tuple[str, str]]) -> None:
    parts = []
    for q, a in rows:
        parts.append(
            f'<div class="summary-row"><div class="summary-q">{html.escape(q)}</div>'
            f'<div class="summary-a">{html.escape(a)}</div></div>'
        )
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_status(result: AssessmentResult | None, lang: Language) -> None:
    from agriedge.recommendations import status_label

    st.markdown(f'<span class="status-pill">{html.escape(status_label(result, lang))}</span>', unsafe_allow_html=True)
