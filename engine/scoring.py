"""
STMM - engine/scoring.py
Core scoring engine. Converts raw metrics to 1-6 scores,
computes dimension averages, and weighted composites.
Every page in the app imports from this file.
"""
from config.palette import Rating, SCORE_COLORS


# ---------------------------------------------------------------
# Rating Band Lookup
# ---------------------------------------------------------------

_RATING_BANDS = {
    1: Rating(color=SCORE_COLORS[1], label="Critical Gap"),
    2: Rating(color=SCORE_COLORS[2], label="Below Market"),
    3: Rating(color=SCORE_COLORS[3], label="Market Standard"),
    4: Rating(color=SCORE_COLORS[4], label="Above Market"),
    5: Rating(color=SCORE_COLORS[5], label="Top Quartile"),
    6: Rating(color=SCORE_COLORS[6], label="Best-in-Class"),
}


def get_rating_band(score):
    """
    Map an integer score (1-6) to a Rating(color, label).

    Parameters
    ----------
    score : int or float
        Score value. Will be clamped to 1-6 range.

    Returns
    -------
    Rating
        namedtuple with .color (hex string) and .label (string).

    Examples
    --------
    >>> band = get_rating_band(4)
    >>> band.color
    '#66CDAA'
    >>> band.label
    'Above Market'
    """
    score = max(1, min(5, int(round(score))))
    return _RATING_BANDS[score]


# ---------------------------------------------------------------
# Metric Scoring Functions
# ---------------------------------------------------------------

def score_numeric_metric(value, p25, p50, p75, p90, lower_is_better=False):
    """
    Score a numeric metric against percentile thresholds.

    Parameters
    ----------
    value : float
        The actual metric value.
    p25, p50, p75, p90 : float
        Percentile benchmark thresholds.
    lower_is_better : bool
        If True, lower values score higher (e.g., MTTR, churn).

    Returns
    -------
    int
        Score from 1 to 6.
    """
    if value is None:
        return 3  # Default to market standard if no data

    if lower_is_better:
        # For lower-is-better: p25 is worst, p90 is best
        # p25 > p50 > p75 > p90 in value terms
        if value <= p90:
            return 6
        elif value <= p75:
            return 5
        elif value <= p50:
            return 4
        elif value <= p25:
            return 3
        elif value <= p25 * 1.5:
            return 2
        else:
            return 1
    else:
        # For higher-is-better: p25 is worst, p90 is best
        # p25 < p50 < p75 < p90 in value terms
        if value >= p90:
            return 6
        elif value >= p75:
            return 5
        elif value >= p50:
            return 4
        elif value >= p25:
            return 3
        elif value >= p25 * 0.5:
            return 2
        else:
            return 1


def score_level_metric(level, levels_list):
    """
    Score a level-based metric (e.g., architecture maturity).

    Parameters
    ----------
    level : str
        The observed level.
    levels_list : list of str
        Ordered list from worst (index 0) to best (last index).

    Returns
    -------
    int
        Score from 1 to 6.

    Examples
    --------
    >>> levels = ["Manual", "Scripts", "Partial IaC", "Full IaC", "GitOps", "Self-healing"]
    >>> score_level_metric("Full IaC", levels)
    4
    """
    if level not in levels_list:
        return 3  # Default if level not recognized

    idx = levels_list.index(level)
    n = len(levels_list)

    if n <= 1:
        return 3

    # Map index position to 1-6 score
    score = 1 + int((idx / (n - 1)) * 5)
    return max(1, min(5, score))


# ---------------------------------------------------------------
# Dimension Score Computation
# ---------------------------------------------------------------

def compute_dimension_scores(metric_scores):
    """
    Compute average score per dimension from individual metric scores.

    Parameters
    ----------
    metric_scores : dict
        Key = dimension name (str), value = list of int scores.
        Example: {"Operational / Delivery": [4, 3, 5, 4], ...}

    Returns
    -------
    dict
        Key = dimension name, value = average score (float, rounded to 2).
    """
    if not metric_scores:
        return {}

    result = {}
    for dim, scores in metric_scores.items():
        if scores and len(scores) > 0:
            avg = sum(scores) / len(scores)
            result[dim] = round(avg, 2)
        else:
            result[dim] = 3.0  # Default

    return result


def compute_dimension_scores_from_flat(flat_scores, metric_to_dimension):
    """
    Compute dimension scores from a flat dict of metric_id -> score.

    Parameters
    ----------
    flat_scores : dict
        Key = metric_id (str), value = score (int or float).
    metric_to_dimension : dict
        Key = metric_id (str), value = dimension name (str).

    Returns
    -------
    dict
        Key = dimension name, value = average score (float).
    """
    if not flat_scores or not metric_to_dimension:
        return {}

    dim_scores = {}
    for metric_id, score in flat_scores.items():
        dim = metric_to_dimension.get(metric_id)
        if dim:
            if dim not in dim_scores:
                dim_scores[dim] = []
            dim_scores[dim].append(float(score))

    return compute_dimension_scores(dim_scores)


# ---------------------------------------------------------------
# Composite Score Computation
# ---------------------------------------------------------------

