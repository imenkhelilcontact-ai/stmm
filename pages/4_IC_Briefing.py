import streamlit as st
import plotly.graph_objects as go
from datetime import datetime

from config.palette import Colors, Rating, SCORE_COLORS, DIMENSION_COLORS
from config.weights import DIMENSION_WEIGHTS, TECH_DD_WEIGHTS
from engine.scoring import (
    get_rating_band, compute_dimension_scores, compute_composite_score,
    compute_tech_dd_scores, compute_tech_composite,
    generate_good_profile, generate_mixed_profile, generate_poor_profile,
    generate_tech_dd_profile, get_score_interpretation, get_flags,
)
from engine.comparator import DIMENSIONS, TECH_DD_DRIVERS
from visuals.radar_global import create_global_dd_radar, create_tech_dd_radar
from visuals.components import (
    render_page_header, render_section_header, render_sidebar_filters,
    render_score_badge, render_red_flags, render_green_flags,
    render_footer, render_rating_legend,
)

# ── Plotly 6.x helper ──────────────────────────────────────────
def _rating_label(score):
    r = get_rating_band(score)
    return r.label if hasattr(r, 'label') else str(r)

def _rating_color(label):
    mapping = {
        "Distressed": "#C0392B",
        "Below Market": "#E8853D",
        "Market Standard": "#2E8B57",
        "Above Market": "#1B3A5C",
        "Best in Class": "#4A3D8F",
    }
    return mapping.get(label, "#666666")

def _hex_to_rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return "rgba(" + str(r) + "," + str(g) + "," + str(b) + "," + str(alpha) + ")"

# ── Constants ───────────────────────────────────────────────────
DEAL_STAGES = ["Screening", "LOI / Indicative Offer", "Confirmatory DD", "Final IC"]
PROFILES = {
    "Strong Performer": generate_good_profile,
    "Mixed / Average": generate_mixed_profile,
    "Weak / At Risk": generate_poor_profile,
}
WAR_PILLARS = {
    "Operational Excellence": ["DevOps / DORA Maturity"],
    "Security": ["Security Posture"],
    "Reliability": ["Architecture Maturity"],
    "Performance Efficiency": ["Scalability & Performance"],
    "Cost Optimization": ["R&D Efficiency"],
    "Sustainability": ["Tech Debt Ratio"],
}
PE_EXPERT_LENSES = {
    "Data Lens": ["Data Architecture"],
    "AI/ML Lens": ["AI Integration Level"],
    "Platform Economy Lens": ["API Economy Readiness"],
}
PILLAR_ICONS = {
    "Operational Excellence": "⚙️",
    "Security": "🛡️",
    "Reliability": "🏗️",
    "Performance Efficiency": "⚡",
    "Cost Optimization": "💰",
    "Sustainability": "🌱",
}
LENS_ICONS = {
    "Data Lens": "💾",
    "AI/ML Lens": "🤖",
    "Platform Economy Lens": "🌐",
}

# ── Verdict Logic ───────────────────────────────────────────────
def _get_verdict(score):
    if score >= 4.0:
        return "STRONG GO", "#1A5632", "#E8F5E9"
    elif score >= 3.0:
        return "GO WITH CONDITIONS", "#2E7D6B", "#E0F2F1"
    elif score >= 2.0:
        return "CONDITIONAL \u2014 SIGNIFICANT GAPS", "#E8853D", "#FFF3E0"
    else:
        return "CAUTION / NO-GO", "#C0392B", "#FFEBEE"

def _get_verdict_narrative(score, company):
    if score >= 4.0:
        return (
            f"{company} demonstrates a strong and mature technology foundation across "
            "all assessed dimensions. The technology stack is well-architected, scalable, "
            "and positioned to support the investment thesis with minimal remediation required. "
            "Recommend proceeding with standard tech-related closing conditions."
        )
    elif score >= 3.0:
        return (
            f"{company} presents a solid technology base with identifiable but manageable "
            "improvement areas. No critical blockers were found; however, targeted investment "
            "in specific dimensions will be needed post-close to unlock full value creation "
            "potential. Recommend proceeding with specific tech conditions in the SPA."
        )
    elif score >= 2.0:
        return (
            f"{company} exhibits material technology gaps that require significant post-close "
            "investment and management attention. While the business fundamentals may justify "
            "the deal, the technology risk profile warrants a detailed 100-day remediation plan "
            "and should be factored into valuation. Proceed with caution and enhanced conditions."
        )
    else:
        return (
            f"{company} reveals critical technology deficiencies across multiple dimensions. "
            "The current technology state poses substantial execution risk to the investment "
            "thesis. Recommend either (a) significant valuation adjustment reflecting tech debt, "
            "(b) a structured pre-close remediation milestone, or (c) passing on the opportunity."
        )

# ── Dimension Narrative Generator ───────────────────────────────
def _dim_narrative(dim_name, score):
    band = _rating_label(score)
    if score >= 4.0:
        return f"**{dim_name}** ({score:.1f}/5 \u2014 {band}): Strong maturity. This dimension is a clear asset and competitive differentiator."
    elif score >= 3.0:
        return f"**{dim_name}** ({score:.1f}/5 \u2014 {band}): Adequate maturity with room for improvement. Targeted enhancements recommended post-close."
    elif score >= 2.0:
        return f"**{dim_name}** ({score:.1f}/5 \u2014 {band}): Below expectations. Requires structured investment and a clear remediation roadmap."
    else:
        return f"**{dim_name}** ({score:.1f}/5 \u2014 {band}): Critical gap. This dimension represents a material risk to the investment thesis."

# ── Pillar Score Calculator ─────────────────────────────────────
def _compute_pillar_scores(tech_scores):
    pillar_scores = {}
    for pillar, drivers in WAR_PILLARS.items():
        vals = [tech_scores.get(d, 3.0) for d in drivers]
        pillar_scores[pillar] = sum(vals) / len(vals) if vals else 3.0
    return pillar_scores

