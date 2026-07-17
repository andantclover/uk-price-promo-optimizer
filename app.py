"""
UK Price-Promo Optimizer — Illustrative Mockup
------------------------------------------------
A Streamlit mockup of the price-promotion optimization tool described in the
Energizer UK proposal. All data is randomly generated (seeded, so it's
reproducible) — this is a UX/logic demo, not a production model.

Run with:
    streamlit run app.py
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------------------
# CONFIG / DUMMY DATA MODEL
# ----------------------------------------------------------------------------

st.set_page_config(
    page_title="UK Price-Promo Optimizer",
    page_icon="🔋",
    layout="wide",
)

RETAILERS = ["Tesco", "Sainsbury's", "Asda", "Morrisons", "Boots", "Amazon"]

# Segment -> list of cell sizes (from Energizer's UK portfolio structure)
SEGMENTS = {
    "Premium Alkaline": ["9V", "AA", "AAA", "C", "D"],
    "Price Alkaline": ["9V", "AA", "AAA", "C", "D"],
    "Carbon Zinc": ["9V", "AA", "AAA", "C", "D"],
    "Lithium": ["Total", "9V", "AA", "AAA"],
    "Rechargeable": ["9V", "AA", "AAA", "C", "D"],
    "Watch/Electronic": ["2016", "2025", "2032", "303/357"],
    "Hearing Aid": ["312"],
    "Photo": ["123"],
}

# Product line name used per segment
LINE_NAME = {
    "Premium Alkaline": "Energizer MAX",
    "Price Alkaline": "Energizer Power Seal",
    "Carbon Zinc": "Energizer Zinc Carbon",
    "Lithium": "Energizer Ultimate Lithium",
    "Rechargeable": "Energizer Recharge",
    "Watch/Electronic": "Energizer Watch/Electronic",
    "Hearing Aid": "Energizer Hearing Aid",
    "Photo": "Energizer Photo",
}

# Typical UK retail pack sizes per cell size (kept small: "a few SKUs" per cell)
PACK_OPTIONS = {
    "9V": [2, 4],
    "AA": [4, 8],
    "AAA": [4, 8],
    "C": [2, 4],
    "D": [2, 4],
    "Total": [1],
    "2016": [2],
    "2025": [2],
    "2032": [2],
    "303/357": [8],
    "312": [8],
    "123": [2],
}

# Indicative base unit price (£) per pack, by segment tier — dummy figures
BASE_UNIT_PRICE = {
    "Premium Alkaline": 5.50,
    "Price Alkaline": 3.20,
    "Carbon Zinc": 1.80,
    "Lithium": 7.00,
    "Rechargeable": 8.50,
    "Watch/Electronic": 3.50,
    "Hearing Aid": 4.00,
    "Photo": 4.50,
}

TACTICS = ["BOGOF", "BOGOHP", "3 for 2", "Multibuy Price Point", "No Promotion"]

# Segments more likely to run premium-style mechanics vs value mechanics
PREMIUM_SEGMENTS = {"Premium Alkaline", "Lithium", "Rechargeable"}

MAX_WEEKS_PER_PRODUCT = 12  # weeks per year a single SKU can realistically be on promo


def _rng_for(*parts) -> np.random.Generator:
    """Deterministic RNG seeded from the given parts, so results are stable
    across reruns but vary by retailer/product."""
    seed = abs(hash(("|".join(str(p) for p in parts)))) % (2**32)
    return np.random.default_rng(seed)


@st.cache_data(show_spinner=False)
def build_product_catalog() -> pd.DataFrame:
    """One row per SKU (segment x cell size x pack size)."""
    rows = []
    for segment, cell_sizes in SEGMENTS.items():
        for cell_size in cell_sizes:
            packs = PACK_OPTIONS.get(cell_size, [4])
            for pack in packs:
                if cell_size == "Total":
                    name = f"{LINE_NAME[segment]} Variety Pack"
                else:
                    name = f"{LINE_NAME[segment]} {cell_size} ({pack}-pack)"
                rows.append(
                    {
                        "segment": segment,
                        "cell_size": cell_size,
                        "pack_size": pack,
                        "product": name,
                        "sku": f"{segment[:3].upper()}-{cell_size}-{pack}",
                        "unit_price": round(
                            BASE_UNIT_PRICE[segment] * (1 + 0.15 * (pack > (packs[0]))), 2
                        ),
                    }
                )
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def build_baseline(retailer: str) -> pd.DataFrame:
    """Randomly generated (but reproducible) baseline promo plan for a retailer."""
    catalog = build_product_catalog()
    df = catalog.copy()

    rng = _rng_for("baseline", retailer)

    weekly_volume, baseline_weeks, baseline_tactic, lift_index = [], [], [], []

    for _, row in df.iterrows():
        r = _rng_for("baseline-row", retailer, row["sku"])

        # Weekly baseline (non-promoted) volume — niche segments sell less
        base_vol = 400 if row["segment"] in PREMIUM_SEGMENTS else 250
        if row["segment"] in {"Hearing Aid", "Photo", "Watch/Electronic"}:
            base_vol = 90
        weekly_volume.append(int(r.integers(int(base_vol * 0.6), int(base_vol * 1.4))))

        # Baseline weeks promoted per year
        weeks = int(r.integers(0, MAX_WEEKS_PER_PRODUCT + 1))
        baseline_weeks.append(weeks)

        # Baseline tactic — premium segments lean BOGOHP / Multibuy Price Point,
        # value segments lean BOGOF / 3 for 2, niche segments often unpromoted
        if weeks == 0:
            tactic = "No Promotion"
        elif row["segment"] in PREMIUM_SEGMENTS:
            tactic = r.choice(["BOGOHP", "Multibuy Price Point", "3 for 2"], p=[0.5, 0.35, 0.15])
        elif row["segment"] in {"Hearing Aid", "Photo", "Watch/Electronic"}:
            tactic = r.choice(["No Promotion", "3 for 2", "BOGOF"], p=[0.5, 0.3, 0.2])
        else:
            tactic = r.choice(["BOGOF", "3 for 2", "BOGOHP"], p=[0.45, 0.35, 0.2])
        baseline_tactic.append(tactic)

        # Simulated "lift index": incremental £ per week of promo for this
        # product under its baseline tactic (dummy elasticity stand-in)
        tactic_factor = {
            "BOGOF": 1.35,
            "BOGOHP": 1.15,
            "3 for 2": 1.20,
            "Multibuy Price Point": 1.10,
            "No Promotion": 1.0,
        }[tactic]
        lift_index.append(round(tactic_factor * float(r.uniform(0.8, 1.3)), 3))

    df["weekly_baseline_volume"] = weekly_volume
    df["baseline_weeks"] = baseline_weeks
    df["baseline_tactic"] = baseline_tactic
    df["baseline_lift_index"] = lift_index
    df["retailer"] = retailer
    return df


@st.cache_data(show_spinner=False)
def simulate_tactic_options(retailer: str) -> pd.DataFrame:
    """For every product, simulate a lift index for EVERY tactic (not just the
    baseline one) so the optimizer has real alternatives to choose from."""
    catalog = build_product_catalog()
    records = []
    for _, row in catalog.iterrows():
        r = _rng_for("tactic-options", retailer, row["sku"])
        for tactic in TACTICS:
            if tactic == "No Promotion":
                lift = 1.0
            else:
                tactic_factor = {
                    "BOGOF": 1.35,
                    "BOGOHP": 1.15,
                    "3 for 2": 1.20,
                    "Multibuy Price Point": 1.10,
                }[tactic]
                # Premium segments respond a bit better to BOGOHP/Multibuy;
                # value segments respond better to BOGOF/3-for-2
                if row["segment"] in PREMIUM_SEGMENTS and tactic in {"BOGOHP", "Multibuy Price Point"}:
                    tactic_factor *= 1.08
                if row["segment"] not in PREMIUM_SEGMENTS and tactic in {"BOGOF", "3 for 2"}:
                    tactic_factor *= 1.05
                lift = tactic_factor * float(r.uniform(0.85, 1.25))
            records.append({"sku": row["sku"], "tactic": tactic, "lift_index": round(lift, 3)})
    return pd.DataFrame(records)


# ----------------------------------------------------------------------------
# OPTIMIZER (simplified, illustrative — greedy reallocation within a fixed
# total-weeks budget, matched to the constraints toggled in the sidebar)
# ----------------------------------------------------------------------------

def run_optimizer(
    baseline: pd.DataFrame,
    tactic_options: pd.DataFrame,
    objective: str,
    cap_at_baseline_weeks: bool,
    mandatory_sku_support: bool,
    min_volume_threshold: bool,
    segment_share_cap: bool,
) -> pd.DataFrame:
    df = baseline.copy().set_index("sku")
    best = tactic_options.copy()

    # Objective weighting: profit favors higher-margin tactics slightly less
    # aggressive than pure net-sales; share favors volume-heavy tactics.
    if objective == "Maximize Profit":
        best["lift_index"] = best["lift_index"] * np.where(best["tactic"] == "BOGOF", 0.92, 1.0)
    elif objective == "Maximize Share":
        best["lift_index"] = best["lift_index"] * np.where(
            best["tactic"].isin(["BOGOF", "3 for 2"]), 1.06, 1.0
        )

    # Best tactic per SKU (what the optimizer would recommend if unconstrained)
    best_per_sku = best.loc[best.groupby("sku")["lift_index"].idxmax()].set_index("sku")

    # Minimum volume threshold: exclude bottom ~20% weekly-volume SKUs from
    # receiving *extra* reallocated weeks (they can keep baseline only)
    if min_volume_threshold:
        vol_cutoff = df["weekly_baseline_volume"].quantile(0.20)
        eligible_for_growth = df["weekly_baseline_volume"] >= vol_cutoff
    else:
        eligible_for_growth = pd.Series(True, index=df.index)

    # Total weeks budget for this retailer
    total_budget = int(df["baseline_weeks"].sum()) if cap_at_baseline_weeks else int(
        df["baseline_weeks"].sum() * 1.15
    )

    # Mandatory minimum: SKUs that were promoted at baseline keep >=1 week
    mandatory_min = pd.Series(0, index=df.index)
    if mandatory_sku_support:
        mandatory_min[df["baseline_weeks"] > 0] = 1

    allocated = mandatory_min.copy()
    remaining_budget = total_budget - int(allocated.sum())

    # Candidate ranking: best simulated lift per SKU, restricted to those
    # eligible for growth; segment share cap limits how much of the remaining
    # budget any single segment can absorb.
    candidates = best_per_sku.join(df[["segment", "weekly_baseline_volume"]])
    candidates = candidates[eligible_for_growth.reindex(candidates.index, fill_value=True)]
    candidates = candidates.sort_values("lift_index", ascending=False)

    segment_budget_used = {seg: 0 for seg in SEGMENTS}
    segment_cap = (total_budget * 0.30) if segment_share_cap else total_budget

    # Greedy fill, one week at a time across ranked candidates, respecting
    # each SKU's max-weeks cap and (optionally) the per-segment share cap.
    still_growing = True
    while remaining_budget > 0 and still_growing:
        still_growing = False
        for sku, row in candidates.iterrows():
            if remaining_budget <= 0:
                break
            if allocated[sku] >= MAX_WEEKS_PER_PRODUCT:
                continue
            seg = row["segment"]
            if segment_share_cap and segment_budget_used[seg] >= segment_cap:
                continue
            allocated[sku] += 1
            segment_budget_used[seg] += 1
            remaining_budget -= 1
            still_growing = True

    result = df.copy()
    result["optimized_weeks"] = allocated
    result["optimized_tactic"] = np.where(
        result["optimized_weeks"] > 0,
        best_per_sku["tactic"].reindex(result.index),
        "No Promotion",
    )
    result["optimized_lift_index"] = np.where(
        result["optimized_weeks"] > 0,
        best_per_sku["lift_index"].reindex(result.index),
        1.0,
    )
    result = result.reset_index()
    return result


# ----------------------------------------------------------------------------
# SIDEBAR
# ----------------------------------------------------------------------------

st.sidebar.title("Filters & Controls")

retailer = st.sidebar.selectbox("Retailer", RETAILERS, index=0)
objective = st.sidebar.selectbox(
    "Objective", ["Maximize Net Sales", "Maximize Profit", "Maximize Share"], index=0
)

st.sidebar.markdown("---")
st.sidebar.subheader("Constraints")
cap_at_baseline_weeks = st.sidebar.checkbox("Cap total promoted weeks at baseline", value=True)
mandatory_sku_support = st.sidebar.checkbox("Maintain mandatory SKU support", value=True)
min_volume_threshold = st.sidebar.checkbox("Enforce minimum volume threshold", value=True)
segment_share_cap = st.sidebar.checkbox("Cap any single segment's share of weeks", value=False)

st.sidebar.markdown("---")
segment_filter = st.sidebar.multiselect(
    "Show segments in table", list(SEGMENTS.keys()), default=list(SEGMENTS.keys())
)

run_clicked = st.sidebar.button("▶  Run Optimizer", use_container_width=True)
st.sidebar.caption("All data on this page is randomly generated for demo purposes.")

# ----------------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------------

st.title("🔋 UK Price-Promo Optimizer")
st.caption(
    f"Illustrative mockup · Retailer: **{retailer}** · Objective: **{objective}** · "
    "Data shown is randomly generated, not real Energizer or retailer data."
)

baseline_df = build_baseline(retailer)
tactic_options_df = simulate_tactic_options(retailer)

result_df = run_optimizer(
    baseline_df,
    tactic_options_df,
    objective,
    cap_at_baseline_weeks,
    mandatory_sku_support,
    min_volume_threshold,
    segment_share_cap,
)

# ---- KPIs -------------------------------------------------------------
total_baseline_weeks = int(result_df["baseline_weeks"].sum())
total_optimized_weeks = int(result_df["optimized_weeks"].sum())

baseline_value = (
    result_df["baseline_weeks"] * result_df["weekly_baseline_volume"] * result_df["unit_price"] * result_df["baseline_lift_index"]
).sum()
optimized_value = (
    result_df["optimized_weeks"] * result_df["weekly_baseline_volume"] * result_df["unit_price"] * result_df["optimized_lift_index"]
).sum()

incremental_revenue = optimized_value - baseline_value
roi = (optimized_value / baseline_value) if baseline_value > 0 else float("nan")
n_reallocated = int(
    (
        (result_df["optimized_tactic"] != result_df["baseline_tactic"])
        | (result_df["optimized_weeks"] != result_df["baseline_weeks"])
    ).sum()
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Projected ROI", f"{roi:.2f}x" if roi == roi else "n/a")
col2.metric("Incremental Revenue", f"£{incremental_revenue:,.0f}")
col3.metric(
    "Total Promoted Weeks",
    f"{total_baseline_weeks} → {total_optimized_weeks}",
    delta=f"{total_optimized_weeks - total_baseline_weeks:+d}",
)
col4.metric("Products Reallocated", f"{n_reallocated} of {len(result_df)}")

st.markdown("---")

# ---- Charts -------------------------------------------------------------
chart_col1, chart_col2 = st.columns([3, 2])

with chart_col1:
    st.subheader("Weeks Promoted by Segment — Baseline vs. Optimized")
    by_segment = (
        result_df.groupby("segment")[["baseline_weeks", "optimized_weeks"]].sum().reindex(SEGMENTS.keys())
    )
    fig = go.Figure()
    fig.add_bar(name="Baseline", x=by_segment.index, y=by_segment["baseline_weeks"], marker_color="#94A3B8")
    fig.add_bar(name="Optimized", x=by_segment.index, y=by_segment["optimized_weeks"], marker_color="#2FBE8F")
    fig.update_layout(
        barmode="group",
        height=380,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig, use_container_width=True)

with chart_col2:
    st.subheader("Tactic Mix — Optimized Plan")
    tactic_mix = result_df.loc[result_df["optimized_weeks"] > 0, "optimized_tactic"].value_counts()
    fig2 = go.Figure(data=[go.Pie(labels=tactic_mix.index, values=tactic_mix.values, hole=0.45)])
    fig2.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

# ---- Product-level table -------------------------------------------------
st.subheader(f"{retailer} — Product & Tactic Detail")

table_df = result_df[result_df["segment"].isin(segment_filter)].copy()
table_df["delta_weeks"] = table_df["optimized_weeks"] - table_df["baseline_weeks"]
table_df = table_df[
    [
        "segment",
        "cell_size",
        "product",
        "unit_price",
        "baseline_tactic",
        "baseline_weeks",
        "optimized_tactic",
        "optimized_weeks",
        "delta_weeks",
    ]
].sort_values(["segment", "cell_size", "product"])

table_df.columns = [
    "Segment",
    "Cell Size",
    "Product",
    "Unit Price (£)",
    "Baseline Tactic",
    "Baseline Weeks",
    "Optimized Tactic",
    "Optimized Weeks",
    "Δ Weeks",
]

st.dataframe(
    table_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Unit Price (£)": st.column_config.NumberColumn(format="£%.2f"),
    },
)

st.caption(
    "Illustrative mockup only. Product catalog, prices, volumes, and lift indices are "
    "randomly generated per session and do not reflect real Energizer or retailer figures."
)
