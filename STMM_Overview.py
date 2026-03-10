import streamlit as st
from config.palette import Colors

def _hex_to_rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return "rgba(" + str(r) + "," + str(g) + "," + str(b) + "," + str(alpha) + ")"

def main():
    st.set_page_config(
        page_title="STMM Overview",
        page_icon="\U0001f9e0",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ── Custom CSS ───────────────────────────────────────────────
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }
    .hero-container {
        background: linear-gradient(135deg, #1B1F3B 0%, #2D1B4E 40%, #4A3D8F 100%);
        border-radius: 16px;
        padding: 60px 48px;
        margin-bottom: 32px;
        position: relative;
        overflow: hidden;
    }
    .hero-container::before {
        content: \'\';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 500px;
        height: 500px;
        border-radius: 50%;
        background: rgba(102, 205, 170, 0.08);
    }
    .hero-container::after {
        content: \'\';
        position: absolute;
        bottom: -30%;
        left: -10%;
        width: 400px;
        height: 400px;
        border-radius: 50%;
        background: rgba(74, 61, 143, 0.15);
    }
    .hero-title {
        font-size: 42px;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -1px;
        margin-bottom: 8px;
        position: relative;
        z-index: 1;
    }
    .hero-subtitle {
        font-size: 18px;
        font-weight: 400;
        color: rgba(255,255,255,0.7);
        margin-bottom: 24px;
        position: relative;
        z-index: 1;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255,255,255,0.12);
        border: 1px solid rgba(255,255,255,0.2);
        color: #66CDAA;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 20px;
        position: relative;
        z-index: 1;
    }
    .hero-stats {
        display: flex;
        gap: 32px;
        margin-top: 32px;
        position: relative;
        z-index: 1;
    }
    .hero-stat {
        text-align: center;
    }
    .hero-stat-num {
        font-size: 28px;
        font-weight: 800;
        color: #66CDAA;
    }
    .hero-stat-label {
        font-size: 11px;
        color: rgba(255,255,255,0.5);
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .feature-card {
        background: #FFFFFF;
        border: 1px solid #E8E8E8;
        border-radius: 12px;
        padding: 24px;
        height: 100%;
        transition: all 0.2s;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .feature-card:hover {
        border-color: #4A3D8F;
        box-shadow: 0 4px 12px rgba(74,61,143,0.1);
    }
    .feature-icon {
        font-size: 28px;
        margin-bottom: 12px;
    }
    .feature-title {
        font-size: 15px;
        font-weight: 700;
        color: #1B1F3B;
        margin-bottom: 6px;
    }
    .feature-desc {
        font-size: 12px;
        color: #666;
        line-height: 1.6;
    }
    .feature-tag {
        display: inline-block;
        background: rgba(74,61,143,0.08);
        color: #4A3D8F;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 10px;
        font-weight: 600;
        margin-top: 8px;
    }
    .pillar-card {
        background: #FFFFFF;
        border: 1px solid #E8E8E8;
        border-radius: 10px;
        padding: 16px;
        text-align: center;
        min-height: 120px;
    }
    .demo-banner {
        background: linear-gradient(90deg, #FFF3E0 0%, #FFE0B2 100%);
        border: 1px solid #FFB74D;
        border-radius: 10px;
        padding: 16px 24px;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .ai-glow {
        background: linear-gradient(135deg, rgba(74,61,143,0.05) 0%, rgba(102,205,170,0.05) 100%);
        border: 1px solid rgba(74,61,143,0.1);
        border-radius: 12px;
        padding: 24px;
    }
    </style>
    """, unsafe_allow_html=True)

    # ── Demo Banner ──────────────────────────────────────────────
    st.markdown(
        "<div class=\'demo-banner\'>"
        "<span style=\'font-size:24px;\'>\U0001f6a7</span>"
        "<div>"
        "<div style=\'font-size:13px;font-weight:700;color:#E65100;\'>DEMO VERSION \u2014 v1.0 Beta</div>"
        "<div style=\'font-size:12px;color:#BF360C;\'>This is a demonstration build for validation purposes. "
        "Scoring profiles use simulated data. Production deployment requires real DD data integration.</div>"
        "</div></div>",
        unsafe_allow_html=True,
    )

    # ── Hero Section ─────────────────────────────────────────────
    st.markdown(
        "<div class=\'hero-container\'>"
        "<div class=\'hero-badge\'>\U0001f9e0 AI-Powered Technology Due Diligence</div>"
        "<div class=\'hero-title\'>Singulier TECH<br>Maturity Model</div>"
        "<div class=\'hero-subtitle\'>The institutional-grade framework for PE technology assessment.<br>"
        "6 dimensions \u00b7 9 WAR sub-drivers \u00b7 176+ benchmarks \u00b7 8 geographies.</div>"
        "<div class=\'hero-stats\'>"
        "<div class=\'hero-stat\'><div class=\'hero-stat-num\'>6</div><div class=\'hero-stat-label\'>DD Dimensions</div></div>"
        "<div class=\'hero-stat\'><div class=\'hero-stat-num\'>9</div><div class=\'hero-stat-label\'>WAR Sub-Drivers</div></div>"
        "<div class=\'hero-stat\'><div class=\'hero-stat-num\'>3K+</div><div class=\'hero-stat-label\'>Benchmarks</div></div>"
        "<div class=\'hero-stat\'><div class=\'hero-stat-num\'>15</div><div class=\'hero-stat-label\'>Weight Combos</div></div>"
        "<div class=\'hero-stat\'><div class=\'hero-stat-num\'>8</div><div class=\'hero-stat-label\'>Geographies</div></div>"
        "<div class=\'hero-stat\'><div class=\'hero-stat-num\'>176+</div><div class=\'hero-stat-label\'>Sources</div></div>"
        "</div></div>",
        unsafe_allow_html=True,
    )

    # ── Value Proposition ────────────────────────────────────────
    st.markdown("")
    vp_cols = st.columns(3)

    with vp_cols[0]:
        st.markdown(
            "<div class=\'ai-glow\'>"
            "<div style=\'font-size:24px;margin-bottom:8px;\'>\U0001f916</div>"
            "<div style=\'font-size:16px;font-weight:700;color:#1B1F3B;margin-bottom:6px;\'>AI-Augmented Scoring</div>"
            "<div style=\'font-size:13px;color:#555;line-height:1.6;\'>Automated IC briefing generation, "
            "PPT prompt engineering, and intelligent scoring recommendations powered by structured AI workflows.</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with vp_cols[1]:
        st.markdown(
            "<div class=\'ai-glow\'>"
            "<div style=\'font-size:24px;margin-bottom:8px;\'>\U0001f3af</div>"
            "<div style=\'font-size:16px;font-weight:700;color:#1B1F3B;margin-bottom:6px;\'>Context-Aware Benchmarking</div>"
            "<div style=\'font-size:13px;color:#555;line-height:1.6;\'>Industry \u00d7 segment specific weights "
            "across 15 combinations. A SaaS Enterprise platform is scored differently from a Consumer Retail app.</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with vp_cols[2]:
        st.markdown(
            "<div class=\'ai-glow\'>"
            "<div style=\'font-size:24px;margin-bottom:8px;\'>\U0001f4cb</div>"
            "<div style=\'font-size:16px;font-weight:700;color:#1B1F3B;margin-bottom:6px;\'>IC-Ready Output</div>"
            "<div style=\'font-size:13px;color:#555;line-height:1.6;\'>From raw DD data to Investment Committee "
            "memo in minutes. Structured verdicts, deal conditions, 100-day plans, and value creation roadmaps.</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Feature Navigation ───────────────────────────────────────
    st.markdown(
        "<div style=\'text-align:center;margin-bottom:24px;\'>"
        "<div style=\'font-size:11px;color:#888;text-transform:uppercase;letter-spacing:2px;\'>PLATFORM MODULES</div>"
        "<div style=\'font-size:24px;font-weight:800;color:#1B1F3B;\'>Explore the STMM Platform</div>"
        "<div style=\'font-size:14px;color:#666;\'>Select a page from the sidebar or explore below</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    features = [
        ("\U0001f4ca", "Executive Dashboard", "High-level KPIs, radar charts, and score profiles for quick IC consumption.", "Page 1", "#1B3A5C"),
        ("\U0001f9e0", "Tech/AI Deep Dive", "9 WAR sub-drivers across 6 pillars + 3 PE Expert Lenses.", "Page 2", "#4A3D8F"),
        ("\U0001f50d", "Cross Comparison", "Heatmap analysis across 8 geographies, 5 industries, 3 segments.", "Page 3", "#2E7D6B"),
        ("\U0001f4cb", "IC Briefing", "Auto-generated IC memo with verdict, conditions, and 100-day plan.", "Page 4", "#8B5E3C"),
        ("\U0001f3af", "Scoring Detail", "Full assessor workbench with criteria, DD questions, and evidence checklists.", "Page 5", "#B85C3A"),
        ("\U0001f4d6", "Benchmark Reference", "Browse 3,000+ benchmark data points with advanced filtering.", "Page 6", "#6B8E6B"),
    ]

    f_row1 = st.columns(3)
    f_row2 = st.columns(3)
    all_fcols = list(f_row1) + list(f_row2)

    for idx, (icon, title, desc, tag, color) in enumerate(features):
        with all_fcols[idx]:
            st.markdown(
                "<div class=\'feature-card\'>"
                "<div class=\'feature-icon\'>" + icon + "</div>"
                "<div class=\'feature-title\'>" + title + "</div>"
                "<div class=\'feature-desc\'>" + desc + "</div>"
                "<div class=\'feature-tag\'>" + tag + " in sidebar \u2192</div>"
                "</div>",
                unsafe_allow_html=True,
            )

    st.markdown("---")

    # ── WAR Framework Overview ───────────────────────────────────
    st.markdown(
        "<div style=\'text-align:center;margin-bottom:24px;\'>"
        "<div style=\'font-size:11px;color:#888;text-transform:uppercase;letter-spacing:2px;\'>METHODOLOGY</div>"
        "<div style=\'font-size:24px;font-weight:800;color:#1B1F3B;\'>Well Architected Review (WAR)</div>"
        "<div style=\'font-size:14px;color:#666;\'>Adapted from AWS Well-Architected Framework for PE technology due diligence</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    pillars = [
        ("\u2699\ufe0f", "Operational\nExcellence", "#1B3A5C", "DevOps / DORA"),
        ("\U0001f6e1\ufe0f", "Security", "#C0392B", "Security Posture"),
        ("\U0001f3d7\ufe0f", "Reliability", "#4A3D8F", "Architecture"),
        ("\u26a1", "Performance\nEfficiency", "#2E7D6B", "Scalability"),
        ("\U0001f4b0", "Cost\nOptimization", "#6B8E6B", "R&D Efficiency"),
        ("\U0001f331", "Sustainability", "#8B5E3C", "Tech Debt"),
    ]

    p_cols = st.columns(6)
    for idx, (icon, name, color, driver) in enumerate(pillars):
        with p_cols[idx]:
            st.markdown(
                "<div class=\'pillar-card\' style=\'border-top:3px solid " + color + ";\'>"
                "<div style=\'font-size:24px;\'>" + icon + "</div>"
                "<div style=\'font-size:12px;font-weight:700;color:" + color + ";margin:6px 0;white-space:pre-line;\'>" + name + "</div>"
                "<div style=\'font-size:10px;color:#888;\'>" + driver + "</div>"
                "</div>",
                unsafe_allow_html=True,
            )

    # Expert Lenses
    st.markdown("")
    lens_cols = st.columns([1, 3, 1])
    with lens_cols[1]:
        st.markdown(
            "<div style=\'display:flex;gap:16px;justify-content:center;flex-wrap:wrap;\'>"
            "<div style=\'background:#F0EBF8;border-radius:8px;padding:10px 20px;text-align:center;\'>"
            "<span style=\'font-size:18px;\'>\U0001f4be</span> "
            "<span style=\'font-size:12px;font-weight:600;color:#4A3D8F;\'>Data Lens</span></div>"
            "<div style=\'background:#F0EBF8;border-radius:8px;padding:10px 20px;text-align:center;\'>"
            "<span style=\'font-size:18px;\'>\U0001f916</span> "
            "<span style=\'font-size:12px;font-weight:600;color:#4A3D8F;\'>AI/ML Lens</span></div>"
            "<div style=\'background:#F0EBF8;border-radius:8px;padding:10px 20px;text-align:center;\'>"
            "<span style=\'font-size:18px;\'>\U0001f310</span> "
            "<span style=\'font-size:12px;font-weight:600;color:#4A3D8F;\'>Platform Lens</span></div>"
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Powered By / Branding ────────────────────────────────────
    st.markdown(
        "<div style=\'text-align:center;padding:32px 0;\'>"
        "<div style=\'font-size:11px;color:#888;text-transform:uppercase;letter-spacing:2px;margin-bottom:8px;\'>POWERED BY</div>"
        "<div style=\'font-size:32px;font-weight:900;background:linear-gradient(135deg,#4A3D8F,#66CDAA);-webkit-background-clip:text;-webkit-text-fill-color:transparent;\'>Singulier</div>"
        "<div style=\'font-size:13px;color:#888;margin-top:4px;\'>Technology Advisory \u00b7 PE Value Creation \u00b7 Digital Transformation</div>"
        "<div style=\'margin-top:16px;display:flex;gap:24px;justify-content:center;font-size:11px;color:#AAA;\'>"
        "<span>\U0001f4a1 AI-Augmented</span>"
        "<span>\U0001f512 Enterprise-Grade</span>"
        "<span>\U0001f30d Multi-Geography</span>"
        "<span>\U0001f3af PE-Specialized</span>"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    # ── Logo / Brand Suggestion ──────────────────────────────────
    st.markdown(
        "<div style=\'background:#F7F8FA;border-radius:12px;padding:24px;margin-top:16px;text-align:center;\'>"
        "<div style=\'font-size:13px;font-weight:600;color:#4A3D8F;margin-bottom:8px;\'>\U0001f3a8 Brand & Logo</div>"
        "<div style=\'font-size:12px;color:#888;line-height:1.7;max-width:600px;margin:0 auto;\'>"
        "To generate a professional logo and brand visuals, paste this prompt into "
        "<strong>Midjourney, DALL-E, or Ideogram</strong>:<br><br>"
        "<code style=\'background:#FFFFFF;padding:8px 12px;border-radius:6px;display:block;text-align:left;font-size:11px;color:#2C3E50;line-height:1.6;\'>"
        "Minimalist professional logo for \"Singulier\" - a technology advisory firm specializing in "
        "Private Equity due diligence. Abstract geometric mark combining a neural network node pattern "
        "with an upward arrow, symbolizing AI-powered growth assessment. Color palette: deep purple "
        "(#4A3D8F) and teal (#66CDAA) on white. Clean, modern, suitable for consulting presentations. "
        "No text in the logo mark. Enterprise SaaS aesthetic."
        "</code>"
        "</div></div>",
        unsafe_allow_html=True,
    )

    # ── Footer ───────────────────────────────────────────────────
    st.markdown(
        "<div style=\'text-align:center;padding:24px 0;margin-top:24px;border-top:1px solid #E8E8E8;\'>"
        "<div style=\'font-size:12px;color:#888;\'>STMM v1.0 Beta \u00b7 Singulier TECH Maturity Model \u00b7 "
        "\u00a9 2025 Singulier. All rights reserved.</div>"
        "<div style=\'font-size:11px;color:#AAA;margin-top:4px;\'>176+ Sources \u00b7 "
        "3,000 Benchmarks \u00b7 15 Weight Combinations \u00b7 8 Geographies</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    # ── Sidebar ──────────────────────────────────────────────────
    with st.sidebar:
        st.markdown(
            "<div style=\'text-align:center;padding:12px 0;\'>"
            "<div style=\'font-size:24px;font-weight:900;background:linear-gradient(135deg,#4A3D8F,#66CDAA);-webkit-background-clip:text;-webkit-text-fill-color:transparent;\'>STMM</div>"
            "<div style=\'font-size:10px;color:#888;letter-spacing:1px;\'>SINGULIER TECH MATURITY MODEL</div>"
            "<div style=\'font-size:9px;color:#AAA;margin-top:2px;\'>v1.0 Beta \u00b7 Demo</div>"
            "</div>",
            unsafe_allow_html=True,
        )

        st.markdown("---")

        st.markdown(
            "<div style=\'font-size:12px;color:#555;line-height:1.8;\'>"
            "\U0001f4ca 6 Dimensions \u00b7 9 Sub-drivers<br>"
            "\U0001f3af 1-5 Score Scale<br>"
            "\U0001f30d 8 Geographies<br>"
            "\U0001f4d6 176+ Sources"
            "</div>",
            unsafe_allow_html=True,
        )

        st.markdown("---")

        st.markdown(
            "<div style=\'font-size:11px;font-weight:600;color:#4A3D8F;margin-bottom:6px;\'>WAR \u2014 6 Pillars</div>"
            "<div style=\'font-size:11px;color:#555;line-height:1.8;\'>"
            "\u2699\ufe0f Operational Excellence<br>"
            "\U0001f6e1\ufe0f Security<br>"
            "\U0001f3d7\ufe0f Reliability<br>"
            "\u26a1 Performance Efficiency<br>"
            "\U0001f4b0 Cost Optimization<br>"
            "\U0001f331 Sustainability"
            "</div>",
            unsafe_allow_html=True,
        )

        st.markdown("")

        st.markdown(
            "<div style=\'font-size:11px;font-weight:600;color:#4A3D8F;margin-bottom:6px;\'>\U0001f50d Expert Lenses</div>"
            "<div style=\'font-size:11px;color:#555;line-height:1.8;\'>"
            "\U0001f4be Data \u00b7 \U0001f916 AI/ML \u00b7 \U0001f310 Platform"
            "</div>",
            unsafe_allow_html=True,
        )


main()
