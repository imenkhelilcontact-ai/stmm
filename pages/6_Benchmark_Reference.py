import streamlit as st
import pandas as pd

from config.palette import Colors, SCORE_COLORS
from data.loader import load_benchmarks
from engine.scoring import get_rating_band
from engine.comparator import GEOGRAPHIES, INDUSTRIES, SEGMENTS, DIMENSIONS, TECH_DD_DRIVERS
from visuals.components import render_page_header, render_section_header, render_footer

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

# ══════════════════════════════════════════════════════════════════
# PAGE
# ══════════════════════════════════════════════════════════════════
st.set_page_config(page_title="STMM \u2014 Benchmark Reference", page_icon="\U0001f4d6", layout="wide")

# Load data
df = load_benchmarks()

# ── Page Header ─────────────────────────────────────────────────
render_page_header(
    "\U0001f4d6 Benchmark Reference Library",
    "Browse, filter, and explore the full benchmark dataset powering the STMM scoring engine",
)

# ── Dataset Overview KPIs ────────────────────────────────────────
kpi_cols = st.columns(6)
with kpi_cols[0]:
    st.metric("Total Benchmarks", f"{len(df):,}")
with kpi_cols[1]:
    st.metric("Metrics", f"{df['metric'].nunique():,}" if "metric" in df.columns else "N/A")
with kpi_cols[2]:
    st.metric("Dimensions", f"{df['dimension'].nunique()}" if "dimension" in df.columns else "N/A")
with kpi_cols[3]:
    st.metric("Geographies", f"{df['geography'].nunique()}" if "geography" in df.columns else "N/A")
with kpi_cols[4]:
    st.metric("Industries", f"{df['industry'].nunique()}" if "industry" in df.columns else "N/A")
with kpi_cols[5]:
    st.metric("Segments", f"{df['segment'].nunique()}" if "segment" in df.columns else "N/A")

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 1: FILTERS
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f50d Filter Benchmarks",
    "Narrow down the dataset by geography, industry, segment, dimension, or metric",
)

f_cols = st.columns(5)

with f_cols[0]:
    geo_filter = st.multiselect(
        "Geography",
        options=sorted(df["geography"].unique()) if "geography" in df.columns else [],
        default=[],
        placeholder="All geographies",
    )

with f_cols[1]:
    ind_filter = st.multiselect(
        "Industry",
        options=sorted(df["industry"].unique()) if "industry" in df.columns else [],
        default=[],
        placeholder="All industries",
    )

with f_cols[2]:
    seg_filter = st.multiselect(
        "Segment",
        options=sorted(df["segment"].unique()) if "segment" in df.columns else [],
        default=[],
        placeholder="All segments",
    )

with f_cols[3]:
    dim_filter = st.multiselect(
        "Dimension",
        options=sorted(df["dimension"].unique()) if "dimension" in df.columns else [],
        default=[],
        placeholder="All dimensions",
    )

with f_cols[4]:
    search_term = st.text_input(
        "Search metric name",
        value="",
        placeholder="Type to search...",
    )

# Apply filters
filtered = df.copy()
if geo_filter:
    filtered = filtered[filtered["geography"].isin(geo_filter)]
if ind_filter:
    filtered = filtered[filtered["industry"].isin(ind_filter)]
if seg_filter:
    filtered = filtered[filtered["segment"].isin(seg_filter)]
if dim_filter:
    filtered = filtered[filtered["dimension"].isin(dim_filter)]
if search_term:
    filtered = filtered[filtered["metric"].str.contains(search_term, case=False, na=False)]

# Results count
st.markdown(
    "<div style='background:#F7F8FA;border-radius:6px;padding:8px 16px;margin:8px 0;font-size:13px;'>"
    "Showing <strong>" + str(len(filtered)) + "</strong> of " + str(len(df)) + " benchmarks"
    + (" | Filters active" if any([geo_filter, ind_filter, seg_filter, dim_filter, search_term]) else " | No filters applied")
    + "</div>",
    unsafe_allow_html=True,
)

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 2: DATA TABLE
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f4ca Benchmark Data",
    "Full benchmark dataset with percentile values",
)

