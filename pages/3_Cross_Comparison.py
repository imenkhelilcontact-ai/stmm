import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from config.palette import Colors, SCORE_COLORS, DIMENSION_COLORS
from config.weights import DIMENSION_WEIGHTS, TECH_DD_WEIGHTS
from engine.scoring import (
    get_rating_band, generate_good_profile, generate_mixed_profile,
    generate_poor_profile, generate_tech_dd_profile,
    compute_composite_score, compute_tech_dd_scores, compute_tech_composite,
)
from engine.comparator import (
    build_cross_geography_matrix, build_cross_segment_matrix,
    build_cross_industry_matrix, build_comparison_summary,
    build_tech_dd_heatmap, GEOGRAPHIES, INDUSTRIES, SEGMENTS,
    DIMENSIONS, TECH_DD_DRIVERS,
)
from visuals.components import (
    render_page_header, render_section_header, render_sidebar_filters,
    render_footer,
)

# ── Helpers ─────────────────────────────────────────────────────
def _hex_to_rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return "rgba(" + str(r) + "," + str(g) + "," + str(b) + "," + str(alpha) + ")"

def _rating_label(score):
    r = get_rating_band(score)
    return r.label if hasattr(r, "label") else str(r)

def _score_color(score):
    return SCORE_COLORS.get(int(round(score)), SCORE_COLORS.get(3, "#FFD700"))

def _score_bg(score, alpha=0.15):
    c = _score_color(score)
    return _hex_to_rgba(c, alpha)

# ── Heatmap Builder ─────────────────────────────────────────────
def _build_heatmap(matrix, title, y_label=""):
    if not matrix:
        st.warning("No data available for this comparison.")
        return

    rows = list(matrix.keys())
    cols = list(list(matrix.values())[0].keys())
    z = [[matrix[r].get(c, 0) for c in cols] for r in rows]

    colorscale = [
        [0.0, "#C0392B"],
        [0.25, "#E8853D"],
        [0.5, "#FFD700"],
        [0.75, "#66CDAA"],
        [1.0, "#2E8B57"],
    ]

    fig = go.Figure(data=go.Heatmap(
        z=z,
        x=cols,
        y=rows,
        colorscale=colorscale,
        zmin=1.0,
        zmax=5.0,
        text=[[f"{v:.1f}" for v in row] for row in z],
        texttemplate="%{text}",
        textfont=dict(size=12, color="#2C3E50"),
        hovertemplate="%{y}<br>%{x}<br>Score: %{z:.2f}<extra></extra>",
        colorbar=dict(
            title=dict(text="Score", font=dict(size=11)),
            tickvals=[1, 2, 3, 4, 5],
            ticktext=["1 Distressed", "2 Below", "3 Standard", "4 Above", "5 Best"],
            len=0.8,
        ),
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#2C3E50")),
        xaxis=dict(side="top", tickfont=dict(size=10)),
        yaxis=dict(tickfont=dict(size=11), title=y_label),
        height=max(300, len(rows) * 45 + 100),
        margin=dict(l=120, r=40, t=80, b=20),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
    )

    return fig

# ── Bar Chart Builder ───────────────────────────────────────────
def _build_composites_bar(composites, title):
    if not composites:
        return None

    geos = list(composites.keys())
    scores = list(composites.values())
    colors = [_score_color(s) for s in scores]

    fig = go.Figure(data=go.Bar(
        x=geos,
        y=scores,
        marker_color=colors,
        text=[f"{s:.2f}" for s in scores],
        textposition="outside",
        textfont=dict(size=11, color="#2C3E50"),
        hovertemplate="%{x}<br>Composite: %{y:.2f}<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#2C3E50")),
        yaxis=dict(range=[0, 5.5], title="Composite Score", gridcolor="#F0F0F0"),
        xaxis=dict(title=""),
        height=350,
        margin=dict(l=50, r=30, t=60, b=40),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
    )

    # Add threshold lines
    for val, label, color in [(2.0, "Below", "#E8853D"), (3.5, "Standard", "#FFD700"), (4.0, "Above", "#2E8B57")]:
        fig.add_hline(y=val, line_dash="dot", line_color=color, line_width=1,
                      annotation_text=label, annotation_position="right",
                      annotation_font_size=9, annotation_font_color=color)

    return fig

