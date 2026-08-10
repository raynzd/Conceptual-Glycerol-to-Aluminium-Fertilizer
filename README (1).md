# Conceptual Glycerol to Ammonium Fertilizer Process Simulation

A Python simulation of converting farm biodiesel waste glycerol into liquid ammonium fertilizer.

## Process

```
[ Farm Biodiesel Waste ]
          │
          ▼
┌──────────────────┐     Waste Heat Exhaust (450–600°C)
│ Simple Acid/Lime │   ┌─────────────────────────────────┐
│ Pre-treatment    │   │ Diesel Generator / Farm Engine  │
└─────────┬────────┘   └────────────────┬────────────────┘
          │ (Crude Glycerol)            │
          ▼                             ▼
┌────────────────────────────────────────────────────────┐
│ Stage I: Fixed-Bed Reformer Tube (Stainless Steel 316)  │
│ Catalyst: Commercial Ni/Al2O3 or Ni-CeO2 (Non-Precious)│
└─────────────────────────┬──────────────────────────────┘
                          │ (H2 + CO2 + trace CO)
                          ▼
┌────────────────────────────────────────────────────────┐
│ Low-Cost Purification                                  │
│ Dual Water Scrubbing + Activated Carbon Vessel        │
└─────────────────────────┬──────────────────────────────┘
                          │ (Purified H2)
                          ▼
┌────────────────────────────────────────────────────────┐
│ Stage II: Atmospheric Ambient Electrocatalytic Reactor  │
│ Catalyst: Abundant Fe-S / Mo-S Biomimetic Electrodes   │
│ Power: On-Farm Solar PV / Micro-Hydro                  │
└─────────────────────────┬──────────────────────────────┘
                          │
                          ▼
              [ Liquid Ammonium Fertilizer ]
```

## Quick Start

```bash
cd glycerol-fertilizer-sim
pip3 install -r requirements.txt
python3 simulate.py
```

That's it — one command runs the batch simulation and prints the results, then saves two charts to `output/`.

## Files

- `simulate.py` — all the process chemistry, economics, and the main run. Settings (batch size, conversion rates, prices, etc.) are plain variables near the top of the file — edit them directly to try different conditions.
- `plots.py` — chart-drawing functions used by `simulate.py`.

## Optional analysis

Two extra analyses are built in but off by default. Open `simulate.py` and flip these near the top:

```python
RUN_SENSITIVITY = True    # sweeps reformer conversion and plots the effect on NH3 yield/profit
RUN_MONTE_CARLO = True    # runs many randomized trials to see how uncertain the outcome is
```

Then run `python3 simulate.py` again — the extra charts land in `output/` alongside the baseline ones.

## What each stage does

1. **Pretreatment** — acid/lime cleanup of crude biodiesel-waste glycerol.
2. **Reformer** — steam reforming turns glycerol into hydrogen (`C3H8O3 + 3 H2O → 7 H2 + 3 CO2`).
3. **Purification** — water scrubbing + activated carbon removes CO2 and polishes the H2.
4. **Electrocatalytic cell** — ambient electrocatalysis to combine H2 with atmospheric N2 into ammonia (`N2 + 3 H2 → 2 NH3`), dissolved as liquid ammonium fertilizer.

## Output

Running `simulate.py` prints:
- Mass balance through all four stages
- Nitrogen content and carbon balance closure
- CapEx, OpEx, revenue, profit, payback, and 10-year NPV

And saves to `output/`:
- `mass_flow.png` — how much mass survives each stage
- `economics.png` — revenue vs. cost breakdown

## A note on Stage II

The ambient electrocatalytic ammonia synthesis step (Stage II) models a technology that is still an active area of research, not a proven, deployable process. Reported faradaic efficiencies for real ambient nitrogen-reduction catalysts are typically much lower than the 35% assumed here as a baseline, and some early "breakthrough" results in this field were later found to be false positives from trace nitrogen contamination rather than real electrochemical fixation. This simulation should be read as a mass/energy-balance and economics model of what *would* be required if that technology matures — not a claim that the system works as built today.

## Development Note

Built using Python (numpy, matplotlib). AI tools were used as a development partner for code debugging and structure.
