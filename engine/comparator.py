"""
STMM - engine/comparator.py
Cross-comparison matrix builders for geography, segment, and industry views.
Used by Page 3 (Cross Comparison) and Page 4 (IC Briefing).
"""
from config.palette import Colors, DIMENSION_COLORS, SCORE_COLORS
from config.weights import DIMENSION_WEIGHTS, TECH_DD_WEIGHTS
from engine.scoring import (
    compute_composite_score,
    compute_tech_composite,
    generate_good_profile,
    generate_mixed_profile,
    generate_poor_profile,
    generate_tech_dd_profile,
    get_rating_band,
)

GEO_FACTORS = {
    "US": 1.00, "UK": 0.95, "France": 0.90, "Germany": 0.92,
    "Netherlands": 0.94, "Spain": 0.88, "Nordics": 0.96, "MENA": 0.82,
}

GEOGRAPHIES = list(GEO_FACTORS.keys())
INDUSTRIES = ["SaaS", "Software_Tech", "Consumer_Retail", "Healthcare", "F&B"]
SEGMENTS = ["Enterprise_B2B", "SMB_MidMarket", "Consumer_B2C"]

DIMENSIONS = [
    "Operational / Delivery", "Financial / GTM", "Customer / Market",
    "Product / Tech / AI", "Compliance / Regulatory", "ESG / Exit Readiness",
]

TECH_DD_DRIVERS = [
    "Architecture Maturity", "Tech Debt Ratio", "AI Integration Level",
    "API Economy Readiness", "Data Architecture", "Security Posture",
    "Scalability & Performance", "DevOps / DORA Maturity", "R&D Efficiency",
]


def _apply_geo_variation(base_profile, geography):
    factor = GEO_FACTORS.get(geography, 1.0)
    adjusted = {}
    for dim, score in base_profile.items():
        seed = hash(dim + geography) % 100
        variation = (seed - 50) * 0.01
        new_score = score * factor + variation
        adjusted[dim] = round(max(1.0, min(6.0, new_score)), 2)
    return adjusted


def _apply_segment_variation(base_profile, segment):
    adjustments = {
        "Enterprise_B2B": {
            "Operational / Delivery": 0.1, "Financial / GTM": 0.0,
            "Customer / Market": -0.1, "Product / Tech / AI": 0.1,
            "Compliance / Regulatory": 0.2, "ESG / Exit Readiness": 0.1,
        },
        "SMB_MidMarket": {
            "Operational / Delivery": 0.0, "Financial / GTM": 0.1,
            "Customer / Market": 0.0, "Product / Tech / AI": 0.0,
            "Compliance / Regulatory": 0.0, "ESG / Exit Readiness": 0.0,
        },
        "Consumer_B2C": {
            "Operational / Delivery": -0.1, "Financial / GTM": 0.0,
            "Customer / Market": 0.2, "Product / Tech / AI": 0.1,
            "Compliance / Regulatory": -0.1, "ESG / Exit Readiness": -0.1,
        },
    }
    seg_adj = adjustments.get(segment, {})
    adjusted = {}
    for dim, score in base_profile.items():
        adj = seg_adj.get(dim, 0.0)
        adjusted[dim] = round(max(1.0, min(6.0, score + adj)), 2)
    return adjusted


def _apply_industry_variation(base_profile, industry):
    adjustments = {
        "SaaS": {
            "Operational / Delivery": 0.2, "Financial / GTM": 0.1,
            "Customer / Market": 0.1, "Product / Tech / AI": 0.3,
            "Compliance / Regulatory": 0.0, "ESG / Exit Readiness": 0.0,
        },
        "Software_Tech": {
            "Operational / Delivery": 0.1, "Financial / GTM": 0.0,
            "Customer / Market": 0.0, "Product / Tech / AI": 0.2,
            "Compliance / Regulatory": 0.0, "ESG / Exit Readiness": 0.0,
        },
        "Consumer_Retail": {
            "Operational / Delivery": 0.0, "Financial / GTM": 0.1,
            "Customer / Market": 0.2, "Product / Tech / AI": -0.1,
            "Compliance / Regulatory": -0.1, "ESG / Exit Readiness": 0.1,
        },
        "Healthcare": {
            "Operational / Delivery": 0.0, "Financial / GTM": -0.1,
            "Customer / Market": 0.0, "Product / Tech / AI": 0.1,
            "Compliance / Regulatory": 0.3, "ESG / Exit Readiness": 0.1,
        },
        "F&B": {
            "Operational / Delivery": -0.1, "Financial / GTM": 0.0,
            "Customer / Market": 0.1, "Product / Tech / AI": -0.2,
            "Compliance / Regulatory": -0.1, "ESG / Exit Readiness": 0.0,
        },
    }
    ind_adj = adjustments.get(industry, {})
    adjusted = {}
    for dim, score in base_profile.items():
        adj = ind_adj.get(dim, 0.0)
        adjusted[dim] = round(max(1.0, min(6.0, score + adj)), 2)
    return adjusted