# ── Bullet Chart Builder ────────────────────────────────────────
def _build_bullet_charts(bullet_data):
    if not bullet_data:
        return None

    fig = go.Figure()

    n = len(bullet_data)
    for i, item in enumerate(reversed(bullet_data)):
        y_pos = i
        name = item["name"]
        actual = item["actual"]
        p25 = item["p25"]
        p50 = item["p50"]
        p75 = item["p75"]
        p90 = item["p90"]

        # Background ranges
        fig.add_shape(type="rect", x0=0, x1=p25, y0=y_pos-0.3, y1=y_pos+0.3,
                      fillcolor=_hex_to_rgba("#C0392B", 0.15), line_width=0)
        fig.add_shape(type="rect", x0=p25, x1=p50, y0=y_pos-0.3, y1=y_pos+0.3,
                      fillcolor=_hex_to_rgba("#E8853D", 0.15), line_width=0)
        fig.add_shape(type="rect", x0=p50, x1=p75, y0=y_pos-0.3, y1=y_pos+0.3,
                      fillcolor=_hex_to_rgba("#FFD700", 0.15), line_width=0)
        fig.add_shape(type="rect", x0=p75, x1=p90, y0=y_pos-0.3, y1=y_pos+0.3,
                      fillcolor=_hex_to_rgba("#66CDAA", 0.15), line_width=0)
        fig.add_shape(type="rect", x0=p90, x1=5.0, y0=y_pos-0.3, y1=y_pos+0.3,
                      fillcolor=_hex_to_rgba("#2E8B57", 0.15), line_width=0)

        # Actual score marker
        fig.add_trace(go.Scatter(
            x=[actual], y=[y_pos],
            mode="markers+text",
            marker=dict(size=14, color=_score_color(actual), symbol="diamond",
                        line=dict(width=2, color="#FFFFFF")),
            text=[f"{actual:.1f}"],
            textposition="middle right",
            textfont=dict(size=10, color="#2C3E50"),
            name=name,
            showlegend=False,
            hovertemplate=f"{name}<br>Score: {actual:.1f}<br>P25:{p25} P50:{p50} P75:{p75} P90:{p90}<extra></extra>",
        ))

    dim_names = [item["name"] for item in reversed(bullet_data)]
    fig.update_layout(
        title=dict(text="Score vs Benchmark Percentiles", font=dict(size=14, color="#2C3E50")),
        xaxis=dict(range=[0, 5.2], title="Score", gridcolor="#F0F0F0"),
        yaxis=dict(tickvals=list(range(n)), ticktext=dim_names, tickfont=dict(size=10)),
        height=max(300, n * 55 + 80),
        margin=dict(l=160, r=40, t=60, b=40),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
    )

    return fig

# ── HTML Heatmap Table ──────────────────────────────────────────
def _html_heatmap_table(matrix, row_label=""):
    if not matrix:
        return "<p>No data</p>"

    rows = list(matrix.keys())
    cols = list(list(matrix.values())[0].keys())

    # Short column names
    short_cols = []
    for c in cols:
        parts = c.split(" / ")
        short_cols.append(parts[0][:12] if len(parts) > 0 else c[:12])

    html = "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
    html += "<thead><tr style='background:#F7F8FA;border-bottom:2px solid #E0E0E0;'>"
    html += "<th style='padding:8px;text-align:left;'>" + row_label + "</th>"
    for sc in short_cols:
        html += "<th style='padding:8px;text-align:center;font-size:11px;'>" + sc + "</th>"
    html += "<th style='padding:8px;text-align:center;font-weight:700;'>AVG</th>"
    html += "</tr></thead><tbody>"

    for row in rows:
        vals = [matrix[row].get(c, 0) for c in cols]
        avg = sum(vals) / len(vals) if vals else 0
        html += "<tr style='border-bottom:1px solid #F0F0F0;'>"
        html += "<td style='padding:8px;font-weight:600;'>" + str(row) + "</td>"
        for v in vals:
            bg = _score_bg(v, 0.2)
            color = _score_color(v)
            html += "<td style='padding:8px;text-align:center;background:" + bg + ";color:" + color + ";font-weight:700;'>" + f"{v:.1f}" + "</td>"
        avg_bg = _score_bg(avg, 0.2)
        avg_color = _score_color(avg)
        html += "<td style='padding:8px;text-align:center;background:" + avg_bg + ";color:" + avg_color + ";font-weight:800;'>" + f"{avg:.1f}" + "</td>"
        html += "</tr>"

    html += "</tbody></table>"
    return html

