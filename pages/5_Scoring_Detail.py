import streamlit as st
import io
import csv
from datetime import datetime

from config.palette import Colors, SCORE_COLORS
from config.weights import DIMENSION_WEIGHTS, TECH_DD_WEIGHTS
from engine.scoring import (
    get_rating_band, generate_good_profile, generate_mixed_profile,
    generate_poor_profile, generate_tech_dd_profile,
    compute_composite_score, compute_tech_dd_scores, compute_tech_composite,
)
from engine.comparator import DIMENSIONS, TECH_DD_DRIVERS
from visuals.components import (
    render_page_header, render_section_header, render_sidebar_filters, render_footer,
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

# ══════════════════════════════════════════════════════════════════
# REFERENCE DATA: Standards, Evidence, Scoring Criteria
# ══════════════════════════════════════════════════════════════════

DIMENSION_REFERENCE = {
    "Operational / Delivery": {
        "standards": [
            ("ITIL 4", "https://www.axelos.com/certifications/itil-service-management"),
            ("ISO 20000", "https://www.iso.org/standard/70636.html"),
            ("CMMI", "https://cmmiinstitute.com/"),
        ],
        "description": "Measures the maturity of IT operations, service delivery, incident management, and change management processes.",
        "evidence": [
            "SLA/SLO documentation and compliance reports",
            "Incident log with MTTR / MTTD metrics (last 12 months)",
            "Change management process documentation",
            "On-call rotation and escalation procedures",
            "Capacity planning and demand forecasting docs",
            "Disaster recovery plan and last DR test results",
        ],
        "scoring_criteria": {
            1: "No formal processes. Ad-hoc operations. Frequent unplanned outages.",
            2: "Basic processes exist but inconsistently followed. Manual operations dominate.",
            3: "Documented processes in place. Some automation. SLAs defined but not always met.",
            4: "Mature processes with consistent execution. Good automation. SLAs mostly met.",
            5: "Best-in-class operations. Full automation. Proactive monitoring. 99.9%+ uptime.",
        },
    },
    "Financial / GTM": {
        "standards": [
            ("SaaS Metrics (Bessemer)", "https://www.bvp.com/atlas/10-laws-of-cloud"),
            ("IFRS 15 Revenue Recognition", "https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/"),
            ("OpenView SaaS Benchmarks", "https://openviewpartners.com/blog/saas-benchmarks/"),
        ],
        "description": "Assesses financial health of the technology function including R&D spend efficiency, unit economics, and go-to-market technology enablement.",
        "evidence": [
            "R&D spend as % of revenue (3-year trend)",
            "Engineering cost per feature/story point",
            "Customer Acquisition Cost (CAC) and payback period",
            "Revenue per engineer metric",
            "Technology budget breakdown (run vs. build vs. innovate)",
            "GTM tech stack inventory (CRM, marketing automation, analytics)",
        ],
        "scoring_criteria": {
            1: "R&D spend untracked. No unit economics. GTM tech fragmented.",
            2: "Basic financial tracking. High CAC. Manual GTM processes.",
            3: "R&D spend tracked. Reasonable unit economics. Standard GTM stack.",
            4: "Efficient R&D allocation. Good unit economics. Integrated GTM platform.",
            5: "Best-in-class R&D efficiency. Strong unit economics. AI-enhanced GTM.",
        },
    },
    "Customer / Market": {
        "standards": [
            ("NPS Methodology (Bain)", "https://www.netpromotersystem.com/"),
            ("ISO 9001 Quality Management", "https://www.iso.org/iso-9001-quality-management.html"),
            ("CSAT / CES Frameworks", "https://www.qualtrics.com/experience-management/customer/customer-effort-score/"),
        ],
        "description": "Evaluates technology-enabled customer experience, market positioning, product-market fit indicators, and customer success infrastructure.",
        "evidence": [
            "NPS / CSAT scores (quarterly trend, last 8 quarters)",
            "Churn and retention metrics by cohort",
            "Customer health scoring methodology",
            "Product usage analytics and engagement metrics",
            "Customer support ticket volume and resolution times",
            "Voice of Customer (VoC) program documentation",
        ],
        "scoring_criteria": {
            1: "No customer metrics tracked. High churn. No feedback loops.",
            2: "Basic NPS/CSAT tracked. Reactive support. Limited analytics.",
            3: "Regular customer metrics. Proactive support. Standard analytics.",
            4: "Comprehensive customer health scoring. Low churn. Predictive analytics.",
            5: "Best-in-class customer experience. AI-driven insights. Industry-leading NPS.",
        },
    },
    "Product / Tech / AI": {
        "standards": [
            ("AWS Well-Architected Framework", "https://aws.amazon.com/architecture/well-architected/"),
            ("TOGAF", "https://www.opengroup.org/togaf"),
            ("Thoughtworks Technology Radar", "https://www.thoughtworks.com/radar"),
            ("DORA State of DevOps", "https://dora.dev/"),
        ],
        "description": "Core technology assessment covering architecture, development practices, AI/ML integration, and technical debt management.",
        "evidence": [
            "Architecture diagrams (current state and target state)",
            "Tech stack inventory with version currency",
            "DORA metrics: deployment frequency, lead time, MTTR, change failure rate",
            "Code quality reports (SonarQube, CodeClimate or equivalent)",
            "Tech debt register with prioritization",
            "AI/ML model inventory and MLOps maturity assessment",
            "API documentation and integration architecture",
        ],
        "scoring_criteria": {
            1: "Legacy monolith. No CI/CD. Critical tech debt. No AI capabilities.",
            2: "Partial modernization. Basic CI/CD. High tech debt. AI exploration only.",
            3: "Mixed architecture. Standard CI/CD. Managed tech debt. Some AI features.",
            4: "Modern architecture. Mature DevOps. Controlled debt. AI integrated in product.",
            5: "Cloud-native. Elite DevOps (DORA). Minimal debt. AI-first product strategy.",
        },
    },
    "Compliance / Regulatory": {
        "standards": [
            ("ISO 27001", "https://www.iso.org/isoiec-27001-information-security.html"),
            ("SOC 2 Type II", "https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2"),
            ("GDPR", "https://gdpr.eu/"),
            ("HIPAA", "https://www.hhs.gov/hipaa/index.html"),
            ("PCI DSS", "https://www.pcisecuritystandards.org/"),
        ],
        "description": "Assesses regulatory compliance posture, data governance, privacy controls, and audit readiness.",
        "evidence": [
            "ISO 27001 / SOC 2 certificates (current validity)",
            "Last external audit report and findings",
            "GDPR/CCPA compliance documentation",
            "Data Processing Agreements (DPAs) with sub-processors",
            "Privacy Impact Assessments (PIAs)",
            "Penetration test reports (last 12 months)",
            "Regulatory correspondence and any open issues",
        ],
        "scoring_criteria": {
            1: "No compliance certifications. No privacy controls. Regulatory exposure.",
            2: "Basic compliance awareness. Some controls. Certifications in progress.",
            3: "Key certifications obtained. Standard controls. Regular audits.",
            4: "Comprehensive compliance program. Strong controls. Clean audit history.",
            5: "Best-in-class compliance. Automated controls. Proactive regulatory engagement.",
        },
    },
    "ESG / Exit Readiness": {
        "standards": [
            ("GRI Standards", "https://www.globalreporting.org/standards/"),
            ("SASB Standards", "https://www.sasb.org/standards/"),
            ("UN SDGs", "https://sdgs.un.org/goals"),
            ("EcoVadis", "https://ecovadis.com/"),
        ],
        "description": "Evaluates ESG technology practices, green IT initiatives, and technology readiness for exit (IPO/trade sale).",
        "evidence": [
            "ESG report or sustainability metrics",
            "Carbon footprint of technology infrastructure",
            "Green cloud / energy efficiency initiatives",
            "Technology scalability assessment for 3-5x growth",
            "IP register and patent portfolio",
            "Technology vendor lock-in risk assessment",
            "Data room readiness for technology DD",
        ],
        "scoring_criteria": {
            1: "No ESG awareness. Not exit-ready. Major technology dependencies.",
            2: "Basic ESG tracking. Limited exit readiness. Some vendor lock-in.",
            3: "ESG metrics tracked. Moderate exit readiness. Manageable dependencies.",
            4: "Strong ESG program. Good exit readiness. Clean technology stack.",
            5: "ESG leader. Fully exit-ready. Platform-independent. Strong IP portfolio.",
        },
    },
}


# ══════════════════════════════════════════════════════════════════
# DD INTERVIEW QUESTIONS BY DIMENSION
# ══════════════════════════════════════════════════════════════════

DIMENSION_QUESTIONS = {
    "Operational / Delivery": [
        {"q": "Walk me through a typical production incident from detection to resolution. What is your average MTTR?", "who": "VP Engineering / SRE Lead", "phase": "Technical DD"},
        {"q": "How do you manage change requests? What is your change failure rate over the last 6 months?", "who": "VP Engineering", "phase": "Technical DD"},
        {"q": "Describe your SLA framework. What uptime do you guarantee and what has been your actual performance?", "who": "CTO / VP Engineering", "phase": "Technical DD"},
        {"q": "What does your on-call rotation look like? How many P1/P2 incidents occurred in the last quarter?", "who": "SRE Lead / Engineering Manager", "phase": "Technical DD"},
        {"q": "How do you handle capacity planning? When was the last time you hit capacity limits?", "who": "VP Engineering / Infrastructure Lead", "phase": "Technical DD"},
        {"q": "What is your disaster recovery strategy? When was the last DR test and what was the outcome?", "who": "CTO / Infrastructure Lead", "phase": "Technical DD"},
        {"q": "How do you prioritize operational work vs feature development? What percentage of engineering time goes to ops?", "who": "CTO / VP Engineering", "phase": "Technical DD"},
    ],
    "Financial / GTM": [
        {"q": "What is your R&D spend as a percentage of revenue? How has this trended over the last 3 years?", "who": "CFO / CTO", "phase": "Financial DD"},
        {"q": "Can you break down your technology budget into run, build, and innovate categories?", "who": "CFO / CTO", "phase": "Financial DD"},
        {"q": "What is your engineering cost per feature or story point? How do you measure engineering ROI?", "who": "VP Engineering / CFO", "phase": "Financial DD"},
        {"q": "Describe your GTM tech stack. How integrated are your CRM, marketing automation, and analytics tools?", "who": "CRO / VP Marketing / CTO", "phase": "Commercial DD"},
        {"q": "What is your Customer Acquisition Cost and how does technology contribute to reducing it?", "who": "CFO / CRO", "phase": "Commercial DD"},
        {"q": "How do you track revenue per engineer? What is the trend?", "who": "CFO / CTO", "phase": "Financial DD"},
        {"q": "What are your top 3 technology investments planned for the next 12 months and their expected ROI?", "who": "CTO / CFO", "phase": "Strategy DD"},
    ],
    "Customer / Market": [
        {"q": "What is your current NPS score and how has it trended quarterly over the last 2 years?", "who": "VP Customer Success / CPO", "phase": "Commercial DD"},
        {"q": "Walk me through your customer health scoring methodology. What signals trigger intervention?", "who": "VP Customer Success", "phase": "Commercial DD"},
        {"q": "What is your gross and net revenue retention? How do you segment churn analysis?", "who": "VP Customer Success / CFO", "phase": "Commercial DD"},
        {"q": "How do you capture and act on Voice of Customer data? Give me an example of a product change driven by customer feedback.", "who": "CPO / VP Customer Success", "phase": "Product DD"},
        {"q": "What product analytics tools do you use? What are your key engagement metrics?", "who": "CPO / Head of Product Analytics", "phase": "Product DD"},
        {"q": "How do you measure product-market fit? What does your competitive win/loss analysis show?", "who": "CPO / CRO", "phase": "Strategy DD"},
        {"q": "Describe your customer support technology stack. What is your average ticket resolution time?", "who": "VP Customer Success / VP Engineering", "phase": "Commercial DD"},
    ],
    "Product / Tech / AI": [
        {"q": "Show me your current architecture diagram. What are the main components and how do they interact?", "who": "CTO / Chief Architect", "phase": "Technical DD"},
        {"q": "What are your DORA metrics? Deployment frequency, lead time, MTTR, change failure rate?", "who": "VP Engineering / DevOps Lead", "phase": "Technical DD"},
        {"q": "What is on your tech debt register? How do you prioritize and allocate time for debt reduction?", "who": "CTO / VP Engineering", "phase": "Technical DD"},
        {"q": "Describe your AI/ML capabilities. What models are in production and what business impact do they drive?", "who": "CTO / Head of Data Science", "phase": "Technical DD"},
        {"q": "What is your code quality score (SonarQube or equivalent)? What is your test coverage percentage?", "who": "VP Engineering / QA Lead", "phase": "Technical DD"},
        {"q": "How current is your technology stack? Are there any end-of-life frameworks or dependencies?", "who": "CTO / Chief Architect", "phase": "Technical DD"},
        {"q": "What is your target architecture? What is the gap between current and target state?", "who": "CTO / Chief Architect", "phase": "Strategy DD"},
    ],
    "Compliance / Regulatory": [
        {"q": "What compliance certifications do you hold (ISO 27001, SOC 2, etc.)? When do they expire?", "who": "CISO / Head of Compliance", "phase": "Legal DD"},
        {"q": "When was your last external security audit? What were the findings and what is the remediation status?", "who": "CISO / Head of Compliance", "phase": "Legal DD"},
        {"q": "How do you handle GDPR/CCPA data subject requests? What is your average response time?", "who": "DPO / Head of Compliance", "phase": "Legal DD"},
        {"q": "Describe your data processing agreements with sub-processors. How many sub-processors do you use?", "who": "DPO / Legal Counsel", "phase": "Legal DD"},
        {"q": "Have you conducted Privacy Impact Assessments for your key products? When were they last updated?", "who": "DPO / CISO", "phase": "Legal DD"},
        {"q": "When was your last penetration test? Who conducted it and what were the critical findings?", "who": "CISO", "phase": "Technical DD"},
        {"q": "Have you received any regulatory notices, fines, or customer data breach notifications in the last 3 years?", "who": "General Counsel / CISO", "phase": "Legal DD"},
    ],
    "ESG / Exit Readiness": [
        {"q": "Do you track the carbon footprint of your technology infrastructure? What are the numbers?", "who": "CTO / Head of ESG", "phase": "ESG DD"},
        {"q": "What green cloud or energy efficiency initiatives have you implemented?", "who": "CTO / Infrastructure Lead", "phase": "ESG DD"},
        {"q": "Can your current architecture support 3-5x growth without a major re-architecture?", "who": "CTO / Chief Architect", "phase": "Technical DD"},
        {"q": "Describe your IP portfolio. What patents, trademarks, or proprietary algorithms do you own?", "who": "CTO / General Counsel", "phase": "Legal DD"},
        {"q": "What vendor lock-in risks exist in your technology stack? How portable is your infrastructure?", "who": "CTO / Chief Architect", "phase": "Technical DD"},
        {"q": "How ready is your technology data room for a buyer DD process? What documentation gaps exist?", "who": "CTO / CFO", "phase": "Exit Readiness"},
        {"q": "What technology-related representations and warranties would you be comfortable making in an SPA?", "who": "CTO / General Counsel", "phase": "Exit Readiness"},
    ],
}

TECH_DD_QUESTIONS = {
    "DevOps / DORA Maturity": [
        {"q": "Walk me through your CI/CD pipeline from code commit to production deployment.", "who": "DevOps Lead / VP Engineering", "phase": "Technical DD"},
        {"q": "How often do you deploy to production? Show me the trend over the last 6 months.", "who": "DevOps Lead", "phase": "Technical DD"},
        {"q": "What is your mean time to recovery from a production incident? Show me the last 5 incidents.", "who": "SRE Lead / VP Engineering", "phase": "Technical DD"},
        {"q": "What is your change failure rate? How do you track and reduce it?", "who": "VP Engineering / QA Lead", "phase": "Technical DD"},
        {"q": "What percentage of your test suite is automated? What types of tests do you run (unit, integration, e2e)?", "who": "QA Lead / VP Engineering", "phase": "Technical DD"},
        {"q": "Do you use feature flags or canary deployments? How do you manage rollbacks?", "who": "DevOps Lead / VP Engineering", "phase": "Technical DD"},
    ],
    "R&D Efficiency": [
        {"q": "How do you measure engineering productivity? What metrics do you track?", "who": "VP Engineering / CTO", "phase": "Technical DD"},
        {"q": "What is the split between new feature development, maintenance, and infrastructure work?", "who": "VP Engineering / CTO", "phase": "Technical DD"},
        {"q": "What is your cloud spend per transaction or per active user? How has this trended?", "who": "VP Engineering / FinOps Lead", "phase": "Financial DD"},
        {"q": "Do you practice FinOps? How do you optimize cloud costs?", "who": "CTO / FinOps Lead", "phase": "Financial DD"},
        {"q": "How do you allocate engineering resources across teams? What is your team utilization rate?", "who": "VP Engineering / CTO", "phase": "Technical DD"},
        {"q": "What is your sprint velocity trend? How do you handle velocity fluctuations?", "who": "Engineering Managers / Scrum Masters", "phase": "Technical DD"},
    ],
    "Security Posture": [
        {"q": "Describe your security program. Who leads it and what is the reporting structure?", "who": "CISO / CTO", "phase": "Security DD"},
        {"q": "When was your last penetration test? Walk me through the critical and high findings.", "who": "CISO / Security Lead", "phase": "Security DD"},
        {"q": "How do you manage vulnerabilities? What are your SLAs for critical, high, medium, low?", "who": "CISO / Security Lead", "phase": "Security DD"},
        {"q": "Do you run SAST and DAST in your CI/CD pipeline? What tools do you use?", "who": "Security Lead / DevOps Lead", "phase": "Security DD"},
        {"q": "Describe your access control architecture. Are you implementing zero-trust principles?", "who": "CISO / Infrastructure Lead", "phase": "Security DD"},
        {"q": "How do you handle security awareness training? What is the completion rate?", "who": "CISO / HR", "phase": "Security DD"},
        {"q": "Have you experienced any security incidents in the last 24 months? What happened and what changed?", "who": "CISO / CTO", "phase": "Security DD"},
    ],
    "Architecture Maturity": [
        {"q": "Show me your C4 or equivalent architecture diagram. How modular is your system?", "who": "Chief Architect / CTO", "phase": "Technical DD"},
        {"q": "Is your application a monolith, service-oriented, or microservices? What is the migration plan?", "who": "Chief Architect / CTO", "phase": "Technical DD"},
        {"q": "What are your RPO and RTO targets? Have you tested them? What were the results?", "who": "Chief Architect / SRE Lead", "phase": "Technical DD"},
        {"q": "Do you deploy across multiple availability zones or regions? Describe your redundancy strategy.", "who": "Infrastructure Lead / Chief Architect", "phase": "Technical DD"},
        {"q": "What is your service dependency map? Where are the single points of failure?", "who": "Chief Architect / VP Engineering", "phase": "Technical DD"},
        {"q": "How do you handle database scaling? What is your data partitioning strategy?", "who": "Chief Architect / Database Lead", "phase": "Technical DD"},
    ],
    "Scalability & Performance": [
        {"q": "When was your last load test? What multiple of current traffic can you handle?", "who": "VP Engineering / SRE Lead", "phase": "Technical DD"},
        {"q": "What are your P95 and P99 response times for key user journeys?", "who": "SRE Lead / VP Engineering", "phase": "Technical DD"},
        {"q": "Describe your auto-scaling configuration. How quickly can you scale up and down?", "who": "Infrastructure Lead / DevOps Lead", "phase": "Technical DD"},
        {"q": "What is your CDN and caching strategy? How do you handle peak traffic events?", "who": "Infrastructure Lead / Chief Architect", "phase": "Technical DD"},
        {"q": "Show me your database query performance metrics. What are the slowest queries?", "who": "Database Lead / VP Engineering", "phase": "Technical DD"},
        {"q": "How do you plan for capacity? What growth assumptions are built into your infrastructure?", "who": "CTO / Infrastructure Lead", "phase": "Technical DD"},
    ],
    "Tech Debt Ratio": [
        {"q": "Show me your SonarQube or equivalent code quality dashboard. What is your quality gate status?", "who": "VP Engineering / QA Lead", "phase": "Technical DD"},
        {"q": "Do you maintain a tech debt register? What is the estimated remediation cost?", "who": "CTO / VP Engineering", "phase": "Technical DD"},
        {"q": "How many of your dependencies are end-of-life or more than 2 major versions behind?", "who": "VP Engineering / Chief Architect", "phase": "Technical DD"},
        {"q": "What is your code coverage percentage? What is the trend over the last 12 months?", "who": "VP Engineering / QA Lead", "phase": "Technical DD"},
        {"q": "What percentage of sprint capacity do you allocate to tech debt reduction?", "who": "VP Engineering / CTO", "phase": "Technical DD"},
        {"q": "What frameworks and languages are you using? Are any approaching end-of-support?", "who": "Chief Architect / VP Engineering", "phase": "Technical DD"},
    ],
    "Data Architecture": [
        {"q": "Describe your data architecture. Do you use a data lake, warehouse, lakehouse, or mesh approach?", "who": "Head of Data / Chief Architect", "phase": "Technical DD"},
        {"q": "How are your ETL/ELT pipelines built? What tools do you use and what is the failure rate?", "who": "Data Engineering Lead", "phase": "Technical DD"},
        {"q": "Do you have a data governance framework? Who is the data owner for each domain?", "who": "Head of Data / CDO", "phase": "Technical DD"},
        {"q": "How do you measure and monitor data quality? What are your key data quality metrics?", "who": "Head of Data / Data Engineering Lead", "phase": "Technical DD"},
        {"q": "Do you have a data catalog or metadata management tool? How discoverable is your data?", "who": "Head of Data / Data Engineering Lead", "phase": "Technical DD"},
        {"q": "Can you trace data lineage from source to report? How do you handle data audit trails?", "who": "Head of Data / Head of Compliance", "phase": "Technical DD"},
    ],
    "AI Integration Level": [
        {"q": "What AI/ML models are currently in production? What business problems do they solve?", "who": "Head of Data Science / CTO", "phase": "Technical DD"},
        {"q": "Describe your MLOps pipeline. How do you train, deploy, monitor, and retrain models?", "who": "ML Engineering Lead / Head of Data Science", "phase": "Technical DD"},
        {"q": "Do you have a responsible AI or AI ethics policy? How do you handle model bias and fairness?", "who": "CTO / Head of Data Science", "phase": "Technical DD"},
        {"q": "What is your GenAI / LLM strategy? Are you using or planning to use foundation models?", "who": "CTO / Head of Data Science", "phase": "Strategy DD"},
        {"q": "How do you measure the business impact of AI features? Show me the metrics.", "who": "CPO / Head of Data Science", "phase": "Technical DD"},
        {"q": "What is the size and structure of your data science team? What are the key skill gaps?", "who": "CTO / Head of Data Science", "phase": "Technical DD"},
    ],
    "API Economy Readiness": [
        {"q": "Show me your API catalog. How many APIs do you expose internally and externally?", "who": "Chief Architect / VP Engineering", "phase": "Technical DD"},
        {"q": "Are your APIs documented using OpenAPI/Swagger specs? How current is the documentation?", "who": "VP Engineering / API Lead", "phase": "Technical DD"},
        {"q": "What is your API versioning and deprecation policy? How do you manage breaking changes?", "who": "Chief Architect / VP Engineering", "phase": "Technical DD"},
        {"q": "Do you have a developer portal or sandbox for third-party integrations?", "who": "VP Engineering / VP Partnerships", "phase": "Technical DD"},
        {"q": "What are your API usage metrics (calls/day, latency, error rates)? Show me the dashboard.", "who": "VP Engineering / API Lead", "phase": "Technical DD"},
        {"q": "Is API monetization part of your strategy? What revenue do APIs generate or enable?", "who": "CTO / VP Strategy", "phase": "Strategy DD"},
    ],
}

TECH_DD_REFERENCE = {
    "DevOps / DORA Maturity": {
        "pillar": "Operational Excellence",
        "standards": [
            ("DORA State of DevOps", "https://dora.dev/"),
            ("Accelerate (Book)", "https://itrevolution.com/product/accelerate/"),
            ("Google DORA Metrics", "https://cloud.google.com/blog/products/devops-sre/using-the-four-keys-to-measure-your-devops-performance"),
        ],
        "description": "CI/CD maturity, deployment frequency, lead time for changes, MTTR, and change failure rate.",
        "evidence": [
            "CI/CD pipeline configuration and documentation",
            "Deployment frequency (daily/weekly/monthly) with 6-month trend",
            "Lead time from commit to production",
            "Mean Time to Recovery (MTTR) from incidents",
            "Change failure rate percentage",
            "Automated test coverage percentage",
            "Feature flag / canary deployment usage",
        ],
        "scoring_criteria": {
            1: "Manual deployments. No CI/CD. Monthly releases. Hours-long MTTR.",
            2: "Basic CI pipeline. Manual CD. Bi-weekly releases. High failure rate.",
            3: "CI/CD in place. Weekly releases. 30-60 min MTTR. Some test automation.",
            4: "Mature CI/CD. Daily deployments. <30 min MTTR. >70% test coverage.",
            5: "Elite DORA. On-demand deploys. <15 min MTTR. <5% failure rate. >90% coverage.",
        },
    },
    "R&D Efficiency": {
        "pillar": "Cost Optimization",
        "standards": [
            ("SPACE Framework", "https://queue.acm.org/detail.cfm?id=3454124"),
            ("FinOps Foundation", "https://www.finops.org/"),
        ],
        "description": "Engineering productivity, resource allocation efficiency, and R&D spend effectiveness.",
        "evidence": [
            "Story points / features delivered per sprint (6-month trend)",
            "Engineering velocity metrics",
            "R&D spend breakdown: new features vs maintenance vs infrastructure",
            "Cloud cost per transaction / per user",
            "FinOps practices and cloud cost optimization",
            "Engineering team utilization and allocation",
        ],
        "scoring_criteria": {
            1: "No velocity tracking. Uncontrolled cloud costs. >60% maintenance spend.",
            2: "Basic velocity tracked. High cloud waste. 50-60% maintenance.",
            3: "Regular velocity reporting. Some cost optimization. 40-50% maintenance.",
            4: "Strong velocity. Active FinOps. 30-40% maintenance. Good allocation.",
            5: "Elite productivity. Optimized costs. <30% maintenance. Strategic allocation.",
        },
    },
    "Security Posture": {
        "pillar": "Security",
        "standards": [
            ("ISO 27001", "https://www.iso.org/isoiec-27001-information-security.html"),
            ("NIST Cybersecurity Framework", "https://www.nist.gov/cyberframework"),
            ("OWASP Top 10", "https://owasp.org/www-project-top-ten/"),
            ("CIS Controls", "https://www.cisecurity.org/controls"),
        ],
        "description": "Application security, infrastructure security, vulnerability management, and security operations maturity.",
        "evidence": [
            "Penetration test reports (last 12 months)",
            "Vulnerability scan results and remediation SLAs",
            "Security incident log (last 24 months)",
            "SAST/DAST tool reports",
            "Security awareness training records",
            "Access control and IAM architecture",
            "Encryption at rest and in transit documentation",
            "Third-party security assessment (if any)",
        ],
        "scoring_criteria": {
            1: "No security program. Unpatched systems. No pen tests. No encryption.",
            2: "Basic security. Annual pen test. Some patching. Basic encryption.",
            3: "Security program in place. Quarterly scans. Standard IAM. WAF deployed.",
            4: "Mature security. Continuous scanning. Zero-trust progress. SOC capability.",
            5: "Best-in-class. DevSecOps integrated. Bug bounty. Zero-trust architecture.",
        },
    },
    "Architecture Maturity": {
        "pillar": "Reliability",
        "standards": [
            ("AWS Well-Architected \u2014 Reliability", "https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/"),
            ("TOGAF", "https://www.opengroup.org/togaf"),
            ("12-Factor App", "https://12factor.net/"),
        ],
        "description": "System design maturity, modularity, fault tolerance, disaster recovery, and architectural patterns.",
        "evidence": [
            "Architecture diagrams (C4 model or equivalent)",
            "Service dependency map",
            "Disaster recovery plan and RPO/RTO targets",
            "Last DR test results and date",
            "Microservices vs monolith assessment",
            "Database architecture and scaling strategy",
            "Multi-region / multi-AZ deployment evidence",
        ],
        "scoring_criteria": {
            1: "Monolithic. Single point of failure. No DR plan. No documentation.",
            2: "Partially modular. Basic DR. Single region. Limited documentation.",
            3: "Service-oriented. Documented DR. Multi-AZ. Standard patterns.",
            4: "Microservices. Tested DR. Multi-region capable. Well-documented.",
            5: "Cloud-native. Chaos engineering. Active-active multi-region. Exemplary docs.",
        },
    },
    "Scalability & Performance": {
        "pillar": "Performance Efficiency",
        "standards": [
            ("AWS Well-Architected \u2014 Performance", "https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/"),
            ("Google SRE Book", "https://sre.google/sre-book/table-of-contents/"),
        ],
        "description": "System scalability, performance under load, auto-scaling capabilities, and resource optimization.",
        "evidence": [
            "Load test results (last 6 months)",
            "P95/P99 response time metrics",
            "Auto-scaling configuration and policies",
            "Peak traffic handling evidence",
            "CDN and caching architecture",
            "Database query performance metrics",
            "Capacity planning documentation",
        ],
        "scoring_criteria": {
            1: "Cannot handle 2x load. No load testing. Manual scaling. Slow responses.",
            2: "Handles current load. Basic caching. Manual scaling triggers.",
            3: "Handles 3x load. Auto-scaling configured. P95 < 500ms.",
            4: "Handles 5x load. Optimized caching. P95 < 200ms. Proactive scaling.",
            5: "Handles 10x+ load. Edge computing. P95 < 100ms. Self-healing systems.",
        },
    },
    "Tech Debt Ratio": {
        "pillar": "Sustainability",
        "standards": [
            ("SonarQube Quality Model", "https://docs.sonarsource.com/sonarqube/latest/"),
            ("SQALE Method", "http://www.sqale.org/"),
            ("Thoughtworks Tech Radar", "https://www.thoughtworks.com/radar"),
        ],
        "description": "Code quality, maintenance burden, dependency currency, and modernization readiness.",
        "evidence": [
            "SonarQube / CodeClimate quality report",
            "Technical debt register with estimated remediation cost",
            "Dependency audit (outdated libraries, EOL frameworks)",
            "Code coverage percentage",
            "Cyclomatic complexity metrics",
            "Refactoring backlog size vs feature backlog",
            "Framework and language version currency",
        ],
        "scoring_criteria": {
            1: "Critical debt. EOL frameworks. <20% coverage. No debt tracking.",
            2: "High debt. Some EOL dependencies. 20-40% coverage. Basic tracking.",
            3: "Managed debt. Current frameworks. 40-60% coverage. Prioritized backlog.",
            4: "Low debt. Modern stack. 60-80% coverage. Active debt reduction.",
            5: "Minimal debt. Cutting-edge stack. >80% coverage. Continuous modernization.",
        },
    },
    "Data Architecture": {
        "pillar": "Data Lens",
        "standards": [
            ("DAMA DMBOK", "https://www.dama.org/cpages/body-of-knowledge"),
            ("Data Mesh (Zhamak Dehghani)", "https://www.datamesh-architecture.com/"),
            ("FAIR Data Principles", "https://www.go-fair.org/fair-principles/"),
        ],
        "description": "Data models, pipelines, governance, quality management, and data platform maturity.",
        "evidence": [
            "Data architecture diagram (lake/warehouse/mesh)",
            "ETL/ELT pipeline documentation",
            "Data quality metrics and monitoring",
            "Data governance framework and policies",
            "Data catalog / metadata management tool",
            "Master data management approach",
            "Data lineage and audit trail capabilities",
        ],
        "scoring_criteria": {
            1: "No data strategy. Siloed data. No governance. Manual ETL.",
            2: "Basic warehouse. Some pipelines. Limited governance. Quality issues.",
            3: "Data platform in place. Automated pipelines. Basic governance.",
            4: "Modern data stack. Strong governance. Quality monitoring. Self-service BI.",
            5: "Data mesh / advanced platform. Real-time pipelines. AI-ready data. Full lineage.",
        },
    },
    "AI Integration Level": {
        "pillar": "AI/ML Lens",
        "standards": [
            ("Google MLOps Maturity", "https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning"),
            ("EU AI Act", "https://artificialintelligenceact.eu/"),
            ("NIST AI RMF", "https://www.nist.gov/artificial-intelligence/ai-risk-management-framework"),
        ],
        "description": "AI/ML integration in product and operations, MLOps maturity, and responsible AI practices.",
        "evidence": [
            "AI/ML model inventory with use cases",
            "MLOps pipeline documentation",
            "Model monitoring and retraining processes",
            "AI ethics / responsible AI policy",
            "AI-driven feature list with business impact metrics",
            "Data science team structure and capabilities",
            "LLM / GenAI strategy and implementation status",
        ],
        "scoring_criteria": {
            1: "No AI capabilities. No data science team. No AI strategy.",
            2: "AI exploration. Basic ML models. Manual model management.",
            3: "Some AI features in production. Basic MLOps. Growing team.",
            4: "AI integrated in core product. Mature MLOps. Responsible AI policy.",
            5: "AI-first company. Advanced MLOps. GenAI integrated. Industry-leading AI.",
        },
    },
    "API Economy Readiness": {
        "pillar": "Platform Economy Lens",
        "standards": [
            ("OpenAPI Specification", "https://www.openapis.org/"),
            ("API-First Design (Swagger)", "https://swagger.io/resources/articles/adopting-an-api-first-approach/"),
            ("GraphQL Foundation", "https://graphql.org/foundation/"),
        ],
        "description": "API design maturity, documentation, ecosystem readiness, and platform monetization potential.",
        "evidence": [
            "API catalog / inventory",
            "API documentation (OpenAPI/Swagger specs)",
            "API versioning and deprecation policy",
            "API usage metrics (calls, latency, error rates)",
            "Developer portal / sandbox availability",
            "Third-party integration count and quality",
            "API monetization strategy (if applicable)",
        ],
        "scoring_criteria": {
            1: "No APIs. Point-to-point integrations. No documentation.",
            2: "Basic REST APIs. Minimal documentation. No versioning.",
            3: "Documented APIs. Versioning in place. Some external integrations.",
            4: "API-first design. Developer portal. Strong ecosystem. GraphQL/gRPC.",
            5: "Platform economy enabled. API marketplace. Revenue-generating APIs.",
        },
    },
}

# ── Profile helpers ─────────────────────────────────────────────
PROFILES = {
    "Strong Performer": ("good", generate_good_profile, "good"),
    "Mixed / Average": ("mixed", generate_mixed_profile, "mixed"),
    "Weak / At Risk": ("poor", generate_poor_profile, "poor"),
}

# ══════════════════════════════════════════════════════════════════
# PAGE
# ══════════════════════════════════════════════════════════════════
st.set_page_config(page_title="STMM \u2014 Scoring Detail", page_icon="\U0001f4cb", layout="wide")

# ── Sidebar ─────────────────────────────────────────────────────
geography, industry, segment, weight_mode = render_sidebar_filters()

st.sidebar.markdown("---")
_profile_choice = st.sidebar.selectbox("Demo Profile", list(PROFILES.keys()), index=1)
_ptype, _pfn, _ttype = PROFILES[_profile_choice]
_dim_profile = _pfn()
_tech_profile = generate_tech_dd_profile(_ttype)

# Weights
_wkey = industry + "__" + segment
if "Equal" in weight_mode or _wkey not in DIMENSION_WEIGHTS:
    _dim_weights = {d: round(1.0 / len(DIMENSIONS), 4) for d in DIMENSIONS}
else:
    _dim_weights = DIMENSION_WEIGHTS[_wkey]

if "Equal" in weight_mode or _wkey not in TECH_DD_WEIGHTS:
    _tech_weights = {d: round(1.0 / len(TECH_DD_DRIVERS), 4) for d in TECH_DD_DRIVERS}
else:
    _tech_weights = TECH_DD_WEIGHTS[_wkey]

dim_scores = _dim_profile
tech_scores = compute_tech_dd_scores(_tech_profile)
composite = compute_composite_score(dim_scores, _dim_weights)
tech_composite = compute_tech_composite(tech_scores, _tech_weights)

# ── Header ──────────────────────────────────────────────────────
render_page_header(
    "\U0001f4cb Scoring Detail & Evidence Guide",
    "Detailed scoring criteria, reference standards, and evidence requirements for each assessed dimension and sub-driver",
)

st.markdown(
    "<div style='display:flex;gap:16px;margin-bottom:16px;flex-wrap:wrap;'>"
    "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-radius:8px;padding:12px 20px;'>"
    "<span style='font-size:12px;color:#888;'>Global DD Composite</span><br>"
    "<span style='font-size:24px;font-weight:800;color:" + _score_color(composite) + ";'>" + f"{composite:.2f}" + "</span>"
    "<span style='font-size:12px;color:#888;'> / 5.00</span>"
    "</div>"
    "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-radius:8px;padding:12px 20px;'>"
    "<span style='font-size:12px;color:#888;'>Tech/AI Composite</span><br>"
    "<span style='font-size:24px;font-weight:800;color:" + _score_color(tech_composite) + ";'>" + f"{tech_composite:.2f}" + "</span>"
    "<span style='font-size:12px;color:#888;'> / 5.00</span>"
    "</div>"
    "<div style='background:#FFFFFF;border:1px solid #E0E0E0;border-radius:8px;padding:12px 20px;'>"
    "<span style='font-size:12px;color:#888;'>Weight Key</span><br>"
    "<span style='font-size:14px;font-weight:600;color:#2C3E50;'>" + _wkey + "</span>"
    "</div>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown("---")


# ══════════════════════════════════════════════════════════════════

# ══════════════════════════════════════════════════════════════════
render_section_header(
    "\U0001f50d Full Assessment Detail",
    "Scoring criteria, interview questions, and evidence checklist for each dimension and sub-driver",
)

if "dim_comments" not in st.session_state:
    st.session_state["dim_comments"] = {d: "" for d in DIMENSIONS}
if "tech_comments" not in st.session_state:
    st.session_state["tech_comments"] = {d: "" for d in TECH_DD_DRIVERS}

# ── Helper: build combined detail card ───────────────────────────
def _build_detail_card(name, sc, weight, ref_data, questions, comment_key, pillar=None):
    color = _score_color(sc)
    label = _rating_label(sc)
    pct = (sc / 5.0) * 100
    criteria = ref_data.get("scoring_criteria", {})
    evidence = ref_data.get("evidence", [])
    standards = ref_data.get("standards", [])

    _source_map = {
        "SLA": "Data Room", "SLO": "Data Room", "documentation": "Data Room",
        "report": "Data Room", "certificate": "Data Room", "audit": "Data Room",
        "diagram": "Data Room", "inventory": "Data Room", "log": "Data Room",
        "plan": "Data Room", "test": "Data Room", "register": "Data Room",
        "pipeline": "Data Room", "config": "Data Room", "spec": "Data Room",
        "catalog": "Data Room", "portal": "Data Room", "policy": "Data Room",
        "metric": "System Export", "score": "System Export",
        "frequency": "System Export", "coverage": "System Export",
        "rate": "System Export", "time": "System Export", "latency": "System Export",
        "usage": "System Export", "dashboard": "System Export", "trend": "System Export",
        "spend": "Finance Team", "budget": "Finance Team", "cost": "Finance Team",
        "ROI": "Finance Team", "revenue": "Finance Team",
        "team": "Interview (CTO)", "process": "Interview (CTO)",
        "strategy": "Interview (CTO)", "program": "Interview (CTO)",
        "approach": "Interview (CTO)", "status": "Interview (CTO)",
        "structure": "Interview (CTO)", "capability": "Interview (CTO)",
    }
    _source_colors = {
        "Data Room": "#1B3A5C", "System Export": "#4A3D8F",
        "Finance Team": "#2E7D6B", "Interview (CTO)": "#8B5E3C",
    }
    _record_map = {
        "SLA": "Contract", "SLO": "Contract", "documentation": "Document",
        "report": "Report", "certificate": "Certificate", "audit": "Report",
        "diagram": "Diagram", "inventory": "Spreadsheet", "log": "Log File",
        "plan": "Document", "test": "Report", "register": "Spreadsheet",
        "pipeline": "Config/Code", "config": "Config/Code", "spec": "Document",
        "catalog": "Tool Export", "portal": "URL/Demo", "policy": "Document",
        "metric": "Dashboard", "score": "Dashboard", "frequency": "Dashboard",
        "coverage": "Dashboard", "rate": "Dashboard", "time": "Dashboard",
        "latency": "Dashboard", "usage": "Dashboard", "trend": "Dashboard",
        "spend": "Financial", "budget": "Financial", "cost": "Financial",
        "ROI": "Financial", "revenue": "Financial",
        "team": "Org Chart", "process": "Document", "strategy": "Presentation",
        "program": "Document", "results": "Report", "performance": "Dashboard",
        "structure": "Org Chart", "assessment": "Report",
    }
    _record_colors = {
        "Contract": "#1B3A5C", "Document": "#2E7D6B", "Report": "#4A3D8F",
        "Certificate": "#C0392B", "Diagram": "#8B5E3C", "Spreadsheet": "#2E7D6B",
        "Log File": "#1B3A5C", "Config/Code": "#4A3D8F", "Tool Export": "#1B3A5C",
        "URL/Demo": "#B85C3A", "Dashboard": "#4A3D8F", "Financial": "#2E7D6B",
        "Org Chart": "#8B5E3C", "Presentation": "#B85C3A",
    }
    _who_colors = {
        "CTO": "#4A3D8F", "VP Engineering": "#1B3A5C", "CISO": "#C0392B",
        "CFO": "#2E7D6B", "CPO": "#8B5E3C", "CRO": "#B85C3A",
        "DevOps": "#1B3A5C", "SRE": "#1B3A5C", "QA": "#4A3D8F",
        "Head of Data": "#4A3D8F", "DPO": "#C0392B", "Legal": "#B85C3A",
        "General Counsel": "#B85C3A", "Infrastructure": "#1B3A5C",
        "Chief Architect": "#4A3D8F", "HR": "#8B5E3C", "FinOps": "#2E7D6B",
        "ML Engineering": "#4A3D8F", "Database": "#1B3A5C", "Security": "#C0392B",
        "Head of Compliance": "#C0392B", "VP Customer": "#8B5E3C",
        "Engineering Manager": "#1B3A5C", "Head of ESG": "#6B8E6B",
        "Scrum": "#8B5E3C", "Data Engineering": "#4A3D8F",
    }
    _phase_colors = {
        "Technical DD": "#1B3A5C", "Financial DD": "#2E7D6B",
        "Commercial DD": "#8B5E3C", "Legal DD": "#B85C3A",
        "Security DD": "#C0392B", "Product DD": "#4A3D8F",
        "Strategy DD": "#4A3D8F", "ESG DD": "#6B8E6B",
        "Exit Readiness": "#2E7D6B",
    }

    pillar_text = f" | {pillar}" if pillar else ""

    with st.expander(f"{name}  |  {sc:.1f}/5  |  {label}  |  Wt: {weight:.0%}{pillar_text}", expanded=False):

        # Header with score
        st.markdown(
            "<div style='display:flex;align-items:center;gap:16px;margin-bottom:12px;'>"
            "<div style='font-size:32px;font-weight:800;color:" + color + ";'>" + f"{sc:.1f}" + "</div>"
            "<div style='flex:1;'>"
            "<div style='font-size:14px;font-weight:600;color:#2C3E50;'>" + name + pillar_text + "</div>"
            "<div style='font-size:12px;color:#888;margin-bottom:4px;'>" + ref_data.get("description", "") + "</div>"
            "<div style='background:#F0F0F0;border-radius:8px;height:8px;'>"
            "<div style='background:" + color + ";border-radius:8px;height:8px;width:" + f"{pct:.0f}" + "%;'></div>"
            "</div></div>"
            "<span style='background:" + _hex_to_rgba(color, 0.15) + ";color:" + color + ";padding:4px 12px;border-radius:10px;font-size:12px;font-weight:700;'>" + label + "</span>"
            "</div>",
            unsafe_allow_html=True,
        )

        # ── 1. SCORING CRITERIA with assessor level selector ─────
        st.markdown("##### \U0001f4ca Scoring Criteria & Assessor Level Selection")

        # Level selector
        level_key = "level_" + name.replace(" ", "_").replace("/", "_")
        if level_key not in st.session_state:
            st.session_state[level_key] = int(round(sc))

        _p25 = {1: 1.0, 2: 1.5, 3: 2.5, 4: 3.5, 5: 4.0}
        _p50 = {1: 1.2, 2: 2.0, 3: 3.0, 4: 3.8, 5: 4.3}
        _p75 = {1: 1.5, 2: 2.5, 3: 3.5, 4: 4.2, 5: 4.7}
        _labels = {1: "Distressed", 2: "Below Mkt", 3: "Standard", 4: "Above Mkt", 5: "Best Class"}

        cr_html = "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
        cr_html += "<thead><tr style='background:#F7F8FA;border-bottom:2px solid #E0E0E0;'>"
        cr_html += "<th style='padding:6px 8px;text-align:center;width:50px;'>Level</th>"
        cr_html += "<th style='padding:6px 8px;text-align:center;width:70px;'>Rating</th>"
        cr_html += "<th style='padding:6px 8px;text-align:left;'>What This Looks Like</th>"
        cr_html += "<th style='padding:6px 8px;text-align:center;width:40px;'>P25</th>"
        cr_html += "<th style='padding:6px 8px;text-align:center;width:40px;'>P50</th>"
        cr_html += "<th style='padding:6px 8px;text-align:center;width:40px;'>P75</th>"
        cr_html += "<th style='padding:6px 8px;text-align:center;width:55px;'>Select</th>"
        cr_html += "</tr></thead><tbody>"
        for level in sorted(criteria.keys()):
            is_sel = (level == st.session_state.get(level_key, int(round(sc))))
            lc = _score_color(level)
            bg = _hex_to_rgba(color, 0.12) if is_sel else "transparent"
            bdr = "border-left:4px solid " + color + ";" if is_sel else "border-left:4px solid transparent;"
            marker = "\u2714\ufe0f" if is_sel else ""
            cr_html += "<tr style='border-bottom:1px solid #F0F0F0;background:" + bg + ";" + bdr + "'>"
            cr_html += "<td style='padding:8px;text-align:center;font-weight:800;color:" + lc + ";font-size:16px;'>" + marker + " " + str(level) + "</td>"
            cr_html += "<td style='padding:8px;text-align:center;'><span style='background:" + _hex_to_rgba(lc, 0.15) + ";color:" + lc + ";padding:2px 8px;border-radius:8px;font-size:10px;font-weight:600;'>" + _labels.get(level, "") + "</span></td>"
            cr_html += "<td style='padding:8px;font-size:12px;" + ("font-weight:600;" if is_sel else "") + "'>" + criteria[level] + "</td>"
            cr_html += "<td style='padding:8px;text-align:center;font-size:11px;color:#888;'>" + f"{_p25.get(level, 0):.1f}" + "</td>"
            cr_html += "<td style='padding:8px;text-align:center;font-size:11px;color:#888;'>" + f"{_p50.get(level, 0):.1f}" + "</td>"
            cr_html += "<td style='padding:8px;text-align:center;font-size:11px;color:#888;'>" + f"{_p75.get(level, 0):.1f}" + "</td>"
            sel_icon = "\u2705" if is_sel else "\u25cb"
            cr_html += "<td style='padding:8px;text-align:center;font-size:16px;cursor:pointer;'>" + sel_icon + "</td>"
            cr_html += "</tr>"
        cr_html += "</tbody></table>"
        st.markdown(cr_html, unsafe_allow_html=True)

        # Assessor level selector
        sel_cols = st.columns([3, 1])
        with sel_cols[0]:
            st.session_state[level_key] = st.select_slider(
                "Assessor Level for " + name,
                options=[1, 2, 3, 4, 5],
                value=st.session_state.get(level_key, int(round(sc))),
                format_func=lambda x: f"Level {x} - {_labels.get(x, '')}",
                key="slider_" + level_key,
            )
        with sel_cols[1]:
            sel_color = _score_color(st.session_state[level_key])
            st.markdown(
                "<div style='text-align:center;padding:8px;'>"
                "<div style='font-size:10px;color:#888;'>YOUR ASSESSMENT</div>"
                "<div style='font-size:28px;font-weight:800;color:" + sel_color + ";'>" + str(st.session_state[level_key]) + "</div>"
                "</div>",
                unsafe_allow_html=True,
            )

        # Standards
        if standards:
            std_html = "<div style='margin-top:8px;font-size:12px;'><strong>\U0001f4d6 Standards:</strong> "
            for sn, su in standards:
                std_html += "<a href='" + su + "' target='_blank' style='color:#4A3D8F;margin-right:10px;'>" + sn + "</a>"
            std_html += "</div>"
            st.markdown(std_html, unsafe_allow_html=True)

        st.markdown("")

        # ── 2. DD INTERVIEW QUESTIONS ────────────────────────────
        if questions:
            st.markdown("##### \U0001f3a4 DD Interview Questions (" + str(len(questions)) + ")")
            q_html = "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
            q_html += "<thead><tr style='background:#F7F8FA;border-bottom:2px solid #E0E0E0;'>"
            q_html += "<th style='padding:6px 8px;text-align:center;width:30px;'>#</th>"
            q_html += "<th style='padding:6px 8px;text-align:left;'>Question to Ask</th>"
            q_html += "<th style='padding:6px 8px;text-align:center;width:160px;'>Stakeholder</th>"
            q_html += "<th style='padding:6px 8px;text-align:center;width:95px;'>DD Phase</th>"
            q_html += "<th style='padding:6px 8px;text-align:center;width:45px;'>Done</th>"
            q_html += "</tr></thead><tbody>"
            for qidx, qi in enumerate(questions, 1):
                who = qi["who"]
                phase = qi["phase"]
                wc = "#666"
                for wk, wv in _who_colors.items():
                    if wk in who:
                        wc = wv
                        break
                pc = _phase_colors.get(phase, "#666")
                q_html += "<tr style='border-bottom:1px solid #F0F0F0;'>"
                q_html += "<td style='padding:8px;text-align:center;color:#888;font-weight:600;'>" + str(qidx) + "</td>"
                q_html += "<td style='padding:8px;line-height:1.5;'>" + qi["q"] + "</td>"
                q_html += "<td style='padding:8px;text-align:center;'><span style='background:" + _hex_to_rgba(wc, 0.1) + ";color:" + wc + ";padding:3px 8px;border-radius:6px;font-size:10px;font-weight:600;display:inline-block;line-height:1.4;'>" + who + "</span></td>"
                q_html += "<td style='padding:8px;text-align:center;'><span style='background:" + _hex_to_rgba(pc, 0.1) + ";color:" + pc + ";padding:2px 8px;border-radius:6px;font-size:10px;font-weight:600;'>" + phase + "</span></td>"
                q_html += "<td style='padding:8px;text-align:center;font-size:16px;'>\u25a2</td>"
                q_html += "</tr>"
            q_html += "</tbody></table>"
            st.markdown(q_html, unsafe_allow_html=True)

        st.markdown("")

        # ── 3. EVIDENCE CHECKLIST ────────────────────────────────
        if evidence:
            st.markdown("##### \U0001f4cb Evidence Checklist (" + str(len(evidence)) + ")")
            ev_html = "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
            ev_html += "<thead><tr style='background:#F7F8FA;border-bottom:2px solid #E0E0E0;'>"
            ev_html += "<th style='padding:6px 8px;text-align:center;width:30px;'>#</th>"
            ev_html += "<th style='padding:6px 8px;text-align:left;'>Evidence / Document to Request</th>"
            ev_html += "<th style='padding:6px 8px;text-align:center;width:105px;'>Source</th>"
            ev_html += "<th style='padding:6px 8px;text-align:center;width:90px;'>Record Type</th>"
            ev_html += "<th style='padding:6px 8px;text-align:center;width:45px;'>Got</th>"
            ev_html += "</tr></thead><tbody>"
            for eidx, ev in enumerate(evidence, 1):
                source = "Data Room"
                for kw, src in _source_map.items():
                    if kw.lower() in ev.lower():
                        source = src
                        break
                sc_clr = _source_colors.get(source, "#666")
                record = "Document"
                for kw, rec in _record_map.items():
                    if kw.lower() in ev.lower():
                        record = rec
                        break
                rc_clr = _record_colors.get(record, "#666")
                ev_html += "<tr style='border-bottom:1px solid #F0F0F0;'>"
                ev_html += "<td style='padding:8px;text-align:center;color:#888;font-weight:600;'>" + str(eidx) + "</td>"
                ev_html += "<td style='padding:8px;'>" + ev + "</td>"
                ev_html += "<td style='padding:8px;text-align:center;'><span style='background:" + _hex_to_rgba(sc_clr, 0.1) + ";color:" + sc_clr + ";padding:2px 8px;border-radius:6px;font-size:10px;font-weight:600;'>" + source + "</span></td>"
                ev_html += "<td style='padding:8px;text-align:center;'><span style='background:" + _hex_to_rgba(rc_clr, 0.1) + ";color:" + rc_clr + ";padding:2px 8px;border-radius:6px;font-size:10px;font-weight:600;'>" + record + "</span></td>"
                ev_html += "<td style='padding:8px;text-align:center;font-size:16px;'>\u25a2</td>"
                ev_html += "</tr>"
            ev_html += "</tbody></table>"
            st.markdown(ev_html, unsafe_allow_html=True)

        st.markdown("")

        # ── 4. ASSESSOR NOTES ────────────────────────────────────
        _comment_store = "dim_comments" if pillar is None else "tech_comments"
        if _comment_store not in st.session_state:
            st.session_state[_comment_store] = {}
        st.session_state[_comment_store][name] = st.text_area(
            "\U0001f4dd Notes for " + name,
            value=st.session_state.get(_comment_store, {}).get(name, ""),
            height=60, key=comment_key,
            placeholder="Enter findings, observations, risks, and action items...",
        )


# ── Render all dimensions ────────────────────────────────────────
st.markdown("### \U0001f4ca Due Diligence Dimensions (6)")

for dim in DIMENSIONS:
    sc = dim_scores.get(dim, 3.0)
    weight = _dim_weights.get(dim, 0)
    ref = DIMENSION_REFERENCE.get(dim, {})
    questions = DIMENSION_QUESTIONS.get(dim, [])
    ckey = "comment_dim_" + dim.replace(" ", "_").replace("/", "_")
    _build_detail_card(dim, sc, weight, ref, questions, ckey)

st.markdown("---")

st.markdown("### \U0001f9e0 Tech/AI Sub-Drivers (9)")

for drv in TECH_DD_DRIVERS:
    sc = tech_scores.get(drv, 3.0)
    weight = _tech_weights.get(drv, 0)
    ref = TECH_DD_REFERENCE.get(drv, {})
    questions = TECH_DD_QUESTIONS.get(drv, [])
    pillar = ref.get("pillar", "")
    ckey = "comment_tech_" + drv.replace(" ", "_").replace("/", "_")
    _build_detail_card(drv, sc, weight, ref, questions, ckey, pillar=pillar)

st.markdown("---")


