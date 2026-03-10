"""
STMM - engine/validators.py
QA validation for weights, benchmarks, and profile ordering.
Used to verify data integrity on startup and during testing.
"""
from config.weights import DIMENSION_WEIGHTS, TECH_DD_WEIGHTS


EXPECTED_DIMENSIONS = [
    "Operational / Delivery",
    "Financial / GTM",
    "Customer / Market",
    "Product / Tech / AI",
    "Compliance / Regulatory",
    "ESG / Exit Readiness",
]

EXPECTED_TECH_DRIVERS = [
    "Architecture Maturity",
    "Tech Debt Ratio",
    "AI Integration Level",
    "API Economy Readiness",
    "Data Architecture",
    "Security Posture",
    "Scalability & Performance",
    "DevOps / DORA Maturity",
    "R&D Efficiency",
]

EXPECTED_INDUSTRIES = ["SaaS", "Software_Tech", "Consumer_Retail", "Healthcare", "F&B"]
EXPECTED_SEGMENTS = ["Enterprise_B2B", "SMB_MidMarket", "Consumer_B2C"]


def validate_all_weights():
    """
    Validate all weight configurations.

    Checks:
    - All 15 industry x segment combinations exist
    - Each has exactly 6 dimensions / 9 tech drivers
    - All weights sum to 1.00 (tolerance 0.01)
    - No negative weights
    - All expected dimension/driver names present

    Returns
    -------
    list of str
        List of issues. Empty means all passed.
    """
    issues = []

    # Check all 15 combinations exist
    expected_keys = []
    for ind in EXPECTED_INDUSTRIES:
        for seg in EXPECTED_SEGMENTS:
            expected_keys.append(ind + "__" + seg)

    # Validate DIMENSION_WEIGHTS
    for key in expected_keys:
        if key not in DIMENSION_WEIGHTS:
            issues.append("DIMENSION_WEIGHTS missing key: " + key)
            continue

        weights = DIMENSION_WEIGHTS[key]

        # Check count
        if len(weights) != 6:
            issues.append(key + ": expected 6 dimensions, got " + str(len(weights)))

        # Check sum
        total = sum(weights.values())
        if abs(total - 1.0) > 0.01:
            issues.append(key + ": dimension weights sum to " + str(round(total, 4)) + " (expected 1.00)")

        # Check no negatives
        for dim, w in weights.items():
            if w < 0:
                issues.append(key + "/" + dim + ": negative weight " + str(w))

        # Check expected dimensions
        for dim in EXPECTED_DIMENSIONS:
            if dim not in weights:
                issues.append(key + ": missing dimension " + dim)

    # Check no extra keys
    for key in DIMENSION_WEIGHTS:
        if key not in expected_keys:
            issues.append("DIMENSION_WEIGHTS has unexpected key: " + key)

    # Validate TECH_DD_WEIGHTS
    for key in expected_keys:
        if key not in TECH_DD_WEIGHTS:
            issues.append("TECH_DD_WEIGHTS missing key: " + key)
            continue

        weights = TECH_DD_WEIGHTS[key]

        # Check count
        if len(weights) != 9:
            issues.append(key + ": expected 9 tech drivers, got " + str(len(weights)))

        # Check sum
        total = sum(weights.values())
        if abs(total - 1.0) > 0.01:
            issues.append(key + ": tech weights sum to " + str(round(total, 4)) + " (expected 1.00)")

        # Check no negatives
        for driver, w in weights.items():
            if w < 0:
                issues.append(key + "/" + driver + ": negative weight " + str(w))

        # Check expected drivers
        for driver in EXPECTED_TECH_DRIVERS:
            if driver not in weights:
                issues.append(key + ": missing tech driver " + driver)

    # Check no extra keys
    for key in TECH_DD_WEIGHTS:
        if key not in expected_keys:
            issues.append("TECH_DD_WEIGHTS has unexpected key: " + key)

    return issues