# ══════════════════════════════════════════════════════════════════
# PAGE
# ══════════════════════════════════════════════════════════════════
st.set_page_config(page_title="STMM \u2014 Cross Comparison", page_icon="\U0001f50d", layout="wide")

# ── Sidebar ─────────────────────────────────────────────────────
geography, industry, segment, weight_mode = render_sidebar_filters()

st.sidebar.markdown("---")
st.sidebar.markdown("### \U0001f464 Demo Profile")
_profile_options = {"Strong Performer": "good", "Mixed / Average": "mixed", "Weak / At Risk": "poor"}
_profile_choice = st.sidebar.selectbox("Profile", list(_profile_options.keys()), index=1)
_profile_type = _profile_options[_profile_choice]

st.sidebar.markdown("---")
st.sidebar.markdown("### \U0001f4ca Comparison Axis")
_compare_axis = st.sidebar.radio(
    "Primary comparison",
    ["Geography", "Industry", "Segment"],
    index=0,
    help="Choose which axis to compare across",
)

# ── Generate data ───────────────────────────────────────────────
if _profile_type == "good":
    _dim_profile = generate_good_profile()
    _tech_profile = generate_tech_dd_profile("good")
elif _profile_type == "poor":
    _dim_profile = generate_poor_profile()
    _tech_profile = generate_tech_dd_profile("poor")
else:
    _dim_profile = generate_mixed_profile()
    _tech_profile = generate_tech_dd_profile("mixed")

# Build all matrices
summary = build_comparison_summary(
    base_profile=_dim_profile,
    industry=industry,
    segment=segment,
    geography=geography,
)

geo_matrix = summary.get("geography_matrix", {})
seg_matrix = summary.get("segment_matrix", {})
ind_matrix = summary.get("industry_matrix", {})
geo_composites = summary.get("geo_composites", {})
bullet_data = summary.get("bullet_data", [])

tech_heatmap = build_tech_dd_heatmap(
    base_tech_profile=_tech_profile,
    comparison_axis=_compare_axis.lower(),
    industry=industry,
    segment=segment,
    geography=geography,
)

# ── Page Header ─────────────────────────────────────────────────
render_page_header(
    "\U0001f50d Cross Comparison Analysis",
    "Compare technology maturity across geographies, industries, and segments",
)

# Context bar
ctx_cols = st.columns(4)
with ctx_cols[0]:
    st.markdown(f"**\U0001f30d Geography:** {geography}")
with ctx_cols[1]:
    st.markdown(f"**\U0001f3ed Industry:** {industry}")
with ctx_cols[2]:
    st.markdown(f"**\U0001f4bc Segment:** {segment}")
with ctx_cols[3]:
    st.markdown(f"**\U0001f464 Profile:** {_profile_choice}")

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 1: GEOGRAPHIC COMPOSITE OVERVIEW
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f30d Geographic Composite Scores",
    "Weighted composite score across 8 geographies for " + industry + " / " + segment,
)

bar_left, bar_right = st.columns([3, 2])

with bar_left:
    bar_fig = _build_composites_bar(geo_composites, "Composite Score by Geography")
    if bar_fig:
        st.plotly_chart(bar_fig, width='stretch', key="geo_bar")

