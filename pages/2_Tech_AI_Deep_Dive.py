"""
STMM - pages/2_Tech_AI_Deep_Dive.py
Singulier TECH Maturity Model - Tech / AI Deep Dive
PRIMARY PAGE: WAR sub-drivers, architecture, AI, DORA, R&D.
WAR = Well Architected Review (AWS-inspired framework adapted for PE DD).
"""
import streamlit as st
from config.palette import Colors, SCORE_COLORS, DIMENSION_COLORS
from config.weights import DIMENSION_WEIGHTS, TECH_DD_WEIGHTS
from engine.scoring import (
    generate_mixed_profile,
    generate_tech_dd_profile,
    compute_composite_score,
    compute_tech_composite,
    compute_tech_dd_scores,
    get_rating_band,
    get_score_interpretation,
)
from visuals.components import (
    render_page_header,
    render_section_header,
    render_sidebar_filters,
    render_kpi_card,
    render_tech_dd_scores,
    render_footer,
    render_confidence_legend,
    render_rating_legend,
    render_methodology_note,
)
from visuals.radar_global import create_tech_dd_radar


def _hex_to_rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return "rgba(" + str(r) + "," + str(g) + "," + str(b) + "," + str(alpha) + ")"


def _render_level_gauge(title, current_level, levels, color):
    """Render a horizontal level gauge (L0-L4 or L1-L5 style)."""
    n = len(levels)
    current_idx = levels.index(current_level) if current_level in levels else 0

    blocks = ""
    for i, level in enumerate(levels):
        is_active = i <= current_idx
        is_current = i == current_idx
        bg = color if is_active else "#E0E0E0"
        opacity = "1.0" if is_active else "0.4"
        border = "2px solid " + Colors.TEXT if is_current else "none"
        blocks += (
            '<div style="flex:1;text-align:center;padding:8px 4px;'
            + 'background:' + bg + ';opacity:' + opacity + ';'
            + 'border:' + border + ';border-radius:4px;margin:0 2px;">'
            + '<div style="font-size:0.7rem;font-weight:700;color:#fff;">'
            + 'L' + str(i) + '</div>'
            + '<div style="font-size:0.55rem;color:#fff;opacity:0.9;margin-top:2px;">'
            + level + '</div></div>'
        )

    st.markdown(
        '<div style="background:' + Colors.CARD + ';border-radius:8px;padding:14px;'
        + 'margin:6px 0;box-shadow:0 1px 2px rgba(0,0,0,0.04);">'
        + '<div style="font-size:0.8rem;font-weight:700;color:' + color + ';margin-bottom:8px;">'
        + title + '</div>'
        + '<div style="display:flex;gap:2px;">' + blocks + '</div>'
        + '<div style="font-size:0.65rem;color:' + Colors.TEXT + ';opacity:0.5;margin-top:6px;">'
        + 'Current: <strong>' + current_level + '</strong> (L' + str(current_idx) + ')</div>'
        + '</div>',
        unsafe_allow_html=True,
    )


