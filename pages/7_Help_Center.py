import streamlit as st

from config.palette import Colors, SCORE_COLORS
from config.weights import DIMENSION_WEIGHTS, TECH_DD_WEIGHTS
from engine.comparator import DIMENSIONS, TECH_DD_DRIVERS, GEOGRAPHIES, INDUSTRIES, SEGMENTS
from visuals.components import render_page_header, render_section_header, render_footer

def _hex_to_rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return "rgba(" + str(r) + "," + str(g) + "," + str(b) + "," + str(alpha) + ")"

st.set_page_config(page_title="STMM - Help Center", page_icon="\u2753", layout="wide")

render_page_header(
    "\u2753 Help Center",
    "Methodology, glossary, FAQ, and user guide for the Singulier TECH Maturity Model",
)

tab_method, tab_war, tab_glossary, tab_faq, tab_guide = st.tabs([
    "\U0001f4d6 Methodology",
    "\U0001f3d7\ufe0f WAR Framework",
    "\U0001f4da Glossary",
    "\u2753 FAQ",
    "\U0001f6e0\ufe0f User Guide",
])

with tab_method:
    render_section_header("\U0001f4d6 STMM Methodology", "How the Singulier TECH Maturity Model works")

    st.markdown("""
### Overview

The **Singulier TECH Maturity Model (STMM)** is a structured technology due diligence scoring framework
designed for Private Equity investment professionals. It provides a consistent, repeatable methodology
for assessing technology maturity across portfolio companies and acquisition targets.

### Scoring Scale

| Score | Rating | Description | Percentile |
|:---:|---|---|:---:|
| **1** | Distressed | Critical deficiency. Material risk. | Below P10 |
| **2** | Below Market | Below standard. Requires investment. | P10 - P25 |
| **3** | Market Standard | At market. Room for improvement. | P25 - P50 |
| **4** | Above Market | Above market. Competitive advantage. | P50 - P75 |
| **5** | Best in Class | Industry-leading. Strong differentiator. | P75 - P90+ |

### Composite Calculation

Composite = SUM(Score_i x Weight_i) for each dimension or sub-driver.
Weights are specific to industry x segment (15 combinations, all sum to 1.00).

### IC Verdict Mapping

| Composite | Verdict |
|:---:|---|
| 4.0 - 5.0 | STRONG GO |
| 3.0 - 3.9 | GO WITH CONDITIONS |
| 2.0 - 2.9 | CONDITIONAL |
| < 2.0 | CAUTION / NO-GO |

### Data Sources

176+ sources including DORA State of DevOps, AWS Well-Architected Framework,
Bessemer Cloud Index, Thoughtworks Technology Radar, ISO 27001, SOC 2, NIST CSF,
Gartner, Forrester, and anonymized PE portfolio company data.
    """)


with tab_war:
    render_section_header("\U0001f3d7\ufe0f WAR Framework", "AWS Well-Architected Review adapted for PE")

    st.markdown("""
### 6 WAR Pillars + 3 PE Expert Lenses

| # | Pillar | Sub-Driver | Focus |
|:---:|---|---|---|
| 1 | Operational Excellence | DevOps / DORA Maturity | CI/CD, deploy frequency, MTTR |
| 2 | Security | Security Posture | AppSec, IAM, compliance certs |
| 3 | Reliability | Architecture Maturity | Modularity, DR, fault tolerance |
| 4 | Performance Efficiency | Scalability & Performance | Load capacity, latency, auto-scaling |
| 5 | Cost Optimization | R&D Efficiency | Velocity, cloud cost, build vs run |
| 6 | Sustainability | Tech Debt Ratio | Code quality, dependencies, coverage |

### PE Expert Lenses

| Lens | Sub-Driver | Focus |
|---|---|---|
| Data Lens | Data Architecture | Data platform, pipelines, governance |
| AI/ML Lens | AI Integration Level | Models in prod, MLOps, GenAI strategy |
| Platform Lens | API Economy Readiness | API catalog, ecosystem, monetization |
    """)