# Format and display
if len(filtered) > 0:
    display_df = filtered.copy()

    # Add a score interpretation column
    if "p50" in display_df.columns:
        display_df["P50 Rating"] = display_df["p50"].apply(lambda x: _rating_label(x) if pd.notna(x) else "")

    # Reorder columns
    col_order = ["metric", "dimension", "geography", "industry", "segment", "unit", "direction", "p25", "p50", "p75", "p90", "P50 Rating"]
    col_order = [c for c in col_order if c in display_df.columns]
    display_df = display_df[col_order]

    # Rename for display
    rename_map = {
        "metric": "Metric",
        "dimension": "Dimension",
        "geography": "Geography",
        "industry": "Industry",
        "segment": "Segment",
        "unit": "Unit",
        "direction": "Direction",
        "p25": "P25",
        "p50": "P50",
        "p75": "P75",
        "p90": "P90",
        "P50 Rating": "P50 Rating",
    }
    display_df = display_df.rename(columns=rename_map)

    st.dataframe(
        display_df,
        width='stretch',
        height=500,
        hide_index=True,
    )

    # Download filtered data
    csv_data = display_df.to_csv(index=False)
    st.download_button(
        label="\U0001f4e5 Download Filtered Data (CSV)",
        data=csv_data,
        file_name="STMM_Benchmarks_Filtered.csv",
        mime="text/csv",
    )
else:
    st.warning("No benchmarks match your filter criteria. Try adjusting the filters.")

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 3: DISTRIBUTION SUMMARY
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f4ca Distribution Summary",
    "Benchmark coverage by dimension, geography, and industry",
)

sum_tabs = st.tabs(["\U0001f4ca By Dimension", "\U0001f30d By Geography", "\U0001f3ed By Industry", "\U0001f4bc By Segment"])

with sum_tabs[0]:
    if "dimension" in df.columns:
        dim_summary = df.groupby("dimension").agg(
            Count=("metric", "count"),
            Metrics=("metric", "nunique"),
            Avg_P25=("p25", "mean"),
            Avg_P50=("p50", "mean"),
            Avg_P75=("p75", "mean"),
            Avg_P90=("p90", "mean"),
        ).round(2)
        dim_summary = dim_summary.reset_index().rename(columns={"dimension": "Dimension"})
        st.dataframe(dim_summary, width='stretch', hide_index=True)

with sum_tabs[1]:
    if "geography" in df.columns:
        geo_summary = df.groupby("geography").agg(
            Count=("metric", "count"),
            Metrics=("metric", "nunique"),
            Avg_P50=("p50", "mean"),
        ).round(2)
        geo_summary = geo_summary.reset_index().rename(columns={"geography": "Geography"})
        st.dataframe(geo_summary, width='stretch', hide_index=True)

with sum_tabs[2]:
    if "industry" in df.columns:
        ind_summary = df.groupby("industry").agg(
            Count=("metric", "count"),
            Metrics=("metric", "nunique"),
            Avg_P50=("p50", "mean"),
        ).round(2)
        ind_summary = ind_summary.reset_index().rename(columns={"industry": "Industry"})
        st.dataframe(ind_summary, width='stretch', hide_index=True)

with sum_tabs[3]:
    if "segment" in df.columns:
        seg_summary = df.groupby("segment").agg(
            Count=("metric", "count"),
            Metrics=("metric", "nunique"),
            Avg_P50=("p50", "mean"),
        ).round(2)
        seg_summary = seg_summary.reset_index().rename(columns={"segment": "Segment"})
        st.dataframe(seg_summary, width='stretch', hide_index=True)

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 4: CROSS-TAB ANALYSIS
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f4ca Cross-Tab Analysis",
    "Average P50 benchmark by dimension across geographies and industries",
)

ct_tabs = st.tabs(["\U0001f30d Dimension \u00d7 Geography", "\U0001f3ed Dimension \u00d7 Industry"])

with ct_tabs[0]:
    if "dimension" in df.columns and "geography" in df.columns:
        ct_geo = df.pivot_table(
            values="p50", index="dimension", columns="geography", aggfunc="mean"
        ).round(2)
        st.dataframe(ct_geo, width='stretch')

with ct_tabs[1]:
    if "dimension" in df.columns and "industry" in df.columns:
        ct_ind = df.pivot_table(
            values="p50", index="dimension", columns="industry", aggfunc="mean"
        ).round(2)
        st.dataframe(ct_ind, width='stretch')

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 5: SCORING SCALE REFERENCE
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f3af Scoring Scale Reference",
    "How scores map to ratings and percentile benchmarks",
)

scale_html = "<table style='width:100%;border-collapse:collapse;font-size:13px;'>"
scale_html += "<thead><tr style='background:#F7F8FA;border-bottom:2px solid #E0E0E0;'>"
scale_html += "<th style='padding:10px;text-align:center;'>Score</th>"
scale_html += "<th style='padding:10px;text-align:center;'>Rating</th>"
scale_html += "<th style='padding:10px;text-align:left;'>Description</th>"
scale_html += "<th style='padding:10px;text-align:center;'>Percentile Range</th>"
scale_html += "<th style='padding:10px;text-align:center;'>Color</th>"
scale_html += "</tr></thead><tbody>"

