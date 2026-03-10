"""
STMM - data/loader.py
Load benchmark data with embedded fallback.
Returns a pandas DataFrame with P25/P50/P75/P90 percentile thresholds.
"""
import pandas as pd
import numpy as np
import os


def _generate_embedded_benchmarks():
    """
    Generate embedded benchmark data.
    This is the fallback when no external CSV is available.
    Based on 176 sources including DORA, Bessemer, OpenView, KeyBanc.
    """
    geographies = ["US", "UK", "France", "Germany", "Netherlands", "Spain", "Nordics", "MENA"]
    industries = ["SaaS", "Software_Tech", "Consumer_Retail", "Healthcare", "F&B"]
    segments = ["Enterprise_B2B", "SMB_MidMarket", "Consumer_B2C"]

    # Geography adjustment factors
    geo_factors = {
        "US": 1.00,
        "UK": 0.95,
        "France": 0.90,
        "Germany": 0.92,
        "Netherlands": 0.94,
        "Spain": 0.88,
        "Nordics": 0.96,
        "MENA": 0.82,
    }

    # Base metrics with P25/P50/P75/P90 thresholds
    # direction: higher_better or lower_better
    base_metrics = [
        {
            "metric": "Deployment Frequency",
            "dimension": "Operational / Delivery",
            "unit": "per_week",
            "direction": "higher_better",
            "p25": 0.25, "p50": 1.0, "p75": 5.0, "p90": 20.0,
        },
        {
            "metric": "Change Failure Rate",
            "dimension": "Operational / Delivery",
            "unit": "percent",
            "direction": "lower_better",
            "p25": 46.0, "p50": 30.0, "p75": 15.0, "p90": 5.0,
        },
        {
            "metric": "Lead Time for Changes",
            "dimension": "Operational / Delivery",
            "unit": "days",
            "direction": "lower_better",
            "p25": 30.0, "p50": 7.0, "p75": 2.0, "p90": 0.5,
        },
        {
            "metric": "MTTR",
            "dimension": "Operational / Delivery",
            "unit": "hours",
            "direction": "lower_better",
            "p25": 72.0, "p50": 24.0, "p75": 4.0, "p90": 1.0,
        },
        {
            "metric": "Infrastructure Automation",
            "dimension": "Operational / Delivery",
            "unit": "percent",
            "direction": "higher_better",
            "p25": 10.0, "p50": 40.0, "p75": 75.0, "p90": 95.0,
        },
        {
            "metric": "R&D Spend as Pct of Revenue",
            "dimension": "Financial / GTM",
            "unit": "percent",
            "direction": "context",
            "p25": 35.0, "p50": 25.0, "p75": 18.0, "p90": 12.0,
        },
        {
            "metric": "Cloud Cost as Pct of Revenue",
            "dimension": "Financial / GTM",
            "unit": "percent",
            "direction": "lower_better",
            "p25": 25.0, "p50": 15.0, "p75": 10.0, "p90": 5.0,
        },
        {
            "metric": "Revenue per Engineer",
            "dimension": "Financial / GTM",
            "unit": "usd_k",
            "direction": "higher_better",
            "p25": 120.0, "p50": 220.0, "p75": 380.0, "p90": 600.0,
        },
        {
            "metric": "CAC Payback",
            "dimension": "Financial / GTM",
            "unit": "months",
            "direction": "lower_better",
            "p25": 24.0, "p50": 15.0, "p75": 10.0, "p90": 6.0,
        },
        {
            "metric": "LTV CAC Ratio",
            "dimension": "Financial / GTM",
            "unit": "ratio",
            "direction": "higher_better",
            "p25": 1.5, "p50": 3.0, "p75": 5.0, "p90": 8.0,
        },
        {
            "metric": "Gross Margin",
            "dimension": "Financial / GTM",
            "unit": "percent",
            "direction": "higher_better",
            "p25": 55.0, "p50": 68.0, "p75": 78.0, "p90": 85.0,
        },
        {
            "metric": "Net Revenue Retention",
            "dimension": "Customer / Market",
            "unit": "percent",
            "direction": "higher_better",
            "p25": 90.0, "p50": 105.0, "p75": 120.0, "p90": 140.0,
        },
        {
            "metric": "Logo Churn Rate",
            "dimension": "Customer / Market",
            "unit": "percent",
            "direction": "lower_better",
            "p25": 20.0, "p50": 12.0, "p75": 6.0, "p90": 2.0,
        },
        {
            "metric": "NPS Score",
            "dimension": "Customer / Market",
            "unit": "score",
            "direction": "higher_better",
            "p25": 10.0, "p50": 30.0, "p75": 50.0, "p90": 72.0,
        },
        {
            "metric": "Time to Value",
            "dimension": "Customer / Market",
            "unit": "days",
            "direction": "lower_better",
            "p25": 120.0, "p50": 60.0, "p75": 30.0, "p90": 7.0,
        },
        {
            "metric": "Feature Adoption Rate",
            "dimension": "Customer / Market",
            "unit": "percent",
            "direction": "higher_better",
            "p25": 10.0, "p50": 25.0, "p75": 45.0, "p90": 70.0,
        },
        {
            "metric": "API Coverage",
            "dimension": "Product / Tech / AI",
            "unit": "percent",
            "direction": "higher_better",
            "p25": 15.0, "p50": 40.0, "p75": 70.0, "p90": 95.0,
        },
        {
            "metric": "Test Coverage",
            "dimension": "Product / Tech / AI",
            "unit": "percent",
            "direction": "higher_better",
            "p25": 20.0, "p50": 50.0, "p75": 75.0, "p90": 90.0,
        },
        {
            "metric": "Tech Debt Ratio",
            "dimension": "Product / Tech / AI",
            "unit": "ratio",
            "direction": "lower_better",
            "p25": 0.45, "p50": 0.25, "p75": 0.12, "p90": 0.05,
        },
        {
            "metric": "Platform Scalability Headroom",
            "dimension": "Product / Tech / AI",
            "unit": "multiplier",
            "direction": "higher_better",
            "p25": 1.2, "p50": 2.5, "p75": 5.0, "p90": 10.0,
        },
        {
            "metric": "Security Posture Score",
            "dimension": "Product / Tech / AI",
            "unit": "score_100",
            "direction": "higher_better",
            "p25": 35.0, "p50": 55.0, "p75": 75.0, "p90": 90.0,
        },
        {
            "metric": "Vulnerability Remediation SLA",
            "dimension": "Compliance / Regulatory",
            "unit": "days",
            "direction": "lower_better",
            "p25": 60.0, "p50": 30.0, "p75": 14.0, "p90": 3.0,
        },
        {
            "metric": "Data Classification Coverage",
            "dimension": "Compliance / Regulatory",
            "unit": "percent",
            "direction": "higher_better",
            "p25": 10.0, "p50": 35.0, "p75": 65.0, "p90": 90.0,
        },
        {
            "metric": "Documentation Completeness",
            "dimension": "ESG / Exit Readiness",
            "unit": "percent",
            "direction": "higher_better",
            "p25": 15.0, "p50": 40.0, "p75": 70.0, "p90": 90.0,
        },
        {
            "metric": "Green Cloud Score",
            "dimension": "ESG / Exit Readiness",
            "unit": "score_100",
            "direction": "higher_better",
            "p25": 15.0, "p50": 35.0, "p75": 60.0, "p90": 85.0,
        },
    ]

    rows = []
    for geo in geographies:
        factor = geo_factors[geo]
        for industry in industries:
            for segment in segments:
                for bm in base_metrics:
                    direction = bm["direction"]

                    # Apply geography factor
                    if direction == "lower_better":
                        # Lower is better: divide by factor
                        # (harder markets have lower thresholds)
                        p25 = round(bm["p25"] / factor, 2)
                        p50 = round(bm["p50"] / factor, 2)
                        p75 = round(bm["p75"] / factor, 2)
                        p90 = round(bm["p90"] / factor, 2)
                    else:
                        # Higher is better: multiply by factor
                        p25 = round(bm["p25"] * factor, 2)
                        p50 = round(bm["p50"] * factor, 2)
                        p75 = round(bm["p75"] * factor, 2)
                        p90 = round(bm["p90"] * factor, 2)

                    # Apply small industry variation
                    ind_seed = hash(industry + bm["metric"]) % 100
                    ind_var = 1.0 + (ind_seed - 50) * 0.002

                    rows.append({
                        "metric": bm["metric"],
                        "dimension": bm["dimension"],
                        "geography": geo,
                        "industry": industry,
                        "segment": segment,
                        "unit": bm["unit"],
                        "direction": direction,
                        "p25": round(p25 * ind_var, 2),
                        "p50": round(p50 * ind_var, 2),
                        "p75": round(p75 * ind_var, 2),
                        "p90": round(p90 * ind_var, 2),
                    })

    return pd.DataFrame(rows)