with bar_right:
    # Ranking table
    if geo_composites:
        sorted_geos = sorted(geo_composites.items(), key=lambda x: x[1], reverse=True)
        rank_html = "<table style='width:100%;border-collapse:collapse;font-size:13px;'>"
        rank_html += "<thead><tr style='background:#F7F8FA;border-bottom:2px solid #E0E0E0;'>"
        rank_html += "<th style='padding:8px;text-align:center;'>#</th>"
        rank_html += "<th style='padding:8px;text-align:left;'>Geography</th>"
        rank_html += "<th style='padding:8px;text-align:center;'>Score</th>"
        rank_html += "<th style='padding:8px;text-align:center;'>Rating</th>"
        rank_html += "</tr></thead><tbody>"
        for rank, (geo, score) in enumerate(sorted_geos, 1):
            color = _score_color(score)
            bg = _score_bg(score, 0.12)
            label = _rating_label(score)
            medal = "\U0001f947" if rank == 1 else ("\U0001f948" if rank == 2 else ("\U0001f949" if rank == 3 else str(rank)))
            rank_html += "<tr style='border-bottom:1px solid #F0F0F0;'>"
            rank_html += "<td style='padding:8px;text-align:center;font-size:16px;'>" + medal + "</td>"
            rank_html += "<td style='padding:8px;font-weight:600;'>" + geo + "</td>"
            rank_html += "<td style='padding:8px;text-align:center;font-weight:700;color:" + color + ";'>" + f"{score:.2f}" + "</td>"
            rank_html += "<td style='padding:8px;text-align:center;'><span style='background:" + bg + ";color:" + color + ";padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600;'>" + label + "</span></td>"
            rank_html += "</tr>"
        rank_html += "</tbody></table>"
        st.markdown(rank_html, unsafe_allow_html=True)

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════
# SECTION 2: DIMENSION HEATMAPS (TABLES ONLY)
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f5fa Dimension Score Comparison",
    "Score distribution across geographies, industries, and segments",
)

tab_geo, tab_ind, tab_seg, tab_ind_geo, tab_seg_geo = st.tabs([
    "\U0001f30d By Geography",
    "\U0001f3ed By Industry",
    "\U0001f4bc By Segment",
    "\U0001f3ed Industry \u00d7 Geography",
    "\U0001f4bc Segment \u00d7 Geography",
])

