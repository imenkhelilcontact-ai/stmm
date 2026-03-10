# STMM - visuals/radar_global.py
# Plotly radar chart generators for global DD view.
# Creates radar charts with P25/P50/P75/P90 benchmark rings.
# Compatible with Plotly 6.x (uses rgba colors).

import plotly.graph_objects as go
from config.palette import Colors, DIMENSION_COLORS, SCORE_COLORS

DIMENSION_ORDER = [
    "Operational / Delivery",
    "Financial / GTM",
    "Customer / Market",
    "Product / Tech / AI",
    "Compliance / Regulatory",
    "ESG / Exit Readiness",
]

SHORT_LABELS = {
    "Operational / Delivery": "Operational",
    "Financial / GTM": "Financial",
    "Customer / Market": "Customer",
    "Product / Tech / AI": "Product/Tech",
    "Compliance / Regulatory": "Compliance",
    "ESG / Exit Readiness": "ESG/Exit",
}


def _hex_to_rgba(hex_color, alpha=1.0):
    """Convert hex color to rgba string for Plotly 6.x compatibility."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 6:
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
    else:
        r, g, b = 0, 0, 0
    return "rgba(" + str(r) + "," + str(g) + "," + str(b) + "," + str(alpha) + ")"


def _get_ordered_values(scores_dict, dims=None):
    if dims is None:
        dims = DIMENSION_ORDER
    values = [scores_dict.get(d, 3.0) for d in dims]
    values.append(values[0])
    return values


def _get_theta_labels(dims=None):
    if dims is None:
        dims = DIMENSION_ORDER
    labels = [SHORT_LABELS.get(d, d) for d in dims]
    labels.append(labels[0])
    return labels


def _base_layout(title, height=500):
    return dict(
        title=dict(
            text=title,
            font=dict(size=14, color=Colors.TEXT, family="Inter, sans-serif"),
            x=0.0,
            xanchor="left",
        ),
        paper_bgcolor=Colors.BACKGROUND,
        plot_bgcolor=Colors.CARD,
        font=dict(family="Inter, sans-serif", color=Colors.TEXT, size=11),
        margin=dict(l=80, r=80, t=60, b=60),
        height=height,
        polar=dict(
            bgcolor=Colors.CARD,
            radialaxis=dict(
                visible=True,
                range=[0, 5],
                tickvals=[1, 2, 3, 4, 5, 6],
                ticktext=["1", "2", "3", "4", "5", "6"],
                tickfont=dict(size=8, color=Colors.TEXT),
                gridcolor="#E0E0E0",
                linecolor="#E0E0E0",
            ),
            angularaxis=dict(
                tickfont=dict(size=10, color=Colors.TEXT),
                gridcolor="#E0E0E0",
                linecolor="#E0E0E0",
            ),
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(size=9, color=Colors.TEXT),
        ),
    )


def _add_benchmark_rings(fig, theta_labels):
    p25_values = [2.0] * len(theta_labels)
    fig.add_trace(go.Scatterpolar(
        r=p25_values, theta=theta_labels,
        fill=None, mode="lines",
        line=dict(color=SCORE_COLORS[2], width=1, dash="dot"),
        name="P25", opacity=0.4,
        hovertemplate="P25: 2.0<extra></extra>",
    ))
    p50_values = [3.0] * len(theta_labels)
    fig.add_trace(go.Scatterpolar(
        r=p50_values, theta=theta_labels,
        fill=None, mode="lines",
        line=dict(color=SCORE_COLORS[3], width=1.5, dash="dash"),
        name="P50", opacity=0.5,
        hovertemplate="P50: 3.0<extra></extra>",
    ))
    p75_values = [4.0] * len(theta_labels)
    fig.add_trace(go.Scatterpolar(
        r=p75_values, theta=theta_labels,
        fill=None, mode="lines",
        line=dict(color=SCORE_COLORS[4], width=1, dash="dot"),
        name="P75", opacity=0.4,
        hovertemplate="P75: 4.0<extra></extra>",
    ))
    p90_values = [5.0] * len(theta_labels)
    fig.add_trace(go.Scatterpolar(
        r=p90_values, theta=theta_labels,
        fill=None, mode="lines",
        line=dict(color=SCORE_COLORS[5], width=1, dash="dot"),
        name="P90", opacity=0.4,
        hovertemplate="P90: 5.0<extra></extra>",
    ))


def create_global_dd_radar(
    dimension_scores,
    title="Global DD Radar",
    height=500,
    show_benchmarks=True,
    fill=True,
    color=None,
):
    """Create a single-company radar chart with optional benchmark rings."""
    if not dimension_scores:
        fig = go.Figure()
        fig.update_layout(**_base_layout("No data available", height=300))
        return fig

    theta = _get_theta_labels()
    values = _get_ordered_values(dimension_scores)

    fig = go.Figure()

    if show_benchmarks:
        _add_benchmark_rings(fig, theta)

    line_color = color if color else Colors.PRODUCT_TECH
    fill_rgba = _hex_to_rgba(line_color, 0.12) if fill else None

    fig.add_trace(go.Scatterpolar(
        r=values, theta=theta,
        fill="toself" if fill else None,
        fillcolor=fill_rgba,
        mode="lines+markers",
        line=dict(color=line_color, width=2.5),
        marker=dict(size=6, color=line_color),
        name="Company Score",
        hovertemplate="%{theta}: %{r:.2f}<extra></extra>",
    ))

    fig.update_layout(**_base_layout(title, height))
    return fig


def create_dual_radar(
    company_scores,
    benchmark_scores=None,
    company_name="Company",
    benchmark_name="P50 Benchmark",
    title="Company vs Benchmark",
    height=500,
):
    """Create a dual radar chart comparing company to benchmark."""
    if not company_scores:
        fig = go.Figure()
        fig.update_layout(**_base_layout("No data available", height=300))
        return fig

    if benchmark_scores is None:
        benchmark_scores = {d: 3.0 for d in DIMENSION_ORDER}

    theta = _get_theta_labels()
    company_values = _get_ordered_values(company_scores)
    benchmark_values = _get_ordered_values(benchmark_scores)

    fig = go.Figure()

    _add_benchmark_rings(fig, theta)

    # Benchmark trace
    fig.add_trace(go.Scatterpolar(
        r=benchmark_values, theta=theta,
        fill="toself",
        fillcolor=_hex_to_rgba(Colors.SCORE_3, 0.08),
        mode="lines+markers",
        line=dict(color=Colors.SCORE_3, width=2, dash="dash"),
        marker=dict(size=5, color=Colors.SCORE_3),
        name=benchmark_name,
        hovertemplate=benchmark_name + "<br>%{theta}: %{r:.2f}<extra></extra>",
    ))

    # Company trace
    fig.add_trace(go.Scatterpolar(
        r=company_values, theta=theta,
        fill="toself",
        fillcolor=_hex_to_rgba(Colors.PRODUCT_TECH, 0.12),
        mode="lines+markers",
        line=dict(color=Colors.PRODUCT_TECH, width=2.5),
        marker=dict(size=6, color=Colors.PRODUCT_TECH),
        name=company_name,
        hovertemplate=company_name + "<br>%{theta}: %{r:.2f}<extra></extra>",
    ))

    fig.update_layout(**_base_layout(title, height))
    return fig


def create_comparison_radar(
    profiles,
    title="Profile Comparison",
    height=500,
    show_benchmarks=True,
):
    """Create a radar chart comparing multiple profiles.

    Parameters
    ----------
    profiles : dict
        Key = profile name, value = dict of dimension scores.
    """
    if not profiles:
        fig = go.Figure()
        fig.update_layout(**_base_layout("No data available", height=300))
        return fig

    theta = _get_theta_labels()
    fig = go.Figure()

    if show_benchmarks:
        _add_benchmark_rings(fig, theta)

    profile_colors = [
        Colors.PRODUCT_TECH,
        Colors.FINANCIAL_GTM,
        Colors.COMPLIANCE,
        Colors.CUSTOMER_MARKET,
        Colors.OPERATIONAL,
        Colors.ESG_EXIT,
    ]

    for idx, (name, scores) in enumerate(profiles.items()):
        values = _get_ordered_values(scores)
        color = profile_colors[idx % len(profile_colors)]

        fig.add_trace(go.Scatterpolar(
            r=values, theta=theta,
            fill="toself",
            fillcolor=_hex_to_rgba(color, 0.07),
            mode="lines+markers",
            line=dict(color=color, width=2),
            marker=dict(size=5, color=color),
            name=name,
            hovertemplate=name + "<br>%{theta}: %{r:.2f}<extra></extra>",
        ))

    fig.update_layout(**_base_layout(title, height))
    return fig


def create_tech_dd_radar(
    driver_scores,
    benchmark_scores=None,
    title="Tech DD Sub-Driver Radar",
    height=480,
):
    """Create a radar chart for 9 tech DD sub-drivers."""
    if not driver_scores:
        fig = go.Figure()
        fig.update_layout(**_base_layout("No data available", height=300))
        return fig

    drivers = list(driver_scores.keys())
    short_drivers = []
    for d in drivers:
        if len(d) > 15:
            words = d.split()
            short_drivers.append(" ".join(words[:2]))
        else:
            short_drivers.append(d)

    values = [driver_scores[d] for d in drivers]
    values.append(values[0])
    labels = short_drivers + [short_drivers[0]]

    fig = go.Figure()

    # P50 ring
    p50_ring = [3.0] * len(labels)
    fig.add_trace(go.Scatterpolar(
        r=p50_ring, theta=labels,
        fill=None, mode="lines",
        line=dict(color=Colors.SCORE_3, width=1.5, dash="dash"),
        name="P50", opacity=0.5,
    ))

    if benchmark_scores:
        bm_values = [benchmark_scores.get(d, 3.0) for d in drivers]
        bm_values.append(bm_values[0])
        fig.add_trace(go.Scatterpolar(
            r=bm_values, theta=labels,
            fill="toself",
            fillcolor=_hex_to_rgba(Colors.SCORE_3, 0.08),
            mode="lines+markers",
            line=dict(color=Colors.SCORE_3, width=1.5, dash="dash"),
            marker=dict(size=4, color=Colors.SCORE_3),
            name="Benchmark",
        ))

    # Company scores
    fig.add_trace(go.Scatterpolar(
        r=values, theta=labels,
        fill="toself",
        fillcolor=_hex_to_rgba(Colors.PRODUCT_TECH, 0.12),
        mode="lines+markers",
        line=dict(color=Colors.PRODUCT_TECH, width=2.5),
        marker=dict(size=6, color=Colors.PRODUCT_TECH),
        name="Company",
        hovertemplate="%{theta}: %{r:.2f}<extra></extra>",
    ))

    layout = _base_layout(title, height)
    layout["polar"]["radialaxis"]["range"] = [0, 6]
    fig.update_layout(**layout)
    return fig


def validate_radar_generators():
    """Run QA checks. Returns list of issues (empty = pass)."""
    issues = []

    # Test 1: Empty data
    try:
        fig = create_global_dd_radar({})
        if not isinstance(fig, go.Figure):
            issues.append("global_radar: empty data did not return Figure")
    except Exception as e:
        issues.append("global_radar empty: " + str(e))

    # Test 2: Valid data
    try:
        from engine.scoring import generate_mixed_profile
        profile = generate_mixed_profile()
        fig = create_global_dd_radar(profile)
        if not fig.data:
            issues.append("global_radar: valid data produced empty figure")
    except Exception as e:
        issues.append("global_radar valid: " + str(e))

    # Test 3: Dual radar
    try:
        from engine.scoring import generate_mixed_profile
        profile = generate_mixed_profile()
        fig = create_dual_radar(profile)
        if not isinstance(fig, go.Figure):
            issues.append("dual_radar: did not return Figure")
    except Exception as e:
        issues.append("dual_radar: " + str(e))

    # Test 4: Comparison radar
    try:
        from engine.scoring import generate_good_profile, generate_mixed_profile, generate_poor_profile
        profiles = {
            "Good": generate_good_profile(),
            "Mixed": generate_mixed_profile(),
            "Poor": generate_poor_profile(),
        }
        fig = create_comparison_radar(profiles)
        if not isinstance(fig, go.Figure):
            issues.append("comparison_radar: did not return Figure")
    except Exception as e:
        issues.append("comparison_radar: " + str(e))

    # Test 5: Tech DD radar
    try:
        from engine.scoring import generate_tech_dd_profile
        tech = generate_tech_dd_profile("mixed")
        fig = create_tech_dd_radar(tech)
        if not isinstance(fig, go.Figure):
            issues.append("tech_dd_radar: did not return Figure")
    except Exception as e:
        issues.append("tech_dd_radar: " + str(e))

    # Test 6: Empty comparison radar
    try:
        fig = create_comparison_radar({})
        if not isinstance(fig, go.Figure):
            issues.append("comparison_radar empty: did not return Figure")
    except Exception as e:
        issues.append("comparison_radar empty: " + str(e))

    # Test 7: hex_to_rgba function
    try:
        result = _hex_to_rgba("#4A3D8F", 0.5)
        if not result.startswith("rgba("):
            issues.append("hex_to_rgba: did not return rgba format")
    except Exception as e:
        issues.append("hex_to_rgba: " + str(e))

    return issues