def build_cross_geography_matrix(base_profile=None, industry="SaaS", segment="Enterprise_B2B"):
    if base_profile is None:
        base_profile = generate_mixed_profile()
    result = {}
    for geo in GEOGRAPHIES:
        result[geo] = _apply_geo_variation(base_profile, geo)
    return result


def build_cross_geography_composites(base_profile=None, industry="SaaS", segment="Enterprise_B2B"):
    matrix = build_cross_geography_matrix(base_profile, industry, segment)
    weight_key = industry + "__" + segment
    weights = DIMENSION_WEIGHTS.get(weight_key, {})
    result = {}
    for geo, dim_scores in matrix.items():
        result[geo] = compute_composite_score(dim_scores, weights)
    return result


def build_cross_segment_matrix(base_profile=None, industry="SaaS", geography="US"):
    if base_profile is None:
        base_profile = generate_mixed_profile()
    geo_adjusted = _apply_geo_variation(base_profile, geography)
    result = {}
    for seg in SEGMENTS:
        result[seg] = _apply_segment_variation(geo_adjusted, seg)
    return result


def build_cross_industry_matrix(base_profile=None, segment="Enterprise_B2B", geography="US"):
    if base_profile is None:
        base_profile = generate_mixed_profile()
    geo_adjusted = _apply_geo_variation(base_profile, geography)
    result = {}
    for ind in INDUSTRIES:
        result[ind] = _apply_industry_variation(geo_adjusted, ind)
    return result


def build_tech_dd_heatmap(base_tech_profile=None, comparison_axis="geography",
                          industry="SaaS", segment="Enterprise_B2B", geography="US"):
    if base_tech_profile is None:
        base_tech_profile = generate_tech_dd_profile("mixed")
    result = {}
    if comparison_axis == "geography":
        for geo in GEOGRAPHIES:
            factor = GEO_FACTORS.get(geo, 1.0)
            adjusted = {}
            for driver, score in base_tech_profile.items():
                seed = hash(driver + geo) % 100
                variation = (seed - 50) * 0.01
                adjusted[driver] = round(max(1.0, min(6.0, score * factor + variation)), 2)
            result[geo] = adjusted
    elif comparison_axis == "segment":
        for seg in SEGMENTS:
            adjusted = {}
            for driver, score in base_tech_profile.items():
                seed = hash(driver + seg) % 100
                variation = (seed - 50) * 0.015
                adjusted[driver] = round(max(1.0, min(6.0, score + variation)), 2)
            result[seg] = adjusted
    elif comparison_axis == "industry":
        industry_tech_adj = {"SaaS": 0.3, "Software_Tech": 0.2, "Consumer_Retail": -0.1, "Healthcare": 0.1, "F&B": -0.2}
        for ind in INDUSTRIES:
            adj = industry_tech_adj.get(ind, 0.0)
            adjusted = {}
            for driver, score in base_tech_profile.items():
                seed = hash(driver + ind) % 100
                variation = (seed - 50) * 0.01
                adjusted[driver] = round(max(1.0, min(6.0, score + adj + variation)), 2)
            result[ind] = adjusted
    return result


