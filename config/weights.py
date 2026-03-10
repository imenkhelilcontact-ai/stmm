"""
STMM - config/weights.py
Dimension weights (15 combinations) and Tech DD sub-driver weights.
All weight sets sum to 1.00.
Key format: "{industry}__{segment}" (double underscore)
"""

# ---------------------------------------------------------------
# DIMENSION_WEIGHTS
# 5 industries x 3 segments = 15 combinations
# 6 dimensions per combination, all sum to 1.00
# ---------------------------------------------------------------

DIMENSION_WEIGHTS = {
    # ==================== SaaS ====================
    "SaaS__Enterprise_B2B": {
        "Operational / Delivery": 0.20,
        "Financial / GTM": 0.18,
        "Customer / Market": 0.15,
        "Product / Tech / AI": 0.22,
        "Compliance / Regulatory": 0.15,
        "ESG / Exit Readiness": 0.10,
    },
    "SaaS__SMB_MidMarket": {
        "Operational / Delivery": 0.18,
        "Financial / GTM": 0.20,
        "Customer / Market": 0.18,
        "Product / Tech / AI": 0.22,
        "Compliance / Regulatory": 0.12,
        "ESG / Exit Readiness": 0.10,
    },
    "SaaS__Consumer_B2C": {
        "Operational / Delivery": 0.16,
        "Financial / GTM": 0.17,
        "Customer / Market": 0.22,
        "Product / Tech / AI": 0.23,
        "Compliance / Regulatory": 0.12,
        "ESG / Exit Readiness": 0.10,
    },
    # ==================== Software_Tech ====================
    "Software_Tech__Enterprise_B2B": {
        "Operational / Delivery": 0.20,
        "Financial / GTM": 0.16,
        "Customer / Market": 0.14,
        "Product / Tech / AI": 0.25,
        "Compliance / Regulatory": 0.14,
        "ESG / Exit Readiness": 0.11,
    },
    "Software_Tech__SMB_MidMarket": {
        "Operational / Delivery": 0.18,
        "Financial / GTM": 0.18,
        "Customer / Market": 0.16,
        "Product / Tech / AI": 0.24,
        "Compliance / Regulatory": 0.13,
        "ESG / Exit Readiness": 0.11,
    },
    "Software_Tech__Consumer_B2C": {
        "Operational / Delivery": 0.16,
        "Financial / GTM": 0.16,
        "Customer / Market": 0.20,
        "Product / Tech / AI": 0.25,
        "Compliance / Regulatory": 0.12,
        "ESG / Exit Readiness": 0.11,
    },
    # ==================== Consumer_Retail ====================
    "Consumer_Retail__Enterprise_B2B": {
        "Operational / Delivery": 0.18,
        "Financial / GTM": 0.20,
        "Customer / Market": 0.22,
        "Product / Tech / AI": 0.18,
        "Compliance / Regulatory": 0.12,
        "ESG / Exit Readiness": 0.10,
    },
    "Consumer_Retail__SMB_MidMarket": {
        "Operational / Delivery": 0.16,
        "Financial / GTM": 0.20,
        "Customer / Market": 0.24,
        "Product / Tech / AI": 0.18,
        "Compliance / Regulatory": 0.12,
        "ESG / Exit Readiness": 0.10,
    },
    "Consumer_Retail__Consumer_B2C": {
        "Operational / Delivery": 0.14,
        "Financial / GTM": 0.18,
        "Customer / Market": 0.28,
        "Product / Tech / AI": 0.18,
        "Compliance / Regulatory": 0.12,
        "ESG / Exit Readiness": 0.10,
    },
    # ==================== Healthcare ====================
    "Healthcare__Enterprise_B2B": {
        "Operational / Delivery": 0.16,
        "Financial / GTM": 0.14,
        "Customer / Market": 0.14,
        "Product / Tech / AI": 0.20,
        "Compliance / Regulatory": 0.24,
        "ESG / Exit Readiness": 0.12,
    },
    "Healthcare__SMB_MidMarket": {
        "Operational / Delivery": 0.16,
        "Financial / GTM": 0.16,
        "Customer / Market": 0.16,
        "Product / Tech / AI": 0.20,
        "Compliance / Regulatory": 0.22,
        "ESG / Exit Readiness": 0.10,
    },
    "Healthcare__Consumer_B2C": {
        "Operational / Delivery": 0.14,
        "Financial / GTM": 0.16,
        "Customer / Market": 0.20,
        "Product / Tech / AI": 0.20,
        "Compliance / Regulatory": 0.20,
        "ESG / Exit Readiness": 0.10,
    },
    # ==================== F&B ====================
    "F&B__Enterprise_B2B": {
        "Operational / Delivery": 0.22,
        "Financial / GTM": 0.22,
        "Customer / Market": 0.18,
        "Product / Tech / AI": 0.16,
        "Compliance / Regulatory": 0.12,
        "ESG / Exit Readiness": 0.10,
    },
    "F&B__SMB_MidMarket": {
        "Operational / Delivery": 0.22,
        "Financial / GTM": 0.22,
        "Customer / Market": 0.20,
        "Product / Tech / AI": 0.16,
        "Compliance / Regulatory": 0.10,
        "ESG / Exit Readiness": 0.10,
    },
    "F&B__Consumer_B2C": {
        "Operational / Delivery": 0.20,
        "Financial / GTM": 0.20,
        "Customer / Market": 0.24,
        "Product / Tech / AI": 0.16,
        "Compliance / Regulatory": 0.10,
        "ESG / Exit Readiness": 0.10,
    },
}