def compute_composite_score(dimension_scores, weights):
    """
    Compute weighted composite score from dimension scores.

    Parameters
    ----------
    dimension_scores : dict
        Key = dimension name, value = score (float).
    weights : dict
        Key = dimension name, value = weight (float, should sum to 1.0).

    Returns
    -------
    float
        Weighted composite score, rounded to 2 decimal places.
    """
    if not dimension_scores or not weights:
        # If no weights, return simple average
        if dimension_scores:
            values = list(dimension_scores.values())
            return round(sum(values) / len(values), 2)
        return 3.0

    total = 0.0
    weight_sum = 0.0

    for dim, weight in weights.items():
        score = dimension_scores.get(dim, 3.0)
        total += score * weight
        weight_sum += weight

    # Normalize if weights don't sum to 1.0
    if weight_sum > 0 and abs(weight_sum - 1.0) > 0.01:
        total = total / weight_sum

    return round(total, 2)


# ---------------------------------------------------------------
# Tech DD Scoring
# ---------------------------------------------------------------

def compute_tech_dd_scores(driver_scores):
    """
    Validate and return tech DD sub-driver scores.

    Parameters
    ----------
    driver_scores : dict
        Key = sub-driver name, value = score (float).

    Returns
    -------
    dict
        Validated scores clamped to 1.0-6.0 range.
    """
    if not driver_scores:
        return {}

    return {
        driver: round(max(1.0, min(5.0, float(score))), 2)
        for driver, score in driver_scores.items()
    }


def compute_tech_composite(driver_scores, weights):
    """
    Compute weighted tech DD composite from sub-driver scores.

    Parameters
    ----------
    driver_scores : dict
        Key = sub-driver name, value = score (float).
    weights : dict
        Key = sub-driver name, value = weight (float, sum to 1.0).

    Returns
    -------
    float
        Weighted composite, rounded to 2 decimal places.
    """
    if not driver_scores or not weights:
        if driver_scores:
            values = list(driver_scores.values())
            return round(sum(values) / len(values), 2)
        return 3.0

    total = 0.0
    weight_sum = 0.0

    for driver, weight in weights.items():
        score = driver_scores.get(driver, 3.0)
        total += score * weight
        weight_sum += weight

    if weight_sum > 0 and abs(weight_sum - 1.0) > 0.01:
        total = total / weight_sum

    return round(total, 2)


# ---------------------------------------------------------------
# Sample Profile Generators
# ---------------------------------------------------------------

def generate_good_profile():
    """Generate a sample profile with strong scores (4-6)."""
    return {
        "Operational / Delivery": 5.0,
        "Financial / GTM": 4.5,
        "Customer / Market": 4.8,
        "Product / Tech / AI": 5.2,
        "Compliance / Regulatory": 4.0,
        "ESG / Exit Readiness": 4.3,
    }


def generate_mixed_profile():
    """Generate a sample profile with mixed scores (2-5)."""
    return {
        "Operational / Delivery": 3.5,
        "Financial / GTM": 2.8,
        "Customer / Market": 4.0,
        "Product / Tech / AI": 3.2,
        "Compliance / Regulatory": 2.5,
        "ESG / Exit Readiness": 3.0,
    }


def generate_poor_profile():
    """Generate a sample profile with weak scores (1-3)."""
    return {
        "Operational / Delivery": 1.8,
        "Financial / GTM": 2.0,
        "Customer / Market": 2.2,
        "Product / Tech / AI": 1.5,
        "Compliance / Regulatory": 1.2,
        "ESG / Exit Readiness": 1.8,
    }


def generate_tech_dd_profile(quality="mixed"):
    """
    Generate sample tech DD sub-driver scores.

    Parameters
    ----------
    quality : str
        One of "good", "mixed", "poor".

    Returns
    -------
    dict
        Sub-driver name -> score.
    """
    profiles = {
        "good": {
            "Architecture Maturity": 5.0,
            "Tech Debt Ratio": 4.5,
            "AI Integration Level": 4.8,
            "API Economy Readiness": 4.5,
            "Data Architecture": 4.2,
            "Security Posture": 5.0,
            "Scalability & Performance": 4.8,
            "DevOps / DORA Maturity": 5.2,
            "R&D Efficiency": 4.0,
        },
        "mixed": {
            "Architecture Maturity": 3.5,
            "Tech Debt Ratio": 2.8,
            "AI Integration Level": 3.2,
            "API Economy Readiness": 3.0,
            "Data Architecture": 3.5,
            "Security Posture": 3.8,
            "Scalability & Performance": 3.2,
            "DevOps / DORA Maturity": 4.0,
            "R&D Efficiency": 3.0,
        },
        "poor": {
            "Architecture Maturity": 1.5,
            "Tech Debt Ratio": 1.8,
            "AI Integration Level": 1.2,
            "API Economy Readiness": 1.5,
            "Data Architecture": 2.0,
            "Security Posture": 1.8,
            "Scalability & Performance": 1.5,
            "DevOps / DORA Maturity": 2.0,
            "R&D Efficiency": 1.8,
        },
    }
    return profiles.get(quality, profiles["mixed"])


