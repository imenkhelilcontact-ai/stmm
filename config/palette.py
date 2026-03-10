"""
STMM - config/palette.py
Color constants, Rating class, and lookup dictionaries.
Every visual element in the app imports from this file.
"""
from collections import namedtuple

# Rating namedtuple - returned by get_rating_band()
Rating = namedtuple("Rating", ["color", "label"])


class Colors:
    """All color constants for the STMM application."""

    # Dimension colors (6 dimensions)
    OPERATIONAL = "#1B3A5C"
    FINANCIAL_GTM = "#2E7D6B"
    CUSTOMER_MARKET = "#8B5E3C"
    PRODUCT_TECH = "#4A3D8F"
    COMPLIANCE = "#B85C3A"
    ESG_EXIT = "#6B8E6B"

    # Score colors (1-6 scale)
    SCORE_1 = "#C0392B"
    SCORE_2 = "#E8853D"
    SCORE_3 = "#FFD700"
    SCORE_4 = "#66CDAA"
    SCORE_5 = "#2E8B57"
    SCORE_6 = "#1A5632"

    # UI colors
    BACKGROUND = "#F7F8FA"
    CARD = "#FFFFFF"
    TEXT = "#2C3E50"


# Score color lookup: score integer -> hex color
SCORE_COLORS = {
    1: Colors.SCORE_1,
    2: Colors.SCORE_2,
    3: Colors.SCORE_3,
    4: Colors.SCORE_4,
    5: Colors.SCORE_5,
    6: Colors.SCORE_6,
}

# Dimension color lookup: dimension name -> hex color
DIMENSION_COLORS = {
    "Operational / Delivery": Colors.OPERATIONAL,
    "Financial / GTM": Colors.FINANCIAL_GTM,
    "Customer / Market": Colors.CUSTOMER_MARKET,
    "Product / Tech / AI": Colors.PRODUCT_TECH,
    "Compliance / Regulatory": Colors.COMPLIANCE,
    "ESG / Exit Readiness": Colors.ESG_EXIT,
}