with tab_glossary:
    render_section_header("\U0001f4da Glossary", "Key terms used in STMM")

    glossary = [
        ("STMM", "Singulier TECH Maturity Model. Structured scoring framework for PE tech DD."),
        ("WAR", "Well Architected Review. Adapted from AWS for PE technology assessment."),
        ("Composite Score", "Weighted average of dimension or sub-driver scores (1.0 to 5.0)."),
        ("Dimension", "One of 6 high-level assessment categories."),
        ("Sub-Driver", "One of 9 technology-specific WAR metrics."),
        ("Pillar", "One of 6 core WAR assessment areas."),
        ("Expert Lens", "One of 3 PE-specific assessment layers (Data, AI/ML, Platform)."),
        ("P25/P50/P75/P90", "Percentile benchmarks from PE portfolio data."),
        ("DORA Metrics", "Deploy Frequency, Lead Time, MTTR, Change Failure Rate."),
        ("MTTR", "Mean Time to Recovery from production incidents."),
        ("CI/CD", "Continuous Integration / Continuous Deployment pipelines."),
        ("Tech Debt", "Accumulated cost of shortcuts and deferred maintenance."),
        ("MLOps", "Practices for deploying and managing ML models in production."),
        ("GenAI", "Generative AI using foundation models like LLMs."),
        ("API-First", "Design approach enabling platform economics."),
        ("SPA", "Sale and Purchase Agreement in PE acquisitions."),
        ("IC", "Investment Committee. Approves or rejects PE deals."),
        ("DD", "Due Diligence. Investigation before acquisition."),
        ("100-Day Plan", "Post-close technology improvement plan."),
        ("RPO/RTO", "Recovery Point/Time Objectives for disaster recovery."),
        ("Zero Trust", "Security model requiring strict identity verification."),
        ("FinOps", "Financial Operations for cloud cost management."),
        ("SRE", "Site Reliability Engineering."),
        ("SOC 2", "Security audit standard for service providers."),
        ("NPS", "Net Promoter Score. Customer loyalty metric."),
        ("CAC", "Customer Acquisition Cost."),
        ("LTV", "Customer Lifetime Value."),
    ]

    search_g = st.text_input("Search glossary", "", placeholder="Type to filter...")
    if search_g:
        glossary = [(t, d) for t, d in glossary if search_g.lower() in t.lower() or search_g.lower() in d.lower()]

    for term, defn in sorted(glossary, key=lambda x: x[0]):
        st.markdown(
            "<div style=\'border-bottom:1px solid #F0F0F0;padding:8px 0;\'>"
            "<span style=\'font-weight:700;color:#4A3D8F;font-size:14px;\'>" + term + "</span>"
            "<span style=\'color:#555;font-size:13px;margin-left:12px;\'>" + defn + "</span>"
            "</div>",
            unsafe_allow_html=True,
        )


with tab_faq:
    render_section_header("\u2753 FAQ", "Common questions about STMM")

    faqs = [
        ("What is the STMM?",
         "A structured scoring framework for PE technology due diligence covering 6 dimensions and 9 sub-drivers."),
        ("How are scores calculated?",
         "Each area scored 1-5 based on evidence, then weighted by industry x segment to produce composites."),
        ("What does the IC verdict mean?",
         "Maps composite to: STRONG GO (4.0+), GO WITH CONDITIONS (3.0-3.9), CONDITIONAL (2.0-2.9), CAUTION (<2.0)."),
        ("How are benchmarks sourced?",
         "176+ sources including DORA, AWS WAR, Bessemer, and anonymized PE portfolio data across 8 geographies."),
        ("Can I customize weights?",
         "Yes. Industry Default or Equal Weights modes. Custom weights can be added for specific investment theses."),
        ("What is WAR?",
         "Well Architected Review adapted from AWS. 6 pillars + 3 PE Expert Lenses covering 9 sub-drivers."),
        ("Can I export the assessment?",
         "Yes. CSV, Excel (with summary sheet), and JSON exports available from the Scoring Detail page."),
        ("What is the PPT Prompt Generator?",
         "Generates a ChatGPT/Claude prompt to create a full IC slide deck from your assessment data."),
    ]

    for question, answer in faqs:
        with st.expander(question, expanded=False):
            st.markdown(answer)

with tab_guide:
    render_section_header("\U0001f6e0\ufe0f User Guide", "Step-by-step guide")

    st.markdown("""
### Workflow

1. **Set Context** - Select geography, industry, segment in sidebar
2. **Executive Dashboard** - Overview with KPIs and radar charts
3. **Tech/AI Deep Dive** - 9 WAR sub-drivers in detail
4. **Cross Comparison** - Benchmark across geos/industries/segments
5. **IC Briefing** - Generate IC memo with verdict and recommendations
6. **Scoring Detail** - Assessor workbench with criteria, questions, evidence
7. **Benchmark Reference** - Browse 3,000 benchmark data points

### Page Reference

| Page | Purpose |
|---|---|
| Executive Dashboard | KPIs, radar charts, profiles, flags |
| Tech/AI Deep Dive | 9 sub-drivers, WAR pillars |
| Cross Comparison | Heatmaps, geo/industry/segment comparison |
| IC Briefing | Verdict, conditions, 100-day plan, PPT prompt |
| Scoring Detail | Criteria, questions, evidence, notes, export |
| Benchmark Reference | 3,000 benchmarks, filters, cross-tabs |
| Help Center | Methodology, WAR, glossary, FAQ, guide |
    """)

render_footer()