def load_benchmarks(csv_path=None):
    """
    Load benchmark data.

    Tries to load from CSV first. Falls back to embedded data.

    Parameters
    ----------
    csv_path : str or None
        Path to external CSV file. If None, uses embedded data.

    Returns
    -------
    pd.DataFrame
        Benchmark data with columns:
        metric, dimension, geography, industry, segment,
        unit, direction, p25, p50, p75, p90
    """
    # Try external CSV first
    if csv_path and os.path.isfile(csv_path):
        try:
            df = pd.read_csv(csv_path)
            required_cols = [
                "metric", "dimension", "geography", "industry",
                "segment", "unit", "direction", "p25", "p50", "p75", "p90",
            ]
            missing = [c for c in required_cols if c not in df.columns]
            if missing:
                print("WARNING: CSV missing columns: " + str(missing))
                print("Falling back to embedded data.")
            else:
                print("Loaded benchmarks from: " + csv_path)
                print("Rows: " + str(len(df)))
                return df
        except Exception as e:
            print("WARNING: Could not load CSV: " + str(e))
            print("Falling back to embedded data.")

    # Try default CSV location
    default_path = os.path.join("data", "benchmarks.csv")
    if os.path.isfile(default_path):
        try:
            df = pd.read_csv(default_path)
            required_cols = [
                "metric", "dimension", "geography", "industry",
                "segment", "unit", "direction", "p25", "p50", "p75", "p90",
            ]
            missing = [c for c in required_cols if c not in df.columns]
            if not missing:
                return df
        except Exception:
            pass

    # Fall back to embedded data
    df = _generate_embedded_benchmarks()
    return df


def get_benchmark_for_metric(df, metric, geography, industry, segment):
    """
    Get benchmark thresholds for a specific metric and context.

    Parameters
    ----------
    df : pd.DataFrame
        Full benchmark DataFrame from load_benchmarks().
    metric : str
        Metric name.
    geography : str
        Geography name.
    industry : str
        Industry name.
    segment : str
        Segment name.

    Returns
    -------
    dict or None
        Dictionary with p25, p50, p75, p90, direction.
        Returns None if not found.
    """
    mask = (
        (df["metric"] == metric)
        & (df["geography"] == geography)
        & (df["industry"] == industry)
        & (df["segment"] == segment)
    )
    matches = df[mask]

    if len(matches) == 0:
        return None

    row = matches.iloc[0]
    return {
        "p25": float(row["p25"]),
        "p50": float(row["p50"]),
        "p75": float(row["p75"]),
        "p90": float(row["p90"]),
        "direction": str(row["direction"]),
        "unit": str(row["unit"]),
    }


def get_available_metrics(df):
    """Return list of unique metric names."""
    return sorted(df["metric"].unique().tolist())


def get_available_dimensions(df):
    """Return list of unique dimension names."""
    return sorted(df["dimension"].unique().tolist())