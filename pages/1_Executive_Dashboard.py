"""
STMM - pages/1_Executive_Dashboard.py
Singulier TECH Maturity Model - Executive Dashboard
KPIs, dual radar, dimension scores, profile comparison, flags.
"""
import streamlit as st
from config.palette import Colors, SCORE_COLORS, DIMENSION_COLORS
from config.weights import DIMENSION_WEIGHTS
from engine.scoring import (
    generate_good_profile,
    generate_mixed_profile,
    generate_poor_profile,
    compute_composite_score,
    get_rating_band,
    get_flags,
    get_score_interpretation,
)
from visuals.components import (
    render_page_header,
    render_section_header,
    render_sidebar_filters,
    render_kpi_card,
    render_score_badge,
    render_dimension_scores,
    render_red_flags,
    render_green_flags,
    render_footer,
    render_confidence_legend,
    render_rating_legend,
    render_methodology_note,
)
from visuals.radar_global import create_dual_radar, create_comparison_radar


def _hex_to_rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return "rgba(" + str(r) + "," + str(g) + "," + str(b) + "," + str(alpha) + ")"


def main():
    st.set_page_config(
        page_title="STMM - Executive Dashboard",
        page_icon="&#x1F4CA;",
        layout="wide",
    )

    render_page_header(
        "Executive Dashboard",
        "Singulier TECH Maturity Model - Composite view across all dimensions",
        "&#x1F4CA;",
    )

    # Sidebar
    geography, industry, segment, weight_mode = render_sidebar_filters()

    with st.sidebar:
        st.markdown("---")
        render_confidence_legend()
        render_rating_legend()
        st.markdown("---")
        profile_choice = st.selectbox(
            "Demo Profile",
            ["Mixed (Typical)", "Good (Strong)", "Poor (Weak)"],
            key="dash_profile",
        )

    # Select profile
    if profile_choice == "Good (Strong)":
        profile = generate_good_profile()
        profile_label = "Good"
    elif profile_choice == "Poor (Weak)":
        profile = generate_poor_profile()
        profile_label = "Poor"
    else:
        profile = generate_mixed_profile()
        profile_label = "Mixed"

    # Get weights
    weight_key = industry + "__" + segment
    weights = DIMENSION_WEIGHTS.get(weight_key, {})
    if weight_mode == "Equal Weight":
        weights = {dim: round(1.0 / 5, 4) for dim in profile.keys()}

    # Compute composite
    composite = compute_composite_score(profile, weights)
    band = get_rating_band(round(composite))

    # Get flags
    red_flags, green_flags = get_flags(profile)

    # Count dimensions by category
    above_market = sum(1 for s in profile.values() if s >= 4.0)
    below_market = sum(1 for s in profile.values() if s < 3.0)
    at_market = sum(1 for s in profile.values() if 3.0 <= s < 4.0)

    # ---- KPI Row ----
    render_section_header("Key Performance Indicators", "Composite score and dimension summary")

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        render_kpi_card("Composite Score", str(round(composite, 2)), band.label, band.color)
    with col2:
        render_kpi_card("Above Market", str(above_market), "dims >= 4.0", Colors.SCORE_5)
    with col3:
        render_kpi_card("At Market", str(at_market), "dims 3.0-3.9", Colors.SCORE_3)
    with col4:
        render_kpi_card("Below Market", str(below_market), "dims < 3.0", Colors.SCORE_1)
    with col5:
        render_kpi_card("Red Flags", str(len(red_flags)), "risks identified", Colors.COMPLIANCE)

    # ---- Composite Score Card ----
    st.markdown(
        '<div style="background:' + Colors.CARD + ';border-radius:12px;padding:20px 24px;'
        + 'border-left:6px solid ' + band.color + ';margin:16px 0;'
        + 'box-shadow:0 2px 6px rgba(0,0,0,0.06);">'
        + '<div style="display:flex;justify-content:space-between;align-items:center;">'
        + '<div>'
        + '<div style="font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.5;'
        + 'text-transform:uppercase;letter-spacing:1px;">Composite Technology Maturity</div>'
        + '<div style="font-size:2.4rem;font-weight:700;color:' + band.color + ';margin-top:4px;">'
        + str(round(composite, 2)) + ' / 5.00</div>'
        + '<div style="font-size:0.85rem;color:' + band.color + ';">' + band.label + '</div>'
        + '<div style="font-size:0.75rem;color:' + Colors.TEXT + ';opacity:0.6;margin-top:4px;">'
        + get_score_interpretation(composite) + '</div>'
        + '</div>'
        + '<div style="text-align:right;font-size:0.75rem;color:' + Colors.TEXT + ';opacity:0.6;">'
        + '<div>Profile: ' + profile_label + '</div>'
        + '<div>Industry: ' + industry.replace("_", " ") + '</div>'
        + '<div>Segment: ' + segment.replace("_", " ") + '</div>'
        + '<div>Geography: ' + geography + '</div>'
        + '<div>Weight: ' + weight_mode + '</div>'
        + '</div></div></div>',
        unsafe_allow_html=True,
    )

    # ---- Radar Chart + Dimension Scores ----
    render_section_header("Dimension Analysis", "Radar chart and score breakdown")

    col_radar, col_scores = st.columns([3, 2])

    with col_radar:
        # Create P50 benchmark (all 3.0)
        benchmark = {dim: 3.0 for dim in profile.keys()}
        fig = create_dual_radar(
            profile,
            benchmark_scores=benchmark,
            company_name=profile_label + " Profile",
            benchmark_name="P50 Benchmark",
            title="Company vs P50 Benchmark",
            height=450,
        )
        st.plotly_chart(fig, width='stretch')

    with col_scores:
        st.markdown(
            '<div style="font-size:0.8rem;font-weight:700;color:' + Colors.TEXT
            + ';margin-bottom:8px;">Dimension Scores</div>',
            unsafe_allow_html=True,
        )
        render_dimension_scores(profile)

        # Weight info
        st.markdown(
            '<div style="margin-top:12px;padding:10px;background:' + Colors.BACKGROUND
            + ';border-radius:6px;font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.6;">'
            + '<strong>Weights:</strong> ' + weight_key.replace("__", " / ")
            + '</div>',
            unsafe_allow_html=True,
        )

        # Weight breakdown
        if weights:
            weight_html = '<div style="margin-top:8px;">'
            for dim, w in weights.items():
                short_dim = dim.split("/")[0].strip()
                dim_color = DIMENSION_COLORS.get(dim, Colors.PRODUCT_TECH)
                bar_w = str(int(w * 300))
                weight_html += (
                    '<div style="display:flex;align-items:center;gap:6px;margin:3px 0;'
                    + 'font-size:0.65rem;color:' + Colors.TEXT + ';">'
                    + '<span style="min-width:70px;color:' + dim_color + ';font-weight:600;">'
                    + short_dim + '</span>'
                    + '<div style="flex:1;background:#eee;border-radius:3px;height:6px;">'
                    + '<div style="background:' + dim_color + ';border-radius:3px;height:6px;'
                    + 'width:' + bar_w + 'px;max-width:100%;"></div></div>'
                    + '<span style="min-width:30px;text-align:right;">' + str(round(w * 100)) + '%</span>'
                    + '</div>'
                )
            weight_html += '</div>'
            st.markdown(weight_html, unsafe_allow_html=True)

    # ---- Profile Comparison ----
    render_section_header("Profile Comparison", "Compare Good / Mixed / Poor reference profiles")

    profiles = {
        "Good": generate_good_profile(),
        "Mixed": generate_mixed_profile(),
        "Poor": generate_poor_profile(),
    }

    col_comp_radar, col_comp_table = st.columns([3, 2])

    with col_comp_radar:
        fig_comp = create_comparison_radar(
            profiles,
            title="Reference Profile Comparison",
            height=420,
        )
        st.plotly_chart(fig_comp, width='stretch')

    with col_comp_table:
        st.markdown(
            '<div style="font-size:0.8rem;font-weight:700;color:' + Colors.TEXT
            + ';margin-bottom:8px;">Profile Averages</div>',
            unsafe_allow_html=True,
        )

        for name, prof in profiles.items():
            avg = sum(prof.values()) / len(prof)
            p_band = get_rating_band(round(avg))
            is_current = (name == profile_label)
            border = "2px solid " + Colors.PRODUCT_TECH if is_current else "1px solid #eee"
            tag = " (CURRENT)" if is_current else ""

            dim_details = ""
            sorted_dims = sorted(prof.items(), key=lambda x: x[1], reverse=True)
            for dim, score in sorted_dims:
                d_band = get_rating_band(round(score))
                short = dim.split("/")[0].strip()
                dim_details += (
                    '<div style="display:flex;justify-content:space-between;font-size:0.65rem;'
                    + 'padding:2px 0;color:' + Colors.TEXT + ';opacity:0.7;">'
                    + '<span>' + short + '</span>'
                    + '<span style="color:' + d_band.color + ';font-weight:600;">'
                    + str(round(score, 1)) + '</span></div>'
                )

            st.markdown(
                '<div style="background:' + Colors.CARD + ';border-radius:8px;padding:12px;'
                + 'border:' + border + ';margin-bottom:8px;">'
                + '<div style="display:flex;justify-content:space-between;align-items:center;'
                + 'margin-bottom:6px;">'
                + '<span style="font-size:0.85rem;font-weight:700;color:' + Colors.TEXT + ';">'
                + name + tag + '</span>'
                + '<span style="font-size:1rem;font-weight:700;color:' + p_band.color + ';">'
                + str(round(avg, 2)) + '</span>'
                + '</div>'
                + dim_details
                + '</div>',
                unsafe_allow_html=True,
            )

    # ---- Dimension Deep Dive Bars ----
    render_section_header("Dimension Score Bars", "Visual breakdown with score interpretation")

    for dim, score in profile.items():
        d_band = get_rating_band(round(score))
        dim_color = DIMENSION_COLORS.get(dim, Colors.PRODUCT_TECH)
        bar_pct = str(int((score / 5.0) * 100))
        interp = get_score_interpretation(score)

        st.markdown(
            '<div style="background:' + Colors.CARD + ';border-radius:8px;padding:14px 16px;'
            + 'margin:6px 0;border-left:4px solid ' + dim_color + ';'
            + 'box-shadow:0 1px 2px rgba(0,0,0,0.04);">'
            + '<div style="display:flex;justify-content:space-between;align-items:center;'
            + 'margin-bottom:6px;">'
            + '<span style="font-size:0.85rem;font-weight:700;color:' + dim_color + ';">'
            + dim + '</span>'
            + '<div style="display:flex;align-items:center;gap:8px;">'
            + '<span style="font-size:1.1rem;font-weight:700;color:' + d_band.color + ';">'
            + str(round(score, 2)) + '</span>'
            + '<span style="font-size:0.7rem;padding:2px 8px;border-radius:4px;'
            + 'background:' + d_band.color + ';color:#fff;font-weight:600;">'
            + d_band.label + '</span>'
            + '</div></div>'
            + '<div style="background:#eee;border-radius:4px;height:10px;margin-bottom:6px;">'
            + '<div style="background:' + d_band.color + ';border-radius:4px;height:10px;'
            + 'width:' + bar_pct + '%;"></div></div>'
            + '<div style="font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.6;">'
            + interp + '</div>'
            + '</div>',
            unsafe_allow_html=True,
        )

    # ---- Risk Flags ----
    render_section_header("Risk & Strength Assessment", "Automated flags from dimension scores")

    col_red, col_green = st.columns(2)

    with col_red:
        st.markdown(
            '<div style="font-size:0.85rem;font-weight:700;color:' + Colors.SCORE_1
            + ';margin-bottom:8px;">Red Flags (Risks)</div>',
            unsafe_allow_html=True,
        )
        render_red_flags(red_flags)

    with col_green:
        st.markdown(
            '<div style="font-size:0.85rem;font-weight:700;color:' + Colors.SCORE_5
            + ';margin-bottom:8px;">Green Flags (Strengths)</div>',
            unsafe_allow_html=True,
        )
        render_green_flags(green_flags)

    # ---- Context Summary ----
    render_section_header("Assessment Context", "Current filter configuration")

    col_ctx1, col_ctx2, col_ctx3, col_ctx4 = st.columns(4)
    with col_ctx1:
        render_kpi_card("Geography", geography, None, Colors.OPERATIONAL)
    with col_ctx2:
        render_kpi_card("Industry", industry.replace("_", " "), None, Colors.FINANCIAL_GTM)
    with col_ctx3:
        render_kpi_card("Segment", segment.replace("_", " "), None, Colors.CUSTOMER_MARKET)
    with col_ctx4:
        render_kpi_card("Profile", profile_label, None, Colors.PRODUCT_TECH)

    render_methodology_note()
    render_footer()


main()