with tab_geo:
    st.markdown("##### Dimension Scores by Geography")
    st.markdown(
        "<div style='font-size:12px;color:#888;margin-bottom:8px;'>Industry: "
        + industry + " | Segment: " + segment + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(_html_heatmap_table(geo_matrix, "Geography"), unsafe_allow_html=True)

with tab_ind:
    st.markdown("##### Dimension Scores by Industry")
    st.markdown(
        "<div style='font-size:12px;color:#888;margin-bottom:8px;'>Geography: "
        + geography + " | Segment: " + segment + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(_html_heatmap_table(ind_matrix, "Industry"), unsafe_allow_html=True)

with tab_seg:
    st.markdown("##### Dimension Scores by Segment")
    st.markdown(
        "<div style='font-size:12px;color:#888;margin-bottom:8px;'>Geography: "
        + geography + " | Industry: " + industry + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(_html_heatmap_table(seg_matrix, "Segment"), unsafe_allow_html=True)

with tab_ind_geo:
    st.markdown("##### Industry Comparison Across Geographies")
    st.markdown(
        "<div style='font-size:12px;color:#888;margin-bottom:8px;'>Segment: "
        + segment + " | Composite scores per industry per geography</div>",
        unsafe_allow_html=True,
    )
    # Build industry x geography composite matrix
    _ind_geo_matrix = {}
    for _ind in INDUSTRIES:
        _ind_geo_matrix[_ind] = {}
        for _geo in GEOGRAPHIES:
            _geo_m = build_cross_geography_matrix(
                base_profile=_dim_profile, industry=_ind, segment=segment
            )
            if _geo in _geo_m:
                vals = list(_geo_m[_geo].values())
                _ind_geo_matrix[_ind][_geo] = round(sum(vals) / len(vals), 2) if vals else 0
            else:
                _ind_geo_matrix[_ind][_geo] = 0
    st.markdown(_html_heatmap_table(_ind_geo_matrix, "Industry"), unsafe_allow_html=True)

with tab_seg_geo:
    st.markdown("##### Segment Comparison Across Geographies")
    st.markdown(
        "<div style='font-size:12px;color:#888;margin-bottom:8px;'>Industry: "
        + industry + " | Composite scores per segment per geography</div>",
        unsafe_allow_html=True,
    )
    # Build segment x geography composite matrix
    _seg_geo_matrix = {}
    for _sg in SEGMENTS:
        _seg_geo_matrix[_sg] = {}
        for _geo in GEOGRAPHIES:
            _geo_m = build_cross_geography_matrix(
                base_profile=_dim_profile, industry=industry, segment=_sg
            )
            if _geo in _geo_m:
                vals = list(_geo_m[_geo].values())
                _seg_geo_matrix[_sg][_geo] = round(sum(vals) / len(vals), 2) if vals else 0
            else:
                _seg_geo_matrix[_sg][_geo] = 0
    st.markdown(_html_heatmap_table(_seg_geo_matrix, "Segment"), unsafe_allow_html=True)

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 3: TECH DD HEATMAP (TABLE ONLY)
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f9e0 Tech/AI Sub-Driver Comparison",
    "9 WAR sub-drivers compared across " + _compare_axis.lower(),
)

tech_tab_geo, tech_tab_ind, tech_tab_seg = st.tabs([
    "\U0001f30d By Geography",
    "\U0001f3ed By Industry",
    "\U0001f4bc By Segment",
])

with tech_tab_geo:
    st.markdown("##### Tech Sub-Driver Scores by Geography")
    _tech_geo = build_tech_dd_heatmap(
        base_tech_profile=_tech_profile, comparison_axis="geography",
        industry=industry, segment=segment, geography=geography,
    )
    st.markdown(_html_heatmap_table(_tech_geo, "Geography"), unsafe_allow_html=True)

with tech_tab_ind:
    st.markdown("##### Tech Sub-Driver Scores by Industry")
    _tech_ind = build_tech_dd_heatmap(
        base_tech_profile=_tech_profile, comparison_axis="industry",
        industry=industry, segment=segment, geography=geography,
    )
    st.markdown(_html_heatmap_table(_tech_ind, "Industry"), unsafe_allow_html=True)

with tech_tab_seg:
    st.markdown("##### Tech Sub-Driver Scores by Segment")
    _tech_seg = build_tech_dd_heatmap(
        base_tech_profile=_tech_profile, comparison_axis="segment",
        industry=industry, segment=segment, geography=geography,
    )
    st.markdown(_html_heatmap_table(_tech_seg, "Segment"), unsafe_allow_html=True)

st.markdown("---")

# SECTION 4: BULLET CHARTS (SCORE VS BENCHMARKS)
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f3af Score vs Benchmark Percentiles",
    "How the target company scores against P25 / P50 / P75 / P90 benchmarks",
)

bullet_fig = _build_bullet_charts(bullet_data)
if bullet_fig:
    st.plotly_chart(bullet_fig, width='stretch', key="bullet")

# Legend
st.markdown(
    "<div style='display:flex;gap:20px;margin-top:8px;padding:10px 12px;"
    "background:#F7F8FA;border-radius:6px;font-size:11px;align-items:center;flex-wrap:wrap;'>"
    "<span style='color:#888;font-weight:600;'>PERCENTILE BANDS:</span>"
    "<span><span style='display:inline-block;width:24px;height:10px;background:"
    + _hex_to_rgba("#C0392B", 0.15) + ";border-radius:2px;vertical-align:middle;margin-right:4px;'></span>P0-P25</span>"
    "<span><span style='display:inline-block;width:24px;height:10px;background:"
    + _hex_to_rgba("#E8853D", 0.15) + ";border-radius:2px;vertical-align:middle;margin-right:4px;'></span>P25-P50</span>"
    "<span><span style='display:inline-block;width:24px;height:10px;background:"
    + _hex_to_rgba("#FFD700", 0.15) + ";border-radius:2px;vertical-align:middle;margin-right:4px;'></span>P50-P75</span>"
    "<span><span style='display:inline-block;width:24px;height:10px;background:"
    + _hex_to_rgba("#66CDAA", 0.15) + ";border-radius:2px;vertical-align:middle;margin-right:4px;'></span>P75-P90</span>"
    "<span><span style='display:inline-block;width:24px;height:10px;background:"
    + _hex_to_rgba("#2E8B57", 0.15) + ";border-radius:2px;vertical-align:middle;margin-right:4px;'></span>P90+</span>"
    "<span>\u25c6 = Company Score</span>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 5: KEY INSIGHTS
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f4a1 Key Insights",
    "Auto-generated observations from the comparison data",
)

ins_cols = st.columns(3)

# Best/worst geography
if geo_composites:
    sorted_gc = sorted(geo_composites.items(), key=lambda x: x[1], reverse=True)
    best_geo, best_score = sorted_gc[0]
    worst_geo, worst_score = sorted_gc[-1]

    with ins_cols[0]:
        st.markdown(
            "<div style='background:#E8F5E9;border-radius:8px;padding:14px;border-left:4px solid #2E8B57;'>"
            "<div style='font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;'>STRONGEST GEO</div>"
            "<div style='font-size:18px;font-weight:700;color:#2E8B57;'>" + best_geo + "</div>"
            "<div style='font-size:24px;font-weight:800;color:#2E8B57;'>" + f"{best_score:.2f}" + " / 5</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with ins_cols[1]:
        st.markdown(
            "<div style='background:#FFEBEE;border-radius:8px;padding:14px;border-left:4px solid #C0392B;'>"
            "<div style='font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;'>WEAKEST GEO</div>"
            "<div style='font-size:18px;font-weight:700;color:#C0392B;'>" + worst_geo + "</div>"
            "<div style='font-size:24px;font-weight:800;color:#C0392B;'>" + f"{worst_score:.2f}" + " / 5</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with ins_cols[2]:
        spread = best_score - worst_score
        if spread > 1.0:
            spread_msg = "High geographic dispersion \u2014 location-dependent risk"
            spread_color = "#E8853D"
        elif spread > 0.5:
            spread_msg = "Moderate dispersion \u2014 some geographic variance"
            spread_color = "#FFD700"
        else:
            spread_msg = "Low dispersion \u2014 consistent across geographies"
            spread_color = "#2E8B57"

        st.markdown(
            "<div style='background:#F7F8FA;border-radius:8px;padding:14px;border-left:4px solid " + spread_color + ";'>"
            "<div style='font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;'>GEO SPREAD</div>"
            "<div style='font-size:18px;font-weight:700;color:" + spread_color + ";'>" + f"{spread:.2f}" + " pts</div>"
            "<div style='font-size:12px;color:#555;'>" + spread_msg + "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

# Dimension strengths/weaknesses
st.markdown("")
if bullet_data:
    sorted_bullets = sorted(bullet_data, key=lambda x: x["actual"], reverse=True)
    best_dim = sorted_bullets[0]
    worst_dim = sorted_bullets[-1]

    dim_insight_cols = st.columns(2)
    with dim_insight_cols[0]:
        st.markdown(
            "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-radius:8px;padding:14px;'>"
            "<div style='font-size:11px;color:#2E8B57;font-weight:600;text-transform:uppercase;'>STRONGEST DIMENSION</div>"
            "<div style='font-size:16px;font-weight:700;color:#2C3E50;margin:4px 0;'>" + best_dim["name"] + "</div>"
            "<div style='font-size:13px;color:#555;'>"
            "Score: <strong>" + f"{best_dim['actual']:.1f}" + "</strong> / 5 "
            "\u2014 Above P" + ("90" if best_dim["actual"] >= best_dim["p90"] else ("75" if best_dim["actual"] >= best_dim["p75"] else "50")) + " benchmark"
            "</div></div>",
            unsafe_allow_html=True,
        )

    with dim_insight_cols[1]:
        st.markdown(
            "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-radius:8px;padding:14px;'>"
            "<div style='font-size:11px;color:#C0392B;font-weight:600;text-transform:uppercase;'>WEAKEST DIMENSION</div>"
            "<div style='font-size:16px;font-weight:700;color:#2C3E50;margin:4px 0;'>" + worst_dim["name"] + "</div>"
            "<div style='font-size:13px;color:#555;'>"
            "Score: <strong>" + f"{worst_dim['actual']:.1f}" + "</strong> / 5 "
            "\u2014 Below P" + ("25" if worst_dim["actual"] <= worst_dim["p25"] else "50") + " benchmark"
            "</div></div>",
            unsafe_allow_html=True,
        )

st.markdown("---")

# ── Methodology ─────────────────────────────────────────────────
with st.expander("\u2139\ufe0f Methodology", expanded=False):
    st.markdown("""
**Cross-Comparison Methodology**

- **Heatmaps** show dimension scores (1-5) across geographies, industries, and segments
- **Benchmarks** are derived from PE portfolio company data (3,000+ data points)
- **Composites** use industry x segment specific weights (15 combinations)
- **Percentiles** (P25/P50/P75/P90) provide context for score interpretation
- **Tech sub-drivers** follow the AWS Well-Architected Review (WAR) 6-pillar framework + 3 PE Expert Lenses

All comparisons use the same scoring methodology with context-aware weighting.
    """)

# ── Footer ──────────────────────────────────────────────────────
render_footer()