# ---------------------------------------------------------------
# TECH_DD_WEIGHTS
# 9 WAR-aligned sub-drivers per combination
# Intra-dimension weights, all sum to 1.00
# ---------------------------------------------------------------

TECH_DD_WEIGHTS = {
    # ==================== SaaS ====================
    "SaaS__Enterprise_B2B": {
        "Architecture Maturity": 0.14,
        "Tech Debt Ratio": 0.12,
        "AI Integration Level": 0.13,
        "API Economy Readiness": 0.11,
        "Data Architecture": 0.10,
        "Security Posture": 0.12,
        "Scalability & Performance": 0.10,
        "DevOps / DORA Maturity": 0.10,
        "R&D Efficiency": 0.08,
    },
    "SaaS__SMB_MidMarket": {
        "Architecture Maturity": 0.13,
        "Tech Debt Ratio": 0.12,
        "AI Integration Level": 0.12,
        "API Economy Readiness": 0.10,
        "Data Architecture": 0.10,
        "Security Posture": 0.11,
        "Scalability & Performance": 0.12,
        "DevOps / DORA Maturity": 0.11,
        "R&D Efficiency": 0.09,
    },
    "SaaS__Consumer_B2C": {
        "Architecture Maturity": 0.12,
        "Tech Debt Ratio": 0.10,
        "AI Integration Level": 0.14,
        "API Economy Readiness": 0.10,
        "Data Architecture": 0.11,
        "Security Posture": 0.10,
        "Scalability & Performance": 0.13,
        "DevOps / DORA Maturity": 0.11,
        "R&D Efficiency": 0.09,
    },
    # ==================== Software_Tech ====================
    "Software_Tech__Enterprise_B2B": {
        "Architecture Maturity": 0.15,
        "Tech Debt Ratio": 0.13,
        "AI Integration Level": 0.12,
        "API Economy Readiness": 0.12,
        "Data Architecture": 0.10,
        "Security Posture": 0.11,
        "Scalability & Performance": 0.09,
        "DevOps / DORA Maturity": 0.10,
        "R&D Efficiency": 0.08,
    },
    "Software_Tech__SMB_MidMarket": {
        "Architecture Maturity": 0.14,
        "Tech Debt Ratio": 0.13,
        "AI Integration Level": 0.12,
        "API Economy Readiness": 0.11,
        "Data Architecture": 0.10,
        "Security Posture": 0.10,
        "Scalability & Performance": 0.10,
        "DevOps / DORA Maturity": 0.11,
        "R&D Efficiency": 0.09,
    },
    "Software_Tech__Consumer_B2C": {
        "Architecture Maturity": 0.13,
        "Tech Debt Ratio": 0.11,
        "AI Integration Level": 0.14,
        "API Economy Readiness": 0.11,
        "Data Architecture": 0.11,
        "Security Posture": 0.09,
        "Scalability & Performance": 0.12,
        "DevOps / DORA Maturity": 0.10,
        "R&D Efficiency": 0.09,
    },
    # ==================== Consumer_Retail ====================
    "Consumer_Retail__Enterprise_B2B": {
        "Architecture Maturity": 0.12,
        "Tech Debt Ratio": 0.10,
        "AI Integration Level": 0.13,
        "API Economy Readiness": 0.12,
        "Data Architecture": 0.12,
        "Security Posture": 0.10,
        "Scalability & Performance": 0.12,
        "DevOps / DORA Maturity": 0.09,
        "R&D Efficiency": 0.10,
    },
    "Consumer_Retail__SMB_MidMarket": {
        "Architecture Maturity": 0.11,
        "Tech Debt Ratio": 0.10,
        "AI Integration Level": 0.13,
        "API Economy Readiness": 0.11,
        "Data Architecture": 0.12,
        "Security Posture": 0.10,
        "Scalability & Performance": 0.13,
        "DevOps / DORA Maturity": 0.10,
        "R&D Efficiency": 0.10,
    },
    "Consumer_Retail__Consumer_B2C": {
        "Architecture Maturity": 0.10,
        "Tech Debt Ratio": 0.09,
        "AI Integration Level": 0.15,
        "API Economy Readiness": 0.10,
        "Data Architecture": 0.12,
        "Security Posture": 0.09,
        "Scalability & Performance": 0.14,
        "DevOps / DORA Maturity": 0.10,
        "R&D Efficiency": 0.11,
    },
    # ==================== Healthcare ====================
    "Healthcare__Enterprise_B2B": {
        "Architecture Maturity": 0.12,
        "Tech Debt Ratio": 0.10,
        "AI Integration Level": 0.11,
        "API Economy Readiness": 0.10,
        "Data Architecture": 0.12,
        "Security Posture": 0.16,
        "Scalability & Performance": 0.09,
        "DevOps / DORA Maturity": 0.10,
        "R&D Efficiency": 0.10,
    },
    "Healthcare__SMB_MidMarket": {
        "Architecture Maturity": 0.12,
        "Tech Debt Ratio": 0.11,
        "AI Integration Level": 0.11,
        "API Economy Readiness": 0.10,
        "Data Architecture": 0.11,
        "Security Posture": 0.15,
        "Scalability & Performance": 0.10,
        "DevOps / DORA Maturity": 0.10,
        "R&D Efficiency": 0.10,
    },
    "Healthcare__Consumer_B2C": {
        "Architecture Maturity": 0.11,
        "Tech Debt Ratio": 0.10,
        "AI Integration Level": 0.13,
        "API Economy Readiness": 0.10,
        "Data Architecture": 0.12,
        "Security Posture": 0.14,
        "Scalability & Performance": 0.11,
        "DevOps / DORA Maturity": 0.10,
        "R&D Efficiency": 0.09,
    },
    # ==================== F&B ====================
    "F&B__Enterprise_B2B": {
        "Architecture Maturity": 0.11,
        "Tech Debt Ratio": 0.11,
        "AI Integration Level": 0.10,
        "API Economy Readiness": 0.10,
        "Data Architecture": 0.11,
        "Security Posture": 0.10,
        "Scalability & Performance": 0.11,
        "DevOps / DORA Maturity": 0.14,
        "R&D Efficiency": 0.12,
    },
    "F&B__SMB_MidMarket": {
        "Architecture Maturity": 0.10,
        "Tech Debt Ratio": 0.11,
        "AI Integration Level": 0.10,
        "API Economy Readiness": 0.10,
        "Data Architecture": 0.11,
        "Security Posture": 0.10,
        "Scalability & Performance": 0.12,
        "DevOps / DORA Maturity": 0.14,
        "R&D Efficiency": 0.12,
    },
    "F&B__Consumer_B2C": {
        "Architecture Maturity": 0.10,
        "Tech Debt Ratio": 0.10,
        "AI Integration Level": 0.12,
        "API Economy Readiness": 0.09,
        "Data Architecture": 0.11,
        "Security Posture": 0.09,
        "Scalability & Performance": 0.13,
        "DevOps / DORA Maturity": 0.14,
        "R&D Efficiency": 0.12,
    },
}