scale_data = [
    (1, "Distressed", "Critical deficiency. Material risk to investment thesis.", "Below P10", SCORE_COLORS.get(1, "#C0392B")),
    (2, "Below Market", "Below market standard. Requires significant investment.", "P10 - P25", SCORE_COLORS.get(2, "#E8853D")),
    (3, "Market Standard", "At market. Acceptable but room for improvement.", "P25 - P50", SCORE_COLORS.get(3, "#FFD700")),
    (4, "Above Market", "Above market. Competitive advantage in this area.", "P50 - P75", SCORE_COLORS.get(4, "#66CDAA")),
    (5, "Best in Class", "Industry-leading. Strong differentiator.", "P75 - P90+", SCORE_COLORS.get(5, "#2E8B57")),
]

for score, rating, desc, pctile, color in scale_data:
    bg = _hex_to_rgba(color, 0.08)
    scale_html += "<tr style='border-bottom:1px solid #F0F0F0;background:" + bg + ";'>"
    scale_html += "<td style='padding:10px;text-align:center;font-weight:800;font-size:20px;color:" + color + ";'>" + str(score) + "</td>"
    scale_html += "<td style='padding:10px;text-align:center;'><span style='background:" + _hex_to_rgba(color, 0.15) + ";color:" + color + ";padding:3px 12px;border-radius:10px;font-size:12px;font-weight:600;'>" + rating + "</span></td>"
    scale_html += "<td style='padding:10px;'>" + desc + "</td>"
    scale_html += "<td style='padding:10px;text-align:center;font-size:12px;color:#888;'>" + pctile + "</td>"
    scale_html += "<td style='padding:10px;text-align:center;'><div style='width:30px;height:30px;border-radius:50%;background:" + color + ";margin:0 auto;'></div></td>"
    scale_html += "</tr>"

scale_html += "</tbody></table>"
st.markdown(scale_html, unsafe_allow_html=True)

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 6: DATA SOURCES
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f4d6 Data Sources & Methodology",
    "How benchmarks are collected and calibrated",
)

src_cols = st.columns(2)

with src_cols[0]:
    st.markdown("""
##### Primary Sources
- **DORA State of DevOps** \u2014 DevOps metrics, deployment frequency, MTTR
- **AWS Well-Architected Framework** \u2014 Architecture, reliability, security benchmarks
- **Thoughtworks Technology Radar** \u2014 Technology adoption and maturity patterns
- **Bessemer Cloud Index** \u2014 SaaS financial and operational benchmarks
- **OpenView SaaS Benchmarks** \u2014 Growth, efficiency, and unit economics
- **TOGAF / Open Group** \u2014 Enterprise architecture maturity
- **ISO 27001 / SOC 2** \u2014 Security and compliance baselines
- **Gartner / Forrester** \u2014 Technology market data and maturity models
    """)

with src_cols[1]:
    st.markdown("""
##### Methodology
- **176+ sources** aggregated across 8 geographies
- **Percentile calibration**: P25, P50, P75, P90 derived from PE portfolio company data
- **Industry weighting**: Benchmarks adjusted for industry-specific norms
- **Segment adjustment**: Enterprise, SMB, and Consumer benchmarks differentiated
- **Annual refresh**: Benchmarks updated annually with latest market data
- **Peer validation**: Cross-referenced with PE operating partner assessments

##### Coverage
- **5 industries**: SaaS, Software/Tech, Consumer/Retail, Healthcare, F&B
- **3 segments**: Enterprise B2B, SMB/MidMarket, Consumer B2C
- **8 geographies**: US, UK, France, Germany, Netherlands, Spain, Nordics, MENA
    """)

with st.expander("\u2139\ufe0f Benchmark Limitations", expanded=False):
    st.markdown("""
**Important Notes:**
- Benchmarks represent aggregated market data and should be used as **directional guidance**, not absolute thresholds
- Individual company context (stage, funding, market position) should always be considered
- Some geographies have thinner data coverage than others (particularly MENA and Nordics)
- Benchmarks are most reliable for SaaS and Software/Tech; other industries may have wider confidence intervals
- The 1-5 scoring scale is a **simplification** of continuous underlying data for usability in IC contexts
    """)

# ── Footer ──────────────────────────────────────────────────────
render_footer()