# ── PPT Prompt Generator ───────────────────────────────────────
def _generate_ppt_prompt(company, stage, thesis, geography, industry,
                         segment, composite, dim_scores, tech_scores,
                         red_flags, green_flags):
    pillar_scores = _compute_pillar_scores(tech_scores)
    verdict, _, _ = _get_verdict(composite)

    dim_lines = ""
    for dim, sc in dim_scores.items():
        band = _rating_label(sc)
        dim_lines += f"  - {dim}: {sc:.1f}/5 ({band})\n"

    tech_lines = ""
    for drv, sc in tech_scores.items():
        band = _rating_label(sc)
        tech_lines += f"  - {drv}: {sc:.1f}/5 ({band})\n"

    pillar_lines = ""
    for p, sc in pillar_scores.items():
        pillar_lines += f"  - {p}: {sc:.1f}/5\n"

    red_text = "\n".join(f"  - {f}" for f in red_flags) if red_flags else "  - None identified"
    green_text = "\n".join(f"  - {f}" for f in green_flags) if green_flags else "  - None identified"

    prompt = f"""You are a senior management consultant at a top-tier PE advisory firm.
Create a professional Investment Committee (IC) Technology Due Diligence briefing deck.

CONTEXT:
- Company: {company}
- Deal Stage: {stage}
- Geography: {geography} | Industry: {industry} | Segment: {segment}
- Investment Thesis: {thesis}

SCORING RESULTS:
- Composite Tech Maturity Score: {composite:.2f}/5.00
- IC Verdict: {verdict}

DIMENSION SCORES:
{dim_lines}
WAR PILLAR SCORES (AWS Well-Architected Framework — 6 Pillars):
{pillar_lines}
TECH/AI SUB-DRIVER SCORES:
{tech_lines}
RED FLAGS:
{red_text}

GREEN FLAGS:
{green_text}

SLIDE STRUCTURE (create these slides):
1. Title Slide: "{company} \u2014 Technology Due Diligence" with date and Singulier branding
2. Executive Verdict: Large score display, Go/No-Go recommendation, 3-bullet summary
3. Scoring Overview: Radar chart description + 6 dimension scores in a clean table
4. Dimension Deep Dive (1 slide per dimension): Score, key findings, risks, recommendations
5. Tech/AI WAR Assessment: 6-pillar overview (Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, Sustainability) with 9 sub-driver scores
6. WAR Deep Dive \u2014 Build Pillar: Architecture, Tech Debt, Data Architecture findings
7. WAR Deep Dive \u2014 Run Pillar: DevOps/DORA, Scalability, R&D Efficiency findings
8. WAR Deep Dive \u2014 Protect Pillar: Security, API Readiness, AI Integration findings
9. Red Flags & Risk Register: All red flags with severity, impact, and mitigants
10. Value Creation Opportunities: Green flags + improvement roadmap with quick wins
11. 100-Day Technology Plan: Priority actions, resource needs, budget estimates
12. IC Recommendation: Final verdict, key conditions, go/no-go with rationale

DESIGN GUIDELINES:
- Color palette: Navy (#1B3A5C), Teal (#2E7D6B), Purple (#4A3D8F), White backgrounds
- Score colors: Red (1-2), Orange/Gold (3), Teal/Green (4-6)
- Clean, minimal design. No clip art. Professional PE aesthetic.
- Use the Singulier TECH Maturity Model (STMM) branding
- Each slide should have a clear takeaway in the header

FORMAT: Provide the content for each slide with:
- Slide title
- Key message / header takeaway
- Bullet points or table content
- Speaker notes

Make it boardroom-ready for a PE Investment Committee audience."""

    return prompt

# ══════════════════════════════════════════════════════════════════
# PAGE LAYOUT
# ══════════════════════════════════════════════════════════════════
st.set_page_config(page_title="STMM \u2014 IC Briefing", page_icon="\U0001f4cb", layout="wide")

# ── Sidebar ─────────────────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.markdown("### \U0001f3e2 Company Details")
company_name = st.sidebar.text_input("Company Name", value="TargetCo", help="Name of the target company")
deal_stage = st.sidebar.selectbox("Deal Stage", DEAL_STAGES, index=2)
investment_thesis = st.sidebar.text_area(
    "Investment Thesis (optional)",
    value="Platform consolidation play in fragmented market with strong recurring revenue base.",
    height=80,
)
ic_date = st.sidebar.date_input("IC Date", value=datetime.today())

st.sidebar.markdown("---")
st.sidebar.markdown("### \U0001f4ca Assessment Parameters")
geography, industry, segment, weight_mode = render_sidebar_filters()

st.sidebar.markdown("")
_apply_clicked = st.sidebar.button(
    "\u2705 Apply Assessment Settings",
    type="primary",
    width='stretch',
    help="Click to apply the selected geography, industry, segment and weights to the scoring",
)

# Store selections in session state when Apply is clicked
if _apply_clicked:
    st.session_state["ic_geography"] = geography
    st.session_state["ic_industry"] = industry
    st.session_state["ic_segment"] = segment
    st.session_state["ic_weight_mode"] = weight_mode
    st.session_state["ic_applied"] = True

# Use stored values if available, otherwise use current sidebar values
if st.session_state.get("ic_applied", False):
    geography = st.session_state.get("ic_geography", geography)
    industry = st.session_state.get("ic_industry", industry)
    segment = st.session_state.get("ic_segment", segment)
    weight_mode = st.session_state.get("ic_weight_mode", weight_mode)

st.sidebar.markdown("")
if st.session_state.get("ic_applied", False):
    st.sidebar.success(
        f"\u2705 **Applied:**\n"
        f"- {st.session_state.get('ic_geography', geography)}\n"
        f"- {st.session_state.get('ic_industry', industry)}\n"
        f"- {st.session_state.get('ic_segment', segment)}\n"
        f"- {st.session_state.get('ic_weight_mode', weight_mode)}"
    )
