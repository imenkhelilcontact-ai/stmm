"""
STMM - visuals/components.py
Reusable Streamlit HTML components.
Every page imports from this file.
All HTML uses inline styles (Streamlit constraint).
"""
import streamlit as st
from config.palette import Colors, SCORE_COLORS, DIMENSION_COLORS


def _hex_to_rgba(hex_color, alpha=1.0):
    """Convert hex color to rgba string for Plotly 6.x compatibility."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 6:
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
    else:
        r, g, b = 0, 0, 0
    return "rgba(" + str(r) + "," + str(g) + "," + str(b) + "," + str(alpha) + ")"


def render_page_header(title, subtitle="", icon=""):
    """Render a styled page header."""
    icon_html = ""
    if icon:
        icon_html = '<span style="font-size:1.8rem;margin-right:8px;">' + icon + '</span>'
    st.markdown(
        '<div style="padding:16px 0;border-bottom:2px solid ' + Colors.PRODUCT_TECH + ';">'
        + icon_html
        + '<span style="font-size:1.5rem;font-weight:700;color:' + Colors.TEXT + ';">'
        + title + '</span>'
        + '<br><span style="font-size:0.9rem;color:' + Colors.TEXT + ';opacity:0.6;">'
        + subtitle + '</span>'
        + '</div><br>',
        unsafe_allow_html=True,
    )


def render_section_header(title, subtitle=""):
    """Render a section header within a page."""
    sub_html = ""
    if subtitle:
        sub_html = '<br><span style="font-size:0.8rem;color:' + Colors.TEXT + ';opacity:0.5;">' + subtitle + '</span>'
    st.markdown(
        '<div style="margin:20px 0 10px 0;">'
        + '<span style="font-size:1.1rem;font-weight:700;color:' + Colors.TEXT + ';">'
        + title + '</span>'
        + sub_html
        + '</div>',
        unsafe_allow_html=True,
    )


def render_sidebar_filters():
    """Render sidebar filter dropdowns. Returns (geography, industry, segment, weight_mode)."""
    with st.sidebar:
        st.markdown(
            '<div style="font-weight:700;color:' + Colors.PRODUCT_TECH
            + ';font-size:1rem;margin-bottom:12px;">Assessment Filters</div>',
            unsafe_allow_html=True,
        )

        geography = st.selectbox(
            "Geography",
            ["US", "UK", "France", "Germany", "Netherlands", "Spain", "Nordics", "MENA"],
            key="sidebar_geo",
        )
        industry = st.selectbox(
            "Industry",
            ["SaaS", "Software_Tech", "Consumer_Retail", "Healthcare", "F&B"],
            key="sidebar_ind",
        )
        segment = st.selectbox(
            "Segment",
            ["Enterprise_B2B", "SMB_MidMarket", "Consumer_B2C"],
            key="sidebar_seg",
        )
        weight_mode = st.selectbox(
            "Weight Mode",
            ["Industry Default", "Equal Weight", "Custom"],
            key="sidebar_wm",
        )

        st.markdown(
            '<div style="margin-top:8px;padding:8px;background:' + Colors.BACKGROUND
            + ';border-radius:6px;font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.5;">'
            + 'Weight key: ' + industry + '__' + segment
            + '</div>',
            unsafe_allow_html=True,
        )

    return geography, industry, segment, weight_mode


def render_kpi_card(label, value, delta=None, color=None):
    """Render a KPI metric card."""
    if color is None:
        color = Colors.PRODUCT_TECH
    delta_html = ""
    if delta:
        delta_html = '<div style="font-size:0.75rem;color:' + color + ';margin-top:4px;">' + str(delta) + '</div>'
    st.markdown(
        '<div style="background:' + Colors.CARD + ';border-radius:8px;padding:16px;'
        + 'border-top:3px solid ' + color + ';text-align:center;'
        + 'box-shadow:0 1px 3px rgba(0,0,0,0.06);">'
        + '<div style="font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.6;'
        + 'text-transform:uppercase;letter-spacing:1px;">' + str(label) + '</div>'
        + '<div style="font-size:1.8rem;font-weight:700;color:' + color + ';margin-top:4px;">'
        + str(value) + '</div>'
        + delta_html
        + '</div>',
        unsafe_allow_html=True,
    )


def render_score_badge(score, size="md"):
    """Return HTML string for a circular score badge."""
    from engine.scoring import get_rating_band
    band = get_rating_band(round(score))
    sizes = {"sm": ("24px", "0.7rem"), "md": ("36px", "1rem"), "lg": ("48px", "1.4rem")}
    sz, fs = sizes.get(size, ("36px", "1rem"))
    return (
        '<span style="display:inline-block;width:' + sz + ';height:' + sz
        + ';border-radius:50%;background:' + band.color
        + ';color:#fff;font-weight:700;font-size:' + fs
        + ';line-height:' + sz + ';text-align:center;">'
        + str(round(score, 1)) + '</span>'
    )


def render_dimension_scores(dim_scores):
    """Render dimension scores as a styled list."""
    from engine.scoring import get_rating_band
    for dim, score in dim_scores.items():
        band = get_rating_band(round(score))
        dim_color = DIMENSION_COLORS.get(dim, Colors.PRODUCT_TECH)
        bar_width = str(int((score / 6.0) * 100))
        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:center;'
            + 'padding:8px 0;border-bottom:1px solid #eee;">'
            + '<div style="flex:1;">'
            + '<span style="color:' + dim_color + ';font-weight:600;font-size:0.85rem;">'
            + dim + '</span></div>'
            + '<div style="display:flex;align-items:center;gap:8px;">'
            + '<div style="width:80px;background:#eee;border-radius:4px;height:8px;">'
            + '<div style="background:' + band.color + ';border-radius:4px;height:8px;width:'
            + bar_width + '%;"></div></div>'
            + '<span style="color:' + band.color + ';font-weight:700;font-size:0.9rem;min-width:40px;text-align:right;">'
            + str(round(score, 2)) + '</span>'
            + '<span style="color:' + Colors.TEXT + ';font-size:0.7rem;opacity:0.6;min-width:80px;">'
            + band.label + '</span>'
            + '</div></div>',
            unsafe_allow_html=True,
        )


def render_tech_dd_scores(driver_scores):
    """Render tech DD sub-driver scores (same style as dimension scores)."""
    from engine.scoring import get_rating_band
    for driver, score in driver_scores.items():
        band = get_rating_band(round(score))
        bar_width = str(int((score / 6.0) * 100))
        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:center;'
            + 'padding:6px 0;border-bottom:1px solid #f0f0f0;">'
            + '<div style="flex:1;">'
            + '<span style="color:' + Colors.PRODUCT_TECH + ';font-weight:500;font-size:0.8rem;">'
            + driver + '</span></div>'
            + '<div style="display:flex;align-items:center;gap:8px;">'
            + '<div style="width:60px;background:#eee;border-radius:4px;height:6px;">'
            + '<div style="background:' + band.color + ';border-radius:4px;height:6px;width:'
            + bar_width + '%;"></div></div>'
            + '<span style="color:' + band.color + ';font-weight:600;font-size:0.85rem;min-width:35px;text-align:right;">'
            + str(round(score, 2)) + '</span>'
            + '</div></div>',
            unsafe_allow_html=True,
        )


def render_scoring_table(data):
    """Render a scoring table from a list of dicts or DataFrame."""
    if data is not None:
        import pandas as pd
        if isinstance(data, list):
            data = pd.DataFrame(data)
        if isinstance(data, pd.DataFrame) and len(data) > 0:
            st.dataframe(data, width='stretch')
        else:
            st.info("No scoring data available.")
    else:
        st.info("No scoring data available.")


def render_ic_header(company="Target Co", date=""):
    """Render IC briefing page header."""
    render_page_header(
        "IC Briefing  -  " + company,
        "Technology Due Diligence Assessment" + ("  |  " + date if date else ""),
        "",
    )


def render_ic_executive_summary(composite, dims, industry, segment, geo):
    """Render IC executive summary card."""
    from engine.scoring import get_rating_band
    band = get_rating_band(round(composite))

    sorted_dims = sorted(dims.items(), key=lambda x: x[1], reverse=True)
    strongest = sorted_dims[0] if sorted_dims else ("N/A", 3.0)
    weakest = sorted_dims[-1] if sorted_dims else ("N/A", 3.0)

    st.markdown(
        '<div style="background:' + Colors.CARD + ';padding:20px;border-radius:10px;'
        + 'border-left:5px solid ' + band.color + ';box-shadow:0 2px 8px rgba(0,0,0,0.08);">'
        + '<div style="display:flex;justify-content:space-between;align-items:center;">'
        + '<div>'
        + '<div style="font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.5;text-transform:uppercase;'
        + 'letter-spacing:1px;">Composite Score</div>'
        + '<div style="font-size:2.4rem;font-weight:700;color:' + band.color + ';">'
        + str(round(composite, 2)) + '</div>'
        + '<div style="font-size:0.85rem;color:' + band.color + ';font-weight:600;">'
        + band.label + '</div>'
        + '</div>'
        + '<div style="text-align:right;font-size:0.8rem;color:' + Colors.TEXT + ';">'
        + '<div>' + industry.replace("_", " ") + '</div>'
        + '<div>' + segment.replace("_", " ") + '</div>'
        + '<div>' + geo + '</div>'
        + '</div></div>'
        + '<div style="margin-top:12px;padding-top:10px;border-top:1px solid #eee;'
        + 'display:flex;gap:20px;font-size:0.8rem;">'
        + '<div><strong style="color:' + Colors.SCORE_5 + ';">Strongest:</strong> '
        + strongest[0].split("/")[0].strip() + ' (' + str(round(strongest[1], 1)) + ')</div>'
        + '<div><strong style="color:' + Colors.SCORE_1 + ';">Weakest:</strong> '
        + weakest[0].split("/")[0].strip() + ' (' + str(round(weakest[1], 1)) + ')</div>'
        + '</div></div>',
        unsafe_allow_html=True,
    )


def render_heatmap_table(data):
    """Render a heatmap-style HTML table from a dict of dicts."""
    if not data:
        st.info("No heatmap data available.")
        return
    import pandas as pd
    df = pd.DataFrame(data).T
    st.dataframe(df.style.format("{:.2f}"), width='stretch')


def render_red_flags(flags):
    """Render red flag alerts."""
    if not flags:
        st.markdown(
            '<div style="padding:8px 12px;color:' + Colors.TEXT + ';opacity:0.5;font-size:0.85rem;">'
            + 'No critical risks identified.</div>',
            unsafe_allow_html=True,
        )
        return
    for f in flags:
        st.markdown(
            '<div style="padding:8px 12px;border-left:4px solid ' + Colors.SCORE_1
            + ';background:' + _hex_to_rgba(Colors.SCORE_1, 0.06)
            + ';border-radius:4px;margin:4px 0;font-size:0.85rem;color:' + Colors.TEXT + ';">'
            + '&#x1F534; ' + str(f) + '</div>',
            unsafe_allow_html=True,
        )


def render_green_flags(flags):
    """Render green flag strengths."""
    if not flags:
        st.markdown(
            '<div style="padding:8px 12px;color:' + Colors.TEXT + ';opacity:0.5;font-size:0.85rem;">'
            + 'No standout strengths identified.</div>',
            unsafe_allow_html=True,
        )
        return
    for f in flags:
        st.markdown(
            '<div style="padding:8px 12px;border-left:4px solid ' + Colors.SCORE_5
            + ';background:' + _hex_to_rgba(Colors.SCORE_5, 0.06)
            + ';border-radius:4px;margin:4px 0;font-size:0.85rem;color:' + Colors.TEXT + ';">'
            + '&#x1F7E2; ' + str(f) + '</div>',
            unsafe_allow_html=True,
        )


def render_footer():
    """Render page footer."""
    st.markdown(
        '<div style="text-align:center;padding:20px;margin-top:40px;'
        + 'border-top:1px solid #eee;font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.4;">'
        + 'STMM v1.0 &mdash; Standardized Technology Maturity Model &mdash; 176 Sources'
        + '</div>',
        unsafe_allow_html=True,
    )


def render_confidence_legend():
    """Render confidence level legend for sidebar."""
    st.markdown(
        '<div style="font-size:0.75rem;color:' + Colors.TEXT + ';padding:8px;'
        + 'background:' + Colors.CARD + ';border-radius:6px;margin:4px 0;">'
        + '<div style="font-weight:700;margin-bottom:4px;">Confidence Levels</div>'
        + '<div style="color:' + Colors.SCORE_6 + ';">&#9632; H</div> Direct evidence<br>'
        + '<div style="color:' + Colors.SCORE_2 + ';">&#9632; M</div> Proxy/partial<br>'
        + '<div style="color:' + Colors.SCORE_1 + ';">&#9632; L</div> Assumption'
        + '</div>',
        unsafe_allow_html=True,
    )


def render_rating_legend():
    """Render score rating legend for sidebar."""
    items = ""
    labels = {1: "Critical", 2: "Below", 3: "Market", 4: "Above", 5: "Top Q", 6: "Best"}
    for s in range(1, 7):
        items += (
            '<span style="display:inline-block;width:14px;height:14px;border-radius:50%;'
            + 'background:' + SCORE_COLORS[s] + ';margin-right:2px;vertical-align:middle;"></span>'
            + '<span style="font-size:0.65rem;margin-right:6px;">' + str(s) + ' ' + labels[s] + '</span>'
        )
    st.markdown(
        '<div style="font-size:0.75rem;color:' + Colors.TEXT + ';padding:8px;'
        + 'background:' + Colors.CARD + ';border-radius:6px;margin:4px 0;">'
        + '<div style="font-weight:700;margin-bottom:4px;">Score Scale</div>'
        + items
        + '</div>',
        unsafe_allow_html=True,
    )


def render_methodology_note():
    """Render methodology footnote."""
    st.markdown(
        '<div style="background:' + Colors.BACKGROUND + ';padding:12px;border-radius:6px;'
        + 'font-size:0.75rem;color:' + Colors.TEXT + ';opacity:0.6;margin-top:20px;">'
        + 'Methodology: STMM 1-6 scale mapped to P25/P50/P75/P90 percentiles. '
        + 'Weights vary by industry x segment (15 combinations). '
        + 'See Help Center for full documentation.</div>',
        unsafe_allow_html=True,
    )
