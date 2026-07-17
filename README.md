# UK Price-Promo Optimizer — Illustrative Mockup

A Streamlit mockup of the price-promotion optimization tool described in the
Energizer UK proposal. It demonstrates the intended user experience and the
core "reallocate tactics/weeks within a fixed promotional calendar" logic —
**all data is randomly generated**, not real Energizer or retailer data.

## What it covers

- **Retailers**: Tesco, Sainsbury's, Asda, Morrisons, Boots, Amazon
- **Product catalog**: generated from Energizer's UK segment / cell-size
  structure (Premium Alkaline, Price Alkaline, Carbon Zinc, Lithium,
  Rechargeable, Watch/Electronic, Hearing Aid, Photo), with 2 pack-size SKUs
  per segment/cell-size combination (53 SKUs total)
- **Tactics**: BOGOF, BOGOHP, 3 for 2, Multibuy Price Point, No Promotion
- **Optimizer**: a simplified greedy reallocation across simulated "lift
  indices" per product/tactic, constrained by:
  - Cap total promoted weeks at baseline (no extra promotional weeks)
  - Mandatory SKU support (previously-promoted SKUs keep at least 1 week)
  - Minimum volume threshold (very low-volume SKUs don't get extra weeks)
  - Segment share cap (optional — stops one segment dominating the plan)

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL Streamlit prints (usually http://localhost:8501).

## Notes for turning this into the real tool

- Replace `build_baseline()` / `simulate_tactic_options()` with real SKU-level
  sales, promotional calendar, and estimated elasticity/lift data.
- Replace the greedy `run_optimizer()` with the actual constrained
  optimization (e.g. linear/integer programming) once elasticity models are
  built.
- The UI structure (sidebar filters + constraints, KPI band, segment chart,
  tactic mix chart, product-level table) is designed to carry over directly.