def build_bullet_chart_data(dimension_scores, industry="SaaS", segment="Enterprise_B2B"):
    if not dimension_scores:
        return []
    benchmark_scores = {
        "Operational / Delivery": {"p25": 2.0, "p50": 3.0, "p75": 4.0, "p90": 5.0},
        "Financial / GTM": {"p25": 2.0, "p50": 3.0, "p75": 4.0, "p90": 5.0},
        "Customer / Market": {"p25": 2.0, "p50": 3.0, "p75": 4.0, "p90": 5.0},
        "Product / Tech / AI": {"p25": 1.8, "p50": 2.8, "p75": 3.8, "p90": 4.8},
        "Compliance / Regulatory": {"p25": 1.8, "p50": 2.8, "p75": 3.8, "p90": 5.0},
        "ESG / Exit Readiness": {"p25": 1.5, "p50": 2.5, "p75": 3.5, "p90": 4.5},
    }
    industry_offsets = {
        "SaaS": {"Product / Tech / AI": 0.2, "Operational / Delivery": 0.1},
        "Healthcare": {"Compliance / Regulatory": 0.3},
        "Consumer_Retail": {"Customer / Market": 0.2},
        "F&B": {"Operational / Delivery": -0.1},
        "Software_Tech": {"Product / Tech / AI": 0.1},
    }
    offsets = industry_offsets.get(industry, {})
    result = []
    for dim, actual in dimension_scores.items():
        bm = benchmark_scores.get(dim, {"p25": 2.0, "p50": 3.0, "p75": 4.0, "p90": 5.0})
        offset = offsets.get(dim, 0.0)
        result.append({
            "name": dim, "actual": actual,
            "p25": round(bm["p25"] + offset, 2), "p50": round(bm["p50"] + offset, 2),
            "p75": round(bm["p75"] + offset, 2), "p90": round(bm["p90"] + offset, 2),
        })
    return result


def build_tech_dd_bullet_data(driver_scores, industry="SaaS", segment="Enterprise_B2B"):
    if not driver_scores:
        return []
    result = []
    for driver, actual in driver_scores.items():
        result.append({"name": driver, "actual": actual, "p25": 2.0, "p50": 3.0, "p75": 4.0, "p90": 5.0})
    return result


def build_comparison_summary(base_profile=None, industry="SaaS", segment="Enterprise_B2B", geography="US"):
    if base_profile is None:
        base_profile = generate_mixed_profile()
    return {
        "geography_matrix": build_cross_geography_matrix(base_profile, industry, segment),
        "segment_matrix": build_cross_segment_matrix(base_profile, industry, geography),
        "industry_matrix": build_cross_industry_matrix(base_profile, segment, geography),
        "geo_composites": build_cross_geography_composites(base_profile, industry, segment),
        "bullet_data": build_bullet_chart_data(base_profile, industry, segment),
    }


def validate_comparator():
    issues = []
    geo_matrix = build_cross_geography_matrix()
    if len(geo_matrix) != 8:
        issues.append("Geo matrix should have 8 entries, got " + str(len(geo_matrix)))
    for geo, scores in geo_matrix.items():
        if len(scores) != 6:
            issues.append(geo + " should have 6 dimensions")
        for dim, score in scores.items():
            if score < 1.0 or score > 6.0:
                issues.append(geo + "/" + dim + " score out of range: " + str(score))
    seg_matrix = build_cross_segment_matrix()
    if len(seg_matrix) != 3:
        issues.append("Segment matrix should have 3 entries")
    ind_matrix = build_cross_industry_matrix()
    if len(ind_matrix) != 5:
        issues.append("Industry matrix should have 5 entries")
    for axis in ["geography", "segment", "industry"]:
        heatmap = build_tech_dd_heatmap(comparison_axis=axis)
        if len(heatmap) == 0:
            issues.append("Tech DD heatmap empty for: " + axis)
        for key, drivers in heatmap.items():
            if len(drivers) != 9:
                issues.append(key + " should have 9 drivers")
    profile = generate_mixed_profile()
    bullets = build_bullet_chart_data(profile)
    if len(bullets) != 6:
        issues.append("Bullet data should have 6 entries")
    empty_bullets = build_bullet_chart_data({})
    if empty_bullets != []:
        issues.append("Empty bullet data should return empty list")
    composites = build_cross_geography_composites()
    if len(composites) != 8:
        issues.append("Composites should have 8 entries")
    for geo, comp in composites.items():
        if comp < 1.0 or comp > 6.0:
            issues.append(geo + " composite out of range: " + str(comp))
    return issues