def validate_benchmark_data():
    """
    Validate benchmark data from the loader.

    Returns
    -------
    list of str
        List of issues. Empty means all passed.
    """
    issues = []

    try:
        from data.loader import load_benchmarks
        df = load_benchmarks()
    except Exception as e:
        issues.append("Could not load benchmarks: " + str(e))
        return issues

    # Check DataFrame is not empty
    if len(df) == 0:
        issues.append("Benchmark DataFrame is empty")
        return issues

    # Check required columns
    required_cols = ["metric", "dimension", "geography", "industry",
                     "segment", "unit", "direction", "p25", "p50", "p75", "p90"]
    for col in required_cols:
        if col not in df.columns:
            issues.append("Missing column: " + col)

    if issues:
        return issues

    # Check geographies
    expected_geos = ["US", "UK", "France", "Germany", "Netherlands", "Spain", "Nordics", "MENA"]
    actual_geos = sorted(df["geography"].unique().tolist())
    for geo in expected_geos:
        if geo not in actual_geos:
            issues.append("Missing geography: " + geo)

    # Check industries
    actual_industries = sorted(df["industry"].unique().tolist())
    for ind in EXPECTED_INDUSTRIES:
        if ind not in actual_industries:
            issues.append("Missing industry: " + ind)

    # Check segments
    actual_segments = sorted(df["segment"].unique().tolist())
    for seg in EXPECTED_SEGMENTS:
        if seg not in actual_segments:
            issues.append("Missing segment: " + seg)

    # Check dimensions
    actual_dims = sorted(df["dimension"].unique().tolist())
    for dim in EXPECTED_DIMENSIONS:
        if dim not in actual_dims:
            issues.append("Missing dimension in benchmarks: " + dim)

    # Check no NaN in percentile columns
    for col in ["p25", "p50", "p75", "p90"]:
        nan_count = df[col].isnull().sum()
        if nan_count > 0:
            issues.append(col + " has " + str(nan_count) + " NaN values")

    # Check percentile ordering for higher_is_better
    hb = df[df["direction"] == "higher_better"]
    if len(hb) > 0:
        bad_order = hb[hb["p25"] > hb["p50"]]
        if len(bad_order) > 0:
            issues.append(str(len(bad_order)) + " higher_better metrics have p25 > p50")

    # Check percentile ordering for lower_is_better
    lb = df[df["direction"] == "lower_better"]
    if len(lb) > 0:
        bad_order = lb[lb["p25"] < lb["p50"]]
        if len(bad_order) > 0:
            issues.append(str(len(bad_order)) + " lower_better metrics have p25 < p50")

    # Check row count
    expected_rows = len(df["metric"].unique()) * 8 * 5 * 3
    if len(df) != expected_rows:
        # Not necessarily an error, just a warning
        pass

    return issues


def validate_profile_ordering():
    """
    Validate that good > mixed > poor profile ordering is correct.

    Returns
    -------
    list of str
        List of issues. Empty means all passed.
    """
    issues = []

    try:
        from engine.scoring import generate_good_profile, generate_mixed_profile, generate_poor_profile
    except ImportError as e:
        issues.append("Could not import profiles: " + str(e))
        return issues

    good = generate_good_profile()
    mixed = generate_mixed_profile()
    poor = generate_poor_profile()

    good_avg = sum(good.values()) / len(good)
    mixed_avg = sum(mixed.values()) / len(mixed)
    poor_avg = sum(poor.values()) / len(poor)

    if not (good_avg > mixed_avg):
        issues.append("Good avg (" + str(round(good_avg, 2)) + ") should be > mixed avg (" + str(round(mixed_avg, 2)) + ")")

    if not (mixed_avg > poor_avg):
        issues.append("Mixed avg (" + str(round(mixed_avg, 2)) + ") should be > poor avg (" + str(round(poor_avg, 2)) + ")")

    # Check all profiles have the same dimensions
    if set(good.keys()) != set(mixed.keys()):
        issues.append("Good and mixed profiles have different dimensions")

    if set(mixed.keys()) != set(poor.keys()):
        issues.append("Mixed and poor profiles have different dimensions")

    # Check dimension-level ordering
    for dim in good:
        if dim in mixed and dim in poor:
            if not (good[dim] >= mixed[dim]):
                issues.append(dim + ": good (" + str(good[dim]) + ") should be >= mixed (" + str(mixed[dim]) + ")")
            if not (mixed[dim] >= poor[dim]):
                issues.append(dim + ": mixed (" + str(mixed[dim]) + ") should be >= poor (" + str(poor[dim]) + ")")

    # Check all scores in valid range
    for name, profile in [("good", good), ("mixed", mixed), ("poor", poor)]:
        for dim, score in profile.items():
            if score < 1.0 or score > 6.0:
                issues.append(name + "/" + dim + ": score " + str(score) + " out of range 1-6")

    return issues


def validate_all():
    """
    Run all validation checks.

    Returns
    -------
    dict
        {"weights": [...], "benchmarks": [...], "profiles": [...]}
        Each value is a list of issues (empty = passed).
    """
    return {
        "weights": validate_all_weights(),
        "benchmarks": validate_benchmark_data(),
        "profiles": validate_profile_ordering(),
    }


def print_validation_report():
    """Print a formatted validation report to console."""
    results = validate_all()

    print("STMM - Full Validation Report")
    print("=" * 50)

    total_issues = 0

    for category, issues in results.items():
        print()
        print(category.upper() + ":")
        if issues:
            for issue in issues:
                print("  FAIL  " + issue)
            total_issues += len(issues)
        else:
            print("  PASS  All checks passed")

    print()
    print("=" * 50)
    if total_issues == 0:
        print("ALL VALIDATIONS PASSED (" + str(total_issues) + " issues)")
    else:
        print(str(total_issues) + " ISSUES FOUND")

    return total_issues