def _render_driver_card(driver_name, score, weight, pillar, description, color):
    """Render a detailed sub-driver card."""
    band = get_rating_band(round(score))
    bar_pct = str(int((score / 5.0) * 100))
    pillar_colors = {
        "Operational Excellence": Colors.OPERATIONAL,
        "Reliability": Colors.PRODUCT_TECH,
        "Security": Colors.FINANCIAL_GTM,
    }
    pc = pillar_colors.get(pillar, Colors.PRODUCT_TECH)

    st.markdown(
        '<div style="background:' + Colors.CARD + ';border-radius:8px;padding:14px 16px;'
        + 'margin:6px 0;border-left:4px solid ' + pc + ';'
        + 'box-shadow:0 1px 2px rgba(0,0,0,0.04);">'
        + '<div style="display:flex;justify-content:space-between;align-items:center;'
        + 'margin-bottom:6px;">'
        + '<div>'
        + '<span style="font-size:0.85rem;font-weight:700;color:' + Colors.TEXT + ';">'
        + driver_name + '</span>'
        + '<span style="font-size:0.6rem;color:' + pc + ';font-weight:600;'
        + 'margin-left:8px;padding:2px 6px;border-radius:3px;'
        + 'background:' + _hex_to_rgba(pc, 0.1) + ';">'
        + pillar.upper() + '</span>'
        + '</div>'
        + '<div style="display:flex;align-items:center;gap:8px;">'
        + '<span style="font-size:0.65rem;color:' + Colors.TEXT + ';opacity:0.5;">'
        + 'w=' + str(round(weight * 100)) + '%</span>'
        + '<span style="font-size:1.1rem;font-weight:700;color:' + band.color + ';">'
        + str(round(score, 2)) + '</span>'
        + '<span style="font-size:0.65rem;padding:2px 6px;border-radius:3px;'
        + 'background:' + band.color + ';color:#fff;font-weight:600;">'
        + band.label + '</span>'
        + '</div></div>'
        + '<div style="background:#eee;border-radius:4px;height:8px;margin-bottom:6px;">'
        + '<div style="background:' + band.color + ';border-radius:4px;height:8px;'
        + 'width:' + bar_pct + '%;"></div></div>'
        + '<div style="font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.6;line-height:1.4;">'
        + description + '</div>'
        + '</div>',
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(
        page_title="STMM - Tech / AI Deep Dive",
        page_icon="&#x1F52C;",
        layout="wide",
    )

    render_page_header(
        "Tech / AI Deep Dive",
        "Singulier TECH Maturity Model - Well Architected Review (WAR) Analysis",
        "&#x1F52C;",
    )

    # Sidebar
    geography, industry, segment, weight_mode = render_sidebar_filters()

    with st.sidebar:
        st.markdown("---")
        render_confidence_legend()
        render_rating_legend()
        st.markdown("---")
        tech_quality = st.selectbox(
            "Tech Profile Quality",
            ["Mixed (Typical)", "Good (Strong)", "Poor (Weak)"],
            key="tech_quality",
        )

    # Select tech profile
    if tech_quality == "Good (Strong)":
        tech_profile = generate_tech_dd_profile("good")
        quality_label = "Good"
    elif tech_quality == "Poor (Weak)":
        tech_profile = generate_tech_dd_profile("poor")
        quality_label = "Poor"
    else:
        tech_profile = generate_tech_dd_profile("mixed")
        quality_label = "Mixed"

    # Get weights
    weight_key = industry + "__" + segment
    tech_weights = TECH_DD_WEIGHTS.get(weight_key, {})

    # Compute tech composite
    validated_scores = compute_tech_dd_scores(tech_profile)
    tech_composite = compute_tech_composite(validated_scores, tech_weights)
    tech_band = get_rating_band(round(tech_composite))

    # ---- Section 1: KPIs ----
    render_section_header("Tech DD Overview", "Product / Tech / AI dimension deep dive")

    above = sum(1 for s in validated_scores.values() if s >= 4.0)
    below = sum(1 for s in validated_scores.values() if s < 3.0)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Tech Composite", str(round(tech_composite, 2)),
                       tech_band.label, tech_band.color)
    with col2:
        render_kpi_card("Sub-Drivers", str(len(validated_scores)),
                       "WAR components", Colors.PRODUCT_TECH)
    with col3:
        render_kpi_card("Above Market", str(above),
                       "drivers >= 4.0", Colors.SCORE_5)
    with col4:
        render_kpi_card("Below Market", str(below),
                       "drivers < 3.0", Colors.SCORE_1)

    # ---- Section 2: Tech Composite Card ----
    st.markdown(
        '<div style="background:' + Colors.CARD + ';border-radius:12px;padding:20px 24px;'
        + 'border-left:6px solid ' + tech_band.color + ';margin:16px 0;'
        + 'box-shadow:0 2px 6px rgba(0,0,0,0.06);">'
        + '<div style="display:flex;justify-content:space-between;align-items:center;">'
        + '<div>'
        + '<div style="font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.5;'
        + 'text-transform:uppercase;letter-spacing:1px;">Tech DD Composite (WAR)</div>'
        + '<div style="font-size:2.4rem;font-weight:700;color:' + tech_band.color + ';">'
        + str(round(tech_composite, 2)) + ' / 5.00</div>'
        + '<div style="font-size:0.85rem;color:' + tech_band.color + ';">'
        + tech_band.label + '</div>'
        + '</div>'
        + '<div style="text-align:right;font-size:0.75rem;color:' + Colors.TEXT + ';opacity:0.6;">'
        + '<div>Profile: ' + quality_label + '</div>'
        + '<div>Industry: ' + industry.replace("_", " ") + '</div>'
        + '<div>Segment: ' + segment.replace("_", " ") + '</div>'
        + '<div>Weights: ' + weight_key.replace("__", " / ") + '</div>'
        + '</div></div></div>',
        unsafe_allow_html=True,
    )

    # ---- Section 3: Radar + Scores ----
    render_section_header("WAR Sub-Driver Radar", "9 sub-drivers with P50 benchmark ring")

    col_radar, col_scores = st.columns([3, 2])

    with col_radar:
        fig = create_tech_dd_radar(
            validated_scores,
            title="Tech DD - " + quality_label + " Profile",
            height=450,
        )
        st.plotly_chart(fig, width='stretch')

    with col_scores:
        st.markdown(
            '<div style="font-size:0.8rem;font-weight:700;color:' + Colors.PRODUCT_TECH
            + ';margin-bottom:8px;">Sub-Driver Scores</div>',
            unsafe_allow_html=True,
        )
        render_tech_dd_scores(validated_scores)

        # Weight display
        if tech_weights:
            st.markdown(
                '<div style="margin-top:12px;font-size:0.7rem;font-weight:700;color:'
                + Colors.TEXT + ';">Weights (' + weight_key.replace("__", "/") + ')</div>',
                unsafe_allow_html=True,
            )
            for driver, w in tech_weights.items():
                short = driver[:20]
                bar_w = str(int(w * 300))
                st.markdown(
                    '<div style="display:flex;align-items:center;gap:4px;margin:2px 0;'
                    + 'font-size:0.6rem;color:' + Colors.TEXT + ';">'
                    + '<span style="min-width:100px;">' + short + '</span>'
                    + '<div style="flex:1;background:#eee;border-radius:3px;height:5px;">'
                    + '<div style="background:' + Colors.PRODUCT_TECH
                    + ';border-radius:3px;height:5px;width:' + bar_w
                    + 'px;max-width:100%;"></div></div>'
                    + '<span style="min-width:25px;text-align:right;">'
                    + str(round(w * 100)) + '%</span></div>',
                    unsafe_allow_html=True,
                )

    # ---- Section 4: Architecture Gauge ----
    render_section_header("Architecture Maturity", "L0-L4 progression from monolith to event-driven")

    arch_levels = ["Monolith", "Modular Mono", "SOA", "Microservices", "Event-Driven"]
    arch_score = validated_scores.get("Architecture Maturity", 3.0)
    arch_idx = max(0, min(4, int(arch_score) - 1))
    _render_level_gauge("Architecture Pattern", arch_levels[arch_idx], arch_levels, Colors.OPERATIONAL)

    # ---- Section 5: AI Integration Gauge ----
    render_section_header("AI Integration Level", "L1-L5 from no AI to AI-native product")

    ai_levels = ["None", "Experimental", "Single Use Case", "Multi Use Case", "AI-Native"]
    ai_score = validated_scores.get("AI Integration Level", 3.0)
    ai_idx = max(0, min(4, int(ai_score) - 1))
    _render_level_gauge("AI Maturity", ai_levels[ai_idx], ai_levels, Colors.PRODUCT_TECH)

    # ---- Section 6: API Readiness Gauge ----
    render_section_header("API Economy Readiness", "L1-L5 from internal-only to platform ecosystem")

    api_levels = ["Internal Only", "Partner APIs", "Public APIs", "API-First", "Platform Ecosystem"]
    api_score = validated_scores.get("API Economy Readiness", 3.0)
    api_idx = max(0, min(4, int(api_score) - 1))
    _render_level_gauge("API Strategy", api_levels[api_idx], api_levels, Colors.FINANCIAL_GTM)

    # ---- Section 7: WAR Pillar Summary ----
    render_section_header("WAR Pillar Summary", "6 Pillars + 3 PE Expert Lenses")

    pillar_mapping = {
        "Operational Excellence": ["DevOps / DORA Maturity", "R&D Efficiency"], "Security": ["Security Posture"], "Reliability": ["Architecture Maturity", "Scalability & Performance"],
        "Performance Efficiency": ["Tech Debt Ratio", "Data Architecture"],
        "Cost Optimization": ["API Economy Readiness"], "Sustainability": ["AI Integration Level"],
    }
    pillar_colors = {
        "Operational Excellence": Colors.OPERATIONAL,
        "Reliability": Colors.PRODUCT_TECH,
        "Security": Colors.FINANCIAL_GTM,
    }
    pillar_icons = {"Operational Excellence": "&#x1F3D7;", "Reliability": "&#x1F680;", "Security": "&#x1F6E1;"}

    col_b, col_r, col_p = st.columns(3)
    for col, (pillar, drivers) in zip([col_b, col_r, col_p], pillar_mapping.items()):
        with col:
            scores = [validated_scores.get(d, 3.0) for d in drivers]
            avg = sum(scores) / len(scores) if scores else 3.0
            p_band = get_rating_band(round(avg))
            pc = pillar_colors[pillar]
            icon = pillar_icons[pillar]

            driver_html = ""
            for d in drivers:
                ds = validated_scores.get(d, 3.0)
                db = get_rating_band(round(ds))
                driver_html += (
                    '<div style="display:flex;justify-content:space-between;'
                    + 'font-size:0.7rem;padding:3px 0;border-bottom:1px solid #f0f0f0;">'
                    + '<span style="color:' + Colors.TEXT + ';">' + d + '</span>'
                    + '<span style="color:' + db.color + ';font-weight:600;">'
                    + str(round(ds, 1)) + '</span></div>'
                )

            st.markdown(
                '<div style="background:' + Colors.CARD + ';border-radius:10px;padding:16px;'
                + 'border-top:3px solid ' + pc + ';box-shadow:0 1px 3px rgba(0,0,0,0.05);">'
                + '<div style="display:flex;align-items:center;gap:8px;margin-bottom:10px;">'
                + '<span style="font-size:1.2rem;">' + icon + '</span>'
                + '<span style="font-size:0.9rem;font-weight:700;color:' + pc + ';">'
                + pillar + '</span>'
                + '<span style="margin-left:auto;font-size:1.1rem;font-weight:700;color:'
                + p_band.color + ';">' + str(round(avg, 2)) + '</span>'
                + '</div>'
                + driver_html
                + '</div>',
                unsafe_allow_html=True,
            )

    # ---- Section 8: Detailed Driver Cards ----
    render_section_header("Sub-Driver Detail", "All 9 WAR sub-drivers with scores and weights")

    driver_info = {
        "Architecture Maturity": ("Operational Excellence", "Dominant architecture pattern. Monolith to event-driven spectrum. Evaluates modularity, service boundaries, and coupling."),
        "Tech Debt Ratio": ("Operational Excellence", "Estimated remediation cost vs total codebase value. Quantifies accumulated technical shortcuts and deferred maintenance."),
        "Data Architecture": ("Operational Excellence", "Data pipeline maturity from siloed databases to real-time lakehouse. Covers governance, lineage, and quality."),
        "DevOps / DORA Maturity": ("Reliability", "The 4 DORA metrics: deployment frequency, lead time, change failure rate, MTTR. Core operational capability."),
        "Scalability & Performance": ("Reliability", "Proven capacity headroom vs current peak load. Auto-scaling capability and performance under stress."),
        "R&D Efficiency": ("Reliability", "Revenue per engineer, innovation velocity, build vs buy decisions. Measures engineering productivity."),
        "Security Posture": ("Security", "Vulnerability management, zero-trust progress, security automation. Defensive capability maturity."),
        "API Economy Readiness": ("Security", "API strategy from internal-only to platform ecosystem. Developer experience and integration capability."),
        "AI Integration Level": ("Security", "Depth of AI/ML integration into core product. From experimental to AI-native architecture."),
    }

    for driver, score in validated_scores.items():
        pillar, desc = driver_info.get(driver, ("Reliability", "Technology sub-driver assessment."))
        weight = tech_weights.get(driver, 0.0)
        _render_driver_card(driver, score, weight, pillar, desc, Colors.PRODUCT_TECH)

    # ---- Section 9: DORA Metrics Focus ----
    render_section_header("DORA Metrics Focus", "DevOps Research and Assessment - 4 key metrics")

    dora_score = validated_scores.get("DevOps / DORA Maturity", 3.0)
    dora_band = get_rating_band(round(dora_score))

    dora_metrics = [
        ("Deployment Frequency", "How often code is deployed to production", "Daily+ = Elite"),
        ("Lead Time for Changes", "Commit to production time", "< 1 day = Elite"),
        ("Change Failure Rate", "% of deployments causing incidents", "< 5% = Elite"),
        ("Mean Time to Restore", "Time from incident to restoration", "< 1 hour = Elite"),
    ]

    col_d1, col_d2 = st.columns(2)
    for idx, (metric, desc, elite) in enumerate(dora_metrics):
        target = col_d1 if idx % 2 == 0 else col_d2
        with target:
            st.markdown(
                '<div style="background:' + Colors.CARD + ';border-radius:8px;padding:12px;'
                + 'margin:4px 0;border-left:3px solid ' + dora_band.color + ';">'
                + '<div style="font-size:0.8rem;font-weight:700;color:' + Colors.TEXT + ';">'
                + metric + '</div>'
                + '<div style="font-size:0.7rem;color:' + Colors.TEXT + ';opacity:0.6;">'
                + desc + '</div>'
                + '<div style="font-size:0.65rem;color:' + Colors.SCORE_5 + ';margin-top:4px;">'
                + elite + '</div></div>',
                unsafe_allow_html=True,
            )

    # ---- Section 10: Risk Summary ----
    render_section_header("Tech Risk Summary", "Sub-drivers requiring attention")

    risks = [(d, s) for d, s in validated_scores.items() if s < 3.0]
    strengths = [(d, s) for d, s in validated_scores.items() if s >= 4.0]

    col_risk, col_strength = st.columns(2)

    with col_risk:
        st.markdown(
            '<div style="font-size:0.85rem;font-weight:700;color:' + Colors.SCORE_1
            + ';margin-bottom:6px;">Tech Risks (Score &lt; 3.0)</div>',
            unsafe_allow_html=True,
        )
        if risks:
            for d, s in sorted(risks, key=lambda x: x[1]):
                band = get_rating_band(round(s))
                st.markdown(
                    '<div style="padding:6px 10px;border-left:3px solid ' + band.color
                    + ';background:' + _hex_to_rgba(Colors.SCORE_1, 0.05)
                    + ';border-radius:4px;margin:3px 0;font-size:0.8rem;">'
                    + '<strong style="color:' + band.color + ';">' + str(round(s, 1)) + '</strong> '
                    + d + '</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div style="font-size:0.8rem;color:' + Colors.TEXT + ';opacity:0.5;">'
                + 'No tech risks identified.</div>',
                unsafe_allow_html=True,
            )

    with col_strength:
        st.markdown(
            '<div style="font-size:0.85rem;font-weight:700;color:' + Colors.SCORE_5
            + ';margin-bottom:6px;">Tech Strengths (Score &gt;= 4.0)</div>',
            unsafe_allow_html=True,
        )
        if strengths:
            for d, s in sorted(strengths, key=lambda x: x[1], reverse=True):
                band = get_rating_band(round(s))
                st.markdown(
                    '<div style="padding:6px 10px;border-left:3px solid ' + band.color
                    + ';background:' + _hex_to_rgba(Colors.SCORE_5, 0.05)
                    + ';border-radius:4px;margin:3px 0;font-size:0.8rem;">'
                    + '<strong style="color:' + band.color + ';">' + str(round(s, 1)) + '</strong> '
                    + d + '</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div style="font-size:0.8rem;color:' + Colors.TEXT + ';opacity:0.5;">'
                + 'No standout tech strengths.</div>',
                unsafe_allow_html=True,
            )

    # ---- Section 11: Methodology Note ----
    render_section_header("About WAR", "Well Architected Review framework")

    st.markdown(
        '<div style="background:' + _hex_to_rgba(Colors.PRODUCT_TECH, 0.04)
        + ';border-radius:8px;padding:14px 16px;border-left:3px solid ' + Colors.PRODUCT_TECH + ';">'
        + '<div style="font-size:0.8rem;color:' + Colors.TEXT + ';line-height:1.6;">'
        + 'The <strong>WAR (Well Architected Review)</strong> framework is adapted from the '
        + 'AWS Well-Architected Framework for PE technology due diligence. It decomposes '
        + 'technology maturity into <strong>9 measurable sub-drivers</strong> organized across '
        + '<strong>3 pillars</strong> (6 AWS WAR Pillars). Each sub-driver receives '
        + 'industry x segment specific weights, enabling context-aware scoring that '
        + 'differentiates a SaaS enterprise platform from a consumer retail application.'
        + '<br><br>'
        + '<strong>Sources:</strong> AWS Well-Architected Framework, DORA State of DevOps, '
        + 'Thoughtworks Technology Radar, TOGAF, ISO 27001, and 170+ additional references.'
        + '</div></div>',
        unsafe_allow_html=True,
    )

    render_methodology_note()
    render_footer()


main()