# ---------------------------------------------------------------
# Score Interpretation Helpers
# ---------------------------------------------------------------

def get_score_interpretation(score):
    """
    Get a text interpretation for a score value.

    Parameters
    ----------
    score : float
        Score value (1-6).

    Returns
    -------
    str
        Human-readable interpretation.
    """
    rounded = max(1, min(5, int(round(score))))
    interpretations = {
        1: "Critical gap requiring immediate remediation investment.",
        2: "Below market median. Improvement plan needed within 100 days.",
        3: "At market standard. Acceptable but not differentiating.",
        4: "Above market. Competitive advantage to protect and scale.",
        5: "Top quartile performance. Value creation driver.",
        6: "Best-in-class. Exceptional capability with strong evidence.",
    }
    return interpretations[rounded]


def get_flags(dimension_scores):
    """
    Generate red flags (risks) and green flags (strengths) from scores.

    Parameters
    ----------
    dimension_scores : dict
        Key = dimension name, value = score (float).

    Returns
    -------
    tuple of (list, list)
        (red_flags, green_flags) — each is a list of strings.
    """
    red_flags = []
    green_flags = []

    for dim, score in dimension_scores.items():
        band = get_rating_band(round(score))
        short_dim = dim.split("/")[0].strip()

        if score < 2.0:
            red_flags.append(
                short_dim + " at " + str(round(score, 1))
                + " (Critical Gap) — immediate remediation required"
            )
        elif score < 3.0:
            red_flags.append(
                short_dim + " at " + str(round(score, 1))
                + " (Below Market) — include in 100-day plan"
            )
        elif score >= 5.0:
            green_flags.append(
                short_dim + " at " + str(round(score, 1))
                + " (Top Quartile) — key value driver"
            )
        elif score >= 4.0:
            green_flags.append(
                short_dim + " at " + str(round(score, 1))
                + " (Above Market) — competitive advantage"
            )

    return red_flags, green_flags


# ---------------------------------------------------------------
# Validation
# ---------------------------------------------------------------

def validate_scoring():
    """
    Run self-validation checks on the scoring engine.

    Returns
    -------
    list of str
        List of issues found. Empty list means all checks passed.
    """
    issues = []

    # Check 1: All rating bands exist
    for score in range(1, 7):
        band = get_rating_band(score)
        if not band.color:
            issues.append("Score " + str(score) + ": missing color")
        if not band.label:
            issues.append("Score " + str(score) + ": missing label")

    # Check 2: Clamping works
    band_low = get_rating_band(0)
    if band_low.label != "Critical Gap":
        issues.append("Score 0 should clamp to 1 (Critical Gap)")

    band_high = get_rating_band(10)
    if band_high.label != "Best-in-Class":
        issues.append("Score 10 should clamp to 6 (Best-in-Class)")

    # Check 3: Numeric scoring
    score = score_numeric_metric(100, 20, 50, 75, 90)
    if score != 6:
        issues.append("Value 100 with p90=90 should score 6, got " + str(score))

    score = score_numeric_metric(5, 20, 50, 75, 90)
    if score < 1 or score > 2:
        issues.append("Value 5 with p25=20 should score 1-2, got " + str(score))

    # Check 4: Level scoring
    levels = ["Bad", "OK", "Good", "Great", "Excellent", "Perfect"]
    score = score_level_metric("Perfect", levels)
    if score != 6:
        issues.append("Last level should score 6, got " + str(score))

    score = score_level_metric("Bad", levels)
    if score != 1:
        issues.append("First level should score 1, got " + str(score))

    # Check 5: Composite calculation
    dims = {"A": 4.0, "B": 2.0}
    weights = {"A": 0.5, "B": 0.5}
    composite = compute_composite_score(dims, weights)
    if abs(composite - 3.0) > 0.01:
        issues.append("Composite of 4.0*0.5 + 2.0*0.5 should be 3.0, got " + str(composite))

    # Check 6: Profile ordering
    good = generate_good_profile()
    mixed = generate_mixed_profile()
    poor = generate_poor_profile()

    good_avg = sum(good.values()) / len(good)
    mixed_avg = sum(mixed.values()) / len(mixed)
    poor_avg = sum(poor.values()) / len(poor)

    if not (good_avg > mixed_avg > poor_avg):
        issues.append(
            "Profile ordering wrong: good="
            + str(round(good_avg, 2))
            + " mixed=" + str(round(mixed_avg, 2))
            + " poor=" + str(round(poor_avg, 2))
        )

    # Check 7: Empty data handling
    result = compute_dimension_scores({})
    if result != {}:
        issues.append("Empty input should return empty dict")

    result = compute_composite_score({}, {})
    if result != 3.0:
        issues.append("Empty composite should return 3.0")

    # Check 8: Flags generation
    test_scores = {"Dim A": 1.5, "Dim B": 5.0}
    reds, greens = get_flags(test_scores)
    if len(reds) == 0:
        issues.append("Score 1.5 should generate a red flag")
    if len(greens) == 0:
        issues.append("Score 5.0 should generate a green flag")

    return issues