else:
    st.sidebar.warning("\u26a0\ufe0f Select parameters above and click **Apply** to score the assessment.")

st.sidebar.markdown("---")
st.sidebar.markdown("### \U0001f464 Company Profile")
profile_choice = st.sidebar.selectbox(
    "Demo Profile",
    list(PROFILES.keys()),
    index=1,
    help="Select a demo profile to simulate IC briefing content",
)

if _apply_clicked:
    st.session_state["ic_profile"] = profile_choice
    st.session_state["ic_company"] = company_name
    st.session_state["ic_stage"] = deal_stage
    st.session_state["ic_thesis"] = investment_thesis

if st.session_state.get("ic_applied", False):
    profile_choice = st.session_state.get("ic_profile", profile_choice)

# ── Generate Scores ─────────────────────────────────────────────
profile_fn = PROFILES[profile_choice]
profile_data = profile_fn()
# Look up weights for selected industry/segment
_wkey = industry + "__" + segment
if "Equal" in weight_mode or _wkey not in DIMENSION_WEIGHTS:
    _dim_weights = {d: round(1.0 / len(DIMENSIONS), 4) for d in DIMENSIONS}
else:
    _dim_weights = DIMENSION_WEIGHTS[_wkey]

if "Equal" in weight_mode or _wkey not in TECH_DD_WEIGHTS:
    _tech_weights = {d: round(1.0 / len(TECH_DD_DRIVERS), 4) for d in TECH_DD_DRIVERS}
else:
    _tech_weights = TECH_DD_WEIGHTS[_wkey]

dim_scores = profile_data  # profile already returns {dim: score}
composite = compute_composite_score(dim_scores, _dim_weights)
_rating_obj = get_rating_band(composite)
rating_band = _rating_obj.label if hasattr(_rating_obj, 'label') else str(_rating_obj)
interpretation = get_score_interpretation(composite)
_flags = get_flags(dim_scores)
red_flags = _flags[0] if len(_flags) > 0 else []
green_flags = _flags[1] if len(_flags) > 1 else []

tech_profile = generate_tech_dd_profile(profile_choice.split("/")[0].strip().lower()
    if "Strong" in profile_choice else "mixed" if "Mixed" in profile_choice else "poor")

# Fix: map profile_choice to tech profile type
if "Strong" in profile_choice:
    _tech_type = "good"
elif "Weak" in profile_choice:
    _tech_type = "poor"
else:
    _tech_type = "mixed"
tech_profile = generate_tech_dd_profile(_tech_type)
tech_scores = compute_tech_dd_scores(tech_profile)
tech_composite = compute_tech_composite(tech_scores, _tech_weights)

verdict_label, verdict_color, verdict_bg = _get_verdict(composite)
pillar_scores = _compute_pillar_scores(tech_scores)

# ── Page Header ─────────────────────────────────────────────────
render_page_header(
    "\U0001f4cb Investment Committee \u2014 Tech DD Briefing",
    "Structured technology due diligence memo for IC decision-making",
)

# ── IC Meta Bar ─────────────────────────────────────────────────
meta_cols = st.columns(5)
with meta_cols[0]:
    st.markdown(f"**\U0001f3e2 Company:** {company_name}")
with meta_cols[1]:
    st.markdown(f"**\U0001f4c5 IC Date:** {ic_date.strftime('%d %b %Y')}")
with meta_cols[2]:
    st.markdown(f"**\U0001f4cb Stage:** {deal_stage}")
with meta_cols[3]:
    st.markdown(f"**\U0001f30d Geo:** {geography}")
with meta_cols[4]:
    st.markdown(f"**\U0001f3ed Industry:** {industry} / {segment}")

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 1: VERDICT BANNER
# ══════════════════════════════════════════════════════════════════
st.markdown(
    f"""
    <div style="background:{verdict_bg}; border-left:6px solid {verdict_color};
                padding:24px 32px; border-radius:8px; margin-bottom:24px;">
        <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap;">
            <div>
                <div style="font-size:14px; color:#666; text-transform:uppercase;
                            letter-spacing:1px; margin-bottom:4px;">IC Verdict</div>
                <div style="font-size:28px; font-weight:700; color:{verdict_color};">
                    {verdict_label}
                </div>
            </div>
            <div style="text-align:center;">
                <div style="font-size:48px; font-weight:800; color:{verdict_color};">
                    {composite:.2f}
                </div>
                <div style="font-size:14px; color:#666;">/ 5.00 \u2014 {rating_band}</div>
            </div>
            <div style="max-width:280px;">
                <div style="font-size:14px; color:#666; text-transform:uppercase;
                            letter-spacing:1px; margin-bottom:4px;">Tech DD Composite</div>
                <div style="font-size:24px; font-weight:700; color:{verdict_color};">
                    {tech_composite:.2f}<span style="font-size:14px; color:#666;"> / 5.00</span>
                </div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ══════════════════════════════════════════════════════════════════
# SECTION 2: EXECUTIVE SUMMARY
# ══════════════════════════════════════════════════════════════════
render_section_header("\U0001f4dd Executive Summary", "Auto-generated narrative for IC consumption")

verdict_narrative = _get_verdict_narrative(composite, company_name)
st.markdown(
    f"""<div style="background:#FFFFFF; border:1px solid #E0E0E0; border-radius:8px;
                    padding:20px 24px; margin-bottom:16px; line-height:1.7;
                    font-size:15px; color:#2C3E50;">
        {verdict_narrative}
    </div>""",
    unsafe_allow_html=True,
)

# Key metrics summary row
sum_cols = st.columns(4)
with sum_cols[0]:
    st.metric("Global DD Score", f"{composite:.2f} / 5", delta=rating_band)
with sum_cols[1]:
    st.metric("Tech/AI Score", f"{tech_composite:.2f} / 5", delta=getattr(get_rating_band(tech_composite), 'label', str(get_rating_band(tech_composite))))
with sum_cols[2]:
    st.metric("Red Flags", str(len(red_flags)), delta="Critical" if len(red_flags) > 2 else "Manageable",
              delta_color="inverse")
with sum_cols[3]:
    st.metric("Green Flags", str(len(green_flags)), delta="Strong" if len(green_flags) > 2 else "Limited")

if investment_thesis:
    st.markdown(
        f"""<div style="background:#F0EBF8; border-left:4px solid {Colors.PRODUCT_TECH};
                        padding:12px 16px; border-radius:4px; margin-top:8px;">
            <strong>\U0001f3af Investment Thesis:</strong> {investment_thesis}
        </div>""",
        unsafe_allow_html=True,
    )

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 3: DIMENSION SCORECARD + RADAR
# ══════════════════════════════════════════════════════════════════
render_section_header("\U0001f4ca Dimension Scorecard", "All 6 due diligence dimensions")

sc_left, sc_right = st.columns([3, 2])

with sc_left:
    # Build dimension table
    dim_colors_map = {
        "Operational / Delivery": Colors.OPERATIONAL,
        "Financial / GTM": Colors.FINANCIAL_GTM,
        "Customer / Market": Colors.CUSTOMER_MARKET,
        "Product / Tech / AI": Colors.PRODUCT_TECH,
        "Compliance / Regulatory": Colors.COMPLIANCE,
        "ESG / Exit Readiness": Colors.ESG_EXIT,
    }
    rows_html = ""
    for dim in DIMENSIONS:
        sc = dim_scores.get(dim, 3.0)
        band = _rating_label(sc)
        badge_color = _rating_color(band)
        dim_color = dim_colors_map.get(dim, "#666")
        if sc >= 4.0:
            assessment = "Strong \u2014 competitive asset"
        elif sc >= 3.0:
            assessment = "Adequate \u2014 targeted improvement needed"
        elif sc >= 2.0:
            assessment = "Below par \u2014 investment required"
        else:
            assessment = "Critical gap \u2014 material risk"
        bg = _hex_to_rgba(badge_color, 0.12)
        rows_html += "<tr style=\"border-bottom:1px solid #F0F0F0;\">"
        rows_html += "<td style=\"padding:10px 12px;\"><span style=\"display:inline-block;width:10px;height:10px;border-radius:50%;background:" + dim_color + ";margin-right:8px;vertical-align:middle;\"></span>" + dim + "</td>"
        rows_html += "<td style=\"padding:10px 12px;text-align:center;font-weight:700;color:" + badge_color + ";\">" + f"{sc:.1f}" + "</td>"
        rows_html += "<td style=\"padding:10px 12px;text-align:center;\"><span style=\"background:" + bg + ";color:" + badge_color + ";padding:3px 10px;border-radius:12px;font-size:12px;font-weight:600;\">" + band + "</span></td>"
        rows_html += "<td style=\"padding:10px 12px;color:#555;font-size:13px;\">" + assessment + "</td>"
        rows_html += "</tr>"
    full_table = "<table style=\"width:100%;border-collapse:collapse;font-size:14px;\"><thead><tr style=\"background:#F7F8FA;border-bottom:2px solid #E0E0E0;\"><th style=\"padding:10px 12px;text-align:left;\">Dimension</th><th style=\"padding:10px 12px;text-align:center;\">Score</th><th style=\"padding:10px 12px;text-align:center;\">Rating</th><th style=\"padding:10px 12px;text-align:left;\">Assessment</th></tr></thead><tbody>" + rows_html + "</tbody></table>"
    st.markdown(full_table, unsafe_allow_html=True)
    legend_html = """<div style="display:flex;gap:24px;margin-top:12px;padding:10px 12px;background:#F7F8FA;border-radius:6px;font-size:12px;align-items:center;flex-wrap:wrap;"><span style="color:#888;font-weight:600;">LEGEND:</span><span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#C0392B;margin-right:4px;vertical-align:middle;"></span><span style="color:#C0392B;font-weight:600;">Distressed</span> (1-2)</span><span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#E8853D;margin-right:4px;vertical-align:middle;"></span><span style="color:#E8853D;font-weight:600;">Below Market</span> (2-3)</span><span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#2E8B57;margin-right:4px;vertical-align:middle;"></span><span style="color:#2E8B57;font-weight:600;">Market Standard</span> (3-4)</span><span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#1B3A5C;margin-right:4px;vertical-align:middle;"></span><span style="color:#1B3A5C;font-weight:600;">Above Market</span> (4-5)</span><span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#4A3D8F;margin-right:4px;vertical-align:middle;"></span><span style="color:#4A3D8F;font-weight:600;">Best in Class</span> (5-6)</span></div>"""
    st.markdown(legend_html, unsafe_allow_html=True)

with sc_right:
    radar_fig = create_global_dd_radar(dim_scores, title="Dimension Radar")
    st.plotly_chart(radar_fig, width='stretch', key="ic_dim_radar")

# Dimension narratives (expandable)
with st.expander("\U0001f4d6 Detailed Dimension Commentary", expanded=False):
    for dim in DIMENSIONS:
        sc = dim_scores.get(dim, 3.0)
        st.markdown(_dim_narrative(dim, sc))

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# SECTION 4: TECH/AI WAR ASSESSMENT
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f9e0 Tech/AI Deep Dive \u2014 Well Architected Review",
    "6-Pillar AWS Well-Architected Review pillar assessment",
)

# Pillar summary cards
p_row1 = st.columns(3)
p_row2 = st.columns(3)
_all_pcols = list(p_row1) + list(p_row2)
for idx, (pillar, drivers) in enumerate(WAR_PILLARS.items()):
    with _all_pcols[idx]:
        p_score = pillar_scores[pillar]
        p_band = _rating_label(p_score)
        p_verdict_color = SCORE_COLORS.get(int(round(p_score)), SCORE_COLORS[3])
        icon = PILLAR_ICONS[pillar]
        st.markdown(
            f"""<div style="background:#FFFFFF; border:1px solid #E0E0E0;
                            border-top:4px solid {p_verdict_color};
                            border-radius:8px; padding:16px; text-align:center;">
                <div style="font-size:24px;">{icon}</div>
                <div style="font-size:16px; font-weight:700; margin:4px 0;">{pillar}</div>
                <div style="font-size:32px; font-weight:800; color:{p_verdict_color};">{p_score:.1f}</div>
                <div style="font-size:12px; color:#888;">{p_band}</div>
            </div>""",
            unsafe_allow_html=True,
        )
        # Sub-driver details
        for drv in drivers:
            d_score = tech_scores.get(drv, 3.0)
            d_color = SCORE_COLORS.get(int(round(d_score)), SCORE_COLORS[3])
            st.markdown(
                f"""<div style="display:flex; justify-content:space-between;
                                align-items:center; padding:6px 8px;
                                border-bottom:1px solid #F5F5F5; font-size:13px;">
                    <span>{drv}</span>
                    <span style="font-weight:700; color:{d_color};">{d_score:.1f}</span>
                </div>""",
                unsafe_allow_html=True,
            )


# Expert Lenses section
st.markdown("")
st.markdown(
    "<div style=\'background:#F0EBF8;border-left:4px solid #4A3D8F;padding:10px 16px;border-radius:4px;margin-bottom:12px;\'>"
    "<strong>\U0001f50d PE Expert Lenses</strong> \u2014 Specialized assessment layers beyond the core 6 pillars"
    "</div>",
    unsafe_allow_html=True,
)
lens_cols = st.columns(3)
for lidx, (lens_name, lens_drivers) in enumerate(PE_EXPERT_LENSES.items()):
    with lens_cols[lidx]:
        l_icon = LENS_ICONS.get(lens_name, "\U0001f50d")
        for ld in lens_drivers:
            l_score = tech_scores.get(ld, 3.0)
            l_color = SCORE_COLORS.get(int(round(l_score)), SCORE_COLORS[3])
            l_band = _rating_label(l_score)
        st.markdown(
            "<div style=\'background:#FFFFFF;border:1px solid #E0E0E0;border-left:3px solid #4A3D8F;"
            "border-radius:8px;padding:14px;text-align:center;\'>"
            "<div style=\'font-size:22px;\'>" + l_icon + "</div>"
            "<div style=\'font-size:14px;font-weight:700;margin:4px 0;\'>" + lens_name + "</div>"
            "<div style=\'font-size:28px;font-weight:800;color:" + l_color + ";\'>" + f"{l_score:.1f}" + "</div>"
            "<div style=\'font-size:11px;color:#888;\'>" + l_band + "</div>"
            "<div style=\'font-size:12px;color:#555;margin-top:4px;\'>" + ld + "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

# Tech radar
st.markdown("")
tech_radar_left, tech_radar_right = st.columns([1, 1])
with tech_radar_left:
    tech_fig = create_tech_dd_radar(tech_scores, title="Tech/AI Sub-Driver Radar")
    st.plotly_chart(tech_fig, width='stretch', key="ic_tech_radar")
with tech_radar_right:
    # WAR summary narrative
    # WAR Summary in 6-pillar box layout
    # WAR Summary in 6-pillar box layout
    st.markdown("#### \U0001f4cb WAR Summary")
    war_sum_row1 = st.columns(3)
    war_sum_row2 = st.columns(3)
    _war_sum_cols = list(war_sum_row1) + list(war_sum_row2)
    for widx, (pillar, drivers) in enumerate(WAR_PILLARS.items()):
        with _war_sum_cols[widx]:
            p_sc = pillar_scores[pillar]
            if p_sc >= 3.5:
                p_status = "\u2705 Strong"
                p_border = "#2E8B57"
            elif p_sc >= 2.5:
                p_status = "\u26a0\ufe0f Adequate"
                p_border = "#E8853D"
            else:
                p_status = "\u274c Weak"
                p_border = "#C0392B"
            p_icon = PILLAR_ICONS.get(pillar, "\u2699\ufe0f")
            drv_html = ""
            for drv in drivers:
                d_sc = tech_scores.get(drv, 3.0)
                d_band = _rating_label(d_sc)
                d_color = SCORE_COLORS.get(int(round(d_sc)), SCORE_COLORS[3])
                if d_sc >= 3.5:
                    d_icon = "\u2705"
                elif d_sc >= 2.5:
                    d_icon = "\u26a0\ufe0f"
                else:
                    d_icon = "\u274c"
                drv_html += "<div style=\'display:flex;justify-content:space-between;align-items:center;padding:4px 0;border-top:1px solid #F0F0F0;font-size:12px;\'>"
                drv_html += "<span>" + d_icon + " " + drv + "</span>"
                drv_html += "<span style=\'font-weight:700;color:" + d_color + ";font-size:13px;\'>" + f"{d_sc:.1f}" + "</span>"
                drv_html += "</div>"
            st.markdown(
                "<div style=\'background:#FFFFFF;border:1px solid #E0E0E0;border-top:4px solid " + p_border + ";"
                "border-radius:8px;padding:14px;min-height:160px;\'>"
                "<div style=\'display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;\'>"
                "<div>"
                "<div style=\'font-size:20px;\'>" + p_icon + "</div>"
                "<div style=\'font-size:13px;font-weight:700;color:#2C3E50;\'>" + pillar + "</div>"
                "</div>"
                "<div style=\'text-align:right;\'>"
                "<div style=\'font-size:22px;font-weight:800;color:" + p_border + ";\'>" + f"{p_sc:.1f}" + "</div>"
                "<div style=\'font-size:10px;color:#888;\'>" + p_status + "</div>"
                "</div>"
                "</div>"
                + drv_html +
                "</div>",
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════════════════════════
# SECTION 6: IC RECOMMENDATION (MBB-GRADE)
# ══════════════════════════════════════════════════════════════════
render_section_header("\U0001f3af IC Recommendation", "Structured recommendation with conditions and value creation roadmap")

# ── 6A: VERDICT BOX ─────────────────────────────────────────────
st.markdown(
    "<div style='background:" + verdict_bg + ";border:2px solid " + verdict_color + ";"
    "border-radius:8px;padding:24px 28px;margin-bottom:20px;'>"
    "<div style='display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;'>"
    "<div>"
    "<div style='font-size:12px;color:#888;text-transform:uppercase;letter-spacing:1.5px;'>IC VERDICT</div>"
    "<div style='font-size:24px;font-weight:800;color:" + verdict_color + ";margin-top:4px;'>" + verdict_label + "</div>"
    "</div>"
    "<div style='text-align:right;'>"
    "<div style='font-size:36px;font-weight:800;color:" + verdict_color + ";'>" + f"{composite:.2f}" + "</div>"
    "<div style='font-size:12px;color:#888;'>/ 5.00 Composite</div>"
    "</div>"
    "</div>"
    "<div style='margin-top:16px;padding-top:16px;border-top:1px solid " + _hex_to_rgba(verdict_color, 0.2) + ";"
    "font-size:14px;color:#2C3E50;line-height:1.7;'>"
    + _get_verdict_narrative(composite, company_name) +
    "</div>"
    "</div>",
    unsafe_allow_html=True,
)

# ── 6B: KEY DEAL CONDITIONS ─────────────────────────────────────
st.markdown("### Key Deal Conditions")
st.markdown("<div style='font-size:13px;color:#888;margin-bottom:12px;'>Recommended SPA provisions and post-close requirements</div>", unsafe_allow_html=True)

if composite >= 4.0:
    _conditions = [
        ("Standard", "Technology R&W", "Standard technology representations and warranties in SPA", "Pre-close"),
        ("Standard", "Tech Audit", "Post-close tech audit within 90 days to confirm DD findings", "0-90 days"),
        ("Standard", "Key-Person", "Retention packages for CTO and senior engineering leadership", "Pre-close"),
        ("Advisory", "Board Reporting", "Quarterly technology KPI dashboard to the board", "Ongoing"),
    ]
elif composite >= 3.0:
    _conditions = [
        ("Required", "Remediation Plan", "Detailed technology remediation plan with milestones agreed pre-close", "Pre-close"),
        ("Required", "Budget Allocation", "Ring-fenced post-close tech investment budget in financial model", "Pre-close"),
        ("Required", "Escrow/Holdback", "Escrow or holdback provision for identified tech debt items", "Pre-close"),
        ("Advisory", "CTO Assessment", "Independent CTO/VP Eng capability assessment; hire if gap exists", "0-60 days"),
        ("Advisory", "Board Reporting", "Monthly technology KPI reporting to the board for first 12 months", "Ongoing"),
    ]
elif composite >= 2.0:
    _conditions = [
        ("Critical", "Remediation Budget", "Detailed remediation budget included in financial model (est. 15-25% of EV)", "Pre-close"),
        ("Critical", "Architecture PoC", "Pre-close proof of concept for critical architecture modernization", "Pre-close"),
        ("Critical", "CTO Hire", "Mandatory CTO hire within 60 days; interim CTO from Day 1", "0-60 days"),
        ("Required", "Valuation Adj.", "Valuation adjustment reflecting estimated tech debt remediation cost", "Pre-close"),
        ("Required", "Risk Register", "Technology risk register as board-level standing agenda item", "Ongoing"),
        ("Advisory", "External Audit", "Quarterly independent technology progress audit for 24 months", "Ongoing"),
    ]
else:
    _conditions = [
        ("Critical", "Rebuild Estimate", "Full technology rebuild cost estimate by independent third party", "Pre-close"),
        ("Critical", "Valuation Impact", "Significant valuation reduction reflecting technology risk (est. 25-40% of EV)", "Pre-close"),
        ("Critical", "Walk-Away Review", "Formal review: proceed only if tech is not core to investment thesis", "Pre-close"),
        ("Required", "Milestone Earnout", "Milestone-based earnout tied to technology remediation targets", "Pre-close"),
        ("Required", "Board Oversight", "Board-level technology oversight committee from Day 1", "Day 1"),
        ("Required", "CTO + Team", "Full engineering leadership team rebuild within 90 days", "0-90 days"),
    ]

_sev_colors = {"Critical": "#C0392B", "Required": "#E8853D", "Standard": "#2E8B57", "Advisory": "#1B3A5C"}

cond_rows = ""
for sev, item, desc, timing in _conditions:
    sc = _sev_colors.get(sev, "#666")
    bg = _hex_to_rgba(sc, 0.08)
    cond_rows += "<tr style='border-bottom:1px solid #F0F0F0;'>"
    cond_rows += "<td style='padding:8px 12px;'><span style='background:" + bg + ";color:" + sc + ";padding:2px 8px;border-radius:10px;font-size:11px;font-weight:700;'>" + sev + "</span></td>"
    cond_rows += "<td style='padding:8px 12px;font-weight:600;color:#2C3E50;'>" + item + "</td>"
    cond_rows += "<td style='padding:8px 12px;color:#555;font-size:13px;'>" + desc + "</td>"
    cond_rows += "<td style='padding:8px 12px;color:#888;font-size:12px;text-align:center;'>" + timing + "</td>"
    cond_rows += "</tr>"

cond_table = "<table style='width:100%;border-collapse:collapse;font-size:14px;'><thead><tr style='background:#F7F8FA;border-bottom:2px solid #E0E0E0;'><th style='padding:8px 12px;text-align:left;width:90px;'>Priority</th><th style='padding:8px 12px;text-align:left;width:140px;'>Condition</th><th style='padding:8px 12px;text-align:left;'>Description</th><th style='padding:8px 12px;text-align:center;width:100px;'>Timing</th></tr></thead><tbody>" + cond_rows + "</tbody></table>"
st.markdown(cond_table, unsafe_allow_html=True)

st.markdown("---")

# ── 6C: 100-DAY TECHNOLOGY PLAN ─────────────────────────────────
st.markdown("### \U0001f4c5 100-Day Technology Transformation Plan")
st.markdown("<div style='font-size:13px;color:#888;margin-bottom:16px;'>Phased approach to technology remediation and value creation</div>", unsafe_allow_html=True)

phase_cols = st.columns(3)

# Build phase data based on scores
_arch_low = tech_scores.get("Architecture Maturity", 3) < 4
_debt_low = tech_scores.get("Tech Debt Ratio", 3) < 4
_sec_low = tech_scores.get("Security Posture", 3) < 4
_devops_low = tech_scores.get("DevOps / DORA Maturity", 3) < 4
_data_low = tech_scores.get("Data Architecture", 3) < 4
_api_low = tech_scores.get("API Economy Readiness", 3) < 4
_ai_low = tech_scores.get("AI Integration Level", 3) < 4
_scale_low = tech_scores.get("Scalability & Performance", 3) < 4
_rnd_low = tech_scores.get("R&D Efficiency", 3) < 4

with phase_cols[0]:
    st.markdown(
        "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-top:4px solid #C0392B;border-radius:8px;padding:16px;min-height:340px;'>"
        "<div style='font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;'>PHASE 1</div>"
        "<div style='font-size:18px;font-weight:700;color:#C0392B;margin:4px 0 4px 0;'>Stabilize</div>"
        "<div style='font-size:12px;color:#888;margin-bottom:12px;'>Days 0 — 30 | Assess & Secure</div>"
        "<div style='font-size:13px;color:#2C3E50;line-height:1.8;'>"
        + ("<div>• Complete technology asset inventory</div>" if True else "")
        + ("<div>• Security audit + penetration testing</div>" if _sec_low else "")
        + ("<div>• Tech debt inventory & prioritization</div>" if _debt_low else "")
        + "<div>• Engineering team assessment & retention</div>"
        + "<div>• Production stability review</div>"
        + ("<div>• Incident response protocol setup</div>" if _sec_low else "")
        + "<div>• Establish tech KPI baseline</div>"
        + "</div>"
        "<div style='margin-top:12px;padding-top:8px;border-top:1px solid #F0F0F0;font-size:11px;color:#888;'>"
        "<strong>Owners:</strong> CTO / Interim CTO + CISO<br>"
        "<strong>Investment:</strong> Low (assessment phase)"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

with phase_cols[1]:
    st.markdown(
        "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-top:4px solid #E8853D;border-radius:8px;padding:16px;min-height:340px;'>"
        "<div style='font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;'>PHASE 2</div>"
        "<div style='font-size:18px;font-weight:700;color:#E8853D;margin:4px 0 4px 0;'>Remediate</div>"
        "<div style='font-size:12px;color:#888;margin-bottom:12px;'>Days 30 — 60 | Fix & Build</div>"
        "<div style='font-size:13px;color:#2C3E50;line-height:1.8;'>"
        + ("<div>• CI/CD pipeline implementation</div>" if _devops_low else "")
        + ("<div>• Critical tech debt sprint</div>" if _debt_low else "")
        + ("<div>• Architecture modernization kickoff</div>" if _arch_low else "")
        + ("<div>• Data governance framework setup</div>" if _data_low else "")
        + ("<div>• Security hardening program</div>" if _sec_low else "")
        + "<div>• Engineering hiring plan execution</div>"
        + "<div>• Development process standardization</div>"
        + ("<div>• Performance optimization sprint</div>" if _scale_low else "")
        + "</div>"
        "<div style='margin-top:12px;padding-top:8px;border-top:1px solid #F0F0F0;font-size:11px;color:#888;'>"
        "<strong>Owners:</strong> CTO + VP Engineering<br>"
        "<strong>Investment:</strong> Medium (execution phase)"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

with phase_cols[2]:
    st.markdown(
        "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-top:4px solid #2E8B57;border-radius:8px;padding:16px;min-height:340px;'>"
        "<div style='font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;'>PHASE 3</div>"
        "<div style='font-size:18px;font-weight:700;color:#2E8B57;margin:4px 0 4px 0;'>Accelerate</div>"
        "<div style='font-size:12px;color:#888;margin-bottom:12px;'>Days 60 — 100 | Scale & Optimize</div>"
        "<div style='font-size:13px;color:#2C3E50;line-height:1.8;'>"
        + ("<div>• API-first strategy rollout</div>" if _api_low else "")
        + ("<div>• AI/ML integration roadmap</div>" if _ai_low else "")
        + ("<div>• Scalability architecture deployment</div>" if _scale_low else "")
        + ("<div>• R&D efficiency optimization</div>" if _rnd_low else "")
        + "<div>• Platform economics enablement</div>"
        + "<div>• Technology-driven revenue initiatives</div>"
        + "<div>• Board-ready tech KPI dashboard</div>"
        + "</div>"
        "<div style='margin-top:12px;padding-top:8px;border-top:1px solid #F0F0F0;font-size:11px;color:#888;'>"
        "<strong>Owners:</strong> CTO + CPO + Board<br>"
        "<strong>Investment:</strong> High (transformation phase)"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

st.markdown("")

# ── 6D: VALUE CREATION MATRIX ────────────────────────────────────
st.markdown("### \U0001f4a1 Value Creation Opportunity Matrix")
st.markdown("<div style='font-size:13px;color:#888;margin-bottom:12px;'>Prioritized by impact and implementation effort</div>", unsafe_allow_html=True)

vc_left, vc_right = st.columns(2)

with vc_left:
    # Quick Wins (High Impact, Low Effort)
    qw_items = ""
    if _devops_low:
        qw_items += "<div style='padding:6px 0;border-bottom:1px solid #F5F5F5;'>⚡ CI/CD pipeline automation <span style='float:right;font-size:11px;color:#2E8B57;'>+15% velocity</span></div>"
    if _sec_low:
        qw_items += "<div style='padding:6px 0;border-bottom:1px solid #F5F5F5;'>⚡ Security audit + pen test <span style='float:right;font-size:11px;color:#2E8B57;'>Risk mitigation</span></div>"
    if _debt_low:
        qw_items += "<div style='padding:6px 0;border-bottom:1px solid #F5F5F5;'>⚡ Tech debt inventory <span style='float:right;font-size:11px;color:#2E8B57;'>Visibility</span></div>"
    if _data_low:
        qw_items += "<div style='padding:6px 0;border-bottom:1px solid #F5F5F5;'>⚡ Data governance framework <span style='float:right;font-size:11px;color:#2E8B57;'>Compliance</span></div>"
    if not qw_items:
        qw_items = "<div style='padding:6px 0;color:#2E8B57;'>\\u2705 No critical quick wins needed — strong baseline</div>"

    st.markdown(
        "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-radius:8px;padding:16px;'>"
        "<div style='display:flex;align-items:center;margin-bottom:10px;'>"
        "<span style='background:#E8F5E9;color:#2E8B57;padding:3px 8px;border-radius:4px;font-size:11px;font-weight:700;margin-right:8px;'>QUICK WINS</span>"
        "<span style='font-size:12px;color:#888;'>High Impact / Low Effort</span>"
        "</div>"
        "<div style='font-size:13px;'>" + qw_items + "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

with vc_right:
    # Strategic Initiatives (High Impact, High Effort)
    si_items = ""
    if _arch_low:
        si_items += "<div style='padding:6px 0;border-bottom:1px solid #F5F5F5;'>Cloud-native architecture migration <span style='float:right;font-size:11px;color:#1B3A5C;'>6-12 months</span></div>"
    if _api_low:
        si_items += "<div style='padding:6px 0;border-bottom:1px solid #F5F5F5;'>API-first platform strategy <span style='float:right;font-size:11px;color:#1B3A5C;'>3-6 months</span></div>"
    if _ai_low:
        si_items += "<div style='padding:6px 0;border-bottom:1px solid #F5F5F5;'>AI/ML integration program <span style='float:right;font-size:11px;color:#1B3A5C;'>6-12 months</span></div>"
    if _scale_low:
        si_items += "<div style='padding:6px 0;border-bottom:1px solid #F5F5F5;'>Scalability re-architecture <span style='float:right;font-size:11px;color:#1B3A5C;'>3-9 months</span></div>"
    if not si_items:
        si_items = "<div style='padding:6px 0;color:#1B3A5C;'>\\U0001f4a1 Focus on AI acceleration and platform economics</div>"

    st.markdown(
        "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-radius:8px;padding:16px;'>"
        "<div style='display:flex;align-items:center;margin-bottom:10px;'>"
        "<span style='background:#E3F2FD;color:#1B3A5C;padding:3px 8px;border-radius:4px;font-size:11px;font-weight:700;margin-right:8px;'>STRATEGIC</span>"
        "<span style='font-size:12px;color:#888;'>High Impact / High Effort</span>"
        "</div>"
        "<div style='font-size:13px;'>" + si_items + "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

st.markdown("---")

# SECTION 7: PPT PROMPT GENERATOR
# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f4ca PowerPoint Prompt Generator",
    "Copy this prompt into ChatGPT or Claude to generate a full IC slide deck",
)

ppt_prompt = _generate_ppt_prompt(
    company=company_name,
    stage=deal_stage,
    thesis=investment_thesis,
    geography=geography,
    industry=industry,
    segment=segment,
    composite=composite,
    dim_scores=dim_scores,
    tech_scores=tech_scores,
    red_flags=red_flags + [f"Tech: {d} ({s:.1f})" for d, s in tech_scores.items() if s <= 2.0],
    green_flags=green_flags + [f"Tech: {d} ({s:.1f})" for d, s in tech_scores.items() if s >= 5.0],
)

with st.expander("\U0001f4cb View & Copy PPT Prompt", expanded=False):
    st.code(ppt_prompt, language="text")
    st.markdown(
        """<div style="background:#F0EBF8; border-left:4px solid #4A3D8F;
                        padding:12px 16px; border-radius:4px; margin-top:8px;">
            <strong>\U0001f4a1 How to use:</strong> Copy the prompt above and paste it into
            ChatGPT (GPT-4) or Claude. The AI will generate a complete IC-ready slide deck
            structure with professional content for each slide. You can then paste the content
            into your PowerPoint template.
        </div>""",
        unsafe_allow_html=True,
    )

st.markdown("---")

# ── Methodology & Disclaimer ────────────────────────────────────
with st.expander("\u2139\ufe0f Methodology & Disclaimer", expanded=False):
    st.markdown("""
**Singulier TECH Maturity Model (STMM)**

This IC briefing is auto-generated based on the STMM scoring framework:
- **6 Due Diligence Dimensions** scored 1-6 with industry/segment-specific weights
- **9 Tech/AI Sub-Drivers** aligned to the Well Architected Review (WAR) framework
- **Benchmarks** calibrated against PE portfolio company data across 8 geographies

**Scoring Scale:**
- 1-2: Critical / Distressed \u2014 Material risk to investment thesis
- 3: Developing \u2014 Below market, improvement needed
- 4: Established \u2014 At market, solid foundation
- 5-6: Advanced / Best-in-Class \u2014 Competitive advantage

**Disclaimer:** This assessment is based on simulated demo data. In production,
scores would be derived from actual technical due diligence findings, code audits,
infrastructure reviews, and management interviews. The STMM framework provides
structure and consistency to technology assessments but should be complemented
with qualitative judgment from experienced technology advisors.
    """)

# ── Footer ──────────────────────────────────────────────────────
render_footer()
