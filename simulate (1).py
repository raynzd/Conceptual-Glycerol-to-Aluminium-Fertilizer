"""
Glycerol to Ammonium Fertilizer Process Simulation
----------------------------------------------------
Simulates converting farm biodiesel waste glycerol into liquid ammonium
fertilizer through four stages: pretreatment, reforming, purification,
and electrocatalytic ammonia synthesis.

Edit the settings below, then run:
    python3 simulate.py
"""

import numpy as np
from plots import plot_mass_flow, plot_economics, plot_reformer_sensitivity, plot_monte_carlo

# ---------------------------------------------------------------------------
# SETTINGS - edit these to change the simulation
# ---------------------------------------------------------------------------

BATCH_GLYCEROL_KG = 100.0          # kg of crude glycerol fed per batch
CRUDE_GLYCEROL_FRACTION = 0.85     # fraction of feed that is actually glycerol
REFORMER_CONVERSION = 0.78         # fraction of glycerol converted in reformer
H2_RECOVERY = 0.92                 # fraction of H2 recovered in purification
H2_TO_NH3_CONVERSION = 0.55        # fraction of H2 sent to electrocatalytic cell
FARADAIC_EFFICIENCY = 0.35         # electrocatalytic cell efficiency
SOLAR_FRACTION = 0.70              # fraction of electricity from solar/hydro
BATCHES_PER_YEAR = 120
DISCOUNT_RATE = 0.08

CAPEX_USD = {
    "stage_i_reactor": 1200.0,
    "catalyst_charge": 150.0,
    "scrubber_vessels": 450.0,
    "electrocatalytic_cell": 1500.0,
    "plumbing_controls": 800.0,
}

GRID_PRICE_USD_PER_KWH = 0.12
FERTILIZER_PRICE_USD_PER_KG_N = 1.20
ELECTRICITY_KWH_PER_KG_NH3 = 2.5

# Turn these on to run extra analysis
RUN_SENSITIVITY = False
RUN_MONTE_CARLO = False
MONTE_CARLO_SAMPLES = 500

# ---------------------------------------------------------------------------
# CHEMISTRY CONSTANTS (molar masses, g/mol)
# ---------------------------------------------------------------------------

MOLAR_MASS_GLYCEROL = 92.09
MOLAR_MASS_H2 = 2.016
MOLAR_MASS_CO2 = 44.01
MOLAR_MASS_NH3 = 17.031
MOLAR_MASS_N = 14.007
MOLAR_MASS_C = 12.011


# ---------------------------------------------------------------------------
# PROCESS STAGES
# ---------------------------------------------------------------------------

def run_pretreatment(feed_kg, crude_fraction=CRUDE_GLYCEROL_FRACTION):
    """Acid/lime pretreatment of crude biodiesel glycerol."""
    crude_glycerol_kg = feed_kg * crude_fraction
    impurities_kg = feed_kg - crude_glycerol_kg
    removed_kg = impurities_kg * 0.95
    return {
        "feed_kg": feed_kg,
        "purified_glycerol_kg": crude_glycerol_kg,
        "impurities_removed_kg": removed_kg,
    }


def run_reformer(glycerol_kg, conversion=REFORMER_CONVERSION):
    """Steam reforming reaction: C3H8O3 + 3 H2O -> 7 H2 + 3 CO2."""
    glycerol_mol = glycerol_kg * 1000 / MOLAR_MASS_GLYCEROL
    converted_mol = glycerol_mol * conversion

    h2_mol = converted_mol * 7
    co2_mol = converted_mol * 3

    h2_kg = h2_mol * MOLAR_MASS_H2 / 1000
    co2_kg = co2_mol * MOLAR_MASS_CO2 / 1000
    unconverted_glycerol_kg = glycerol_kg * (1 - conversion)

    return {
        "glycerol_fed_kg": glycerol_kg,
        "h2_produced_kg": h2_kg,
        "co2_produced_kg": co2_kg,
        "unconverted_glycerol_kg": unconverted_glycerol_kg,
    }


def run_purification(h2_kg, h2_recovery=H2_RECOVERY):
    """Water scrubbing plus activated carbon polishing."""
    h2_out_kg = h2_kg * h2_recovery * 0.98
    return {"h2_in_kg": h2_kg, "h2_out_kg": h2_out_kg}


def run_electrocatalytic(h2_kg, h2_to_nh3=H2_TO_NH3_CONVERSION,
                          faradaic_eff=FARADAIC_EFFICIENCY):
    """Ambient electrocatalytic synthesis: N2 + 3 H2 -> 2 NH3."""
    h2_converted_kg = h2_kg * h2_to_nh3
    h2_converted_mol = h2_converted_kg * 1000 / MOLAR_MASS_H2

    nh3_theoretical_mol = h2_converted_mol * (2 / 3)
    nh3_mol = nh3_theoretical_mol * faradaic_eff
    nh3_kg = nh3_mol * MOLAR_MASS_NH3 / 1000

    energy_kwh = nh3_kg * ELECTRICITY_KWH_PER_KG_NH3

    return {
        "h2_consumed_kg": h2_converted_kg,
        "nh3_produced_kg": nh3_kg,
        "electrical_energy_kwh": energy_kwh,
    }


def nitrogen_mass_kg(nh3_kg):
    """Elemental nitrogen mass contained in a given mass of NH3."""
    nh3_mol = nh3_kg * 1000 / MOLAR_MASS_NH3
    return nh3_mol * MOLAR_MASS_N / 1000


def carbon_balance(purified_glycerol_kg, co2_produced_kg):
    """Check how much of the carbon fed in ends up as CO2."""
    carbon_in_kg = purified_glycerol_kg * (MOLAR_MASS_C * 3 / MOLAR_MASS_GLYCEROL)
    carbon_out_kg = co2_produced_kg * (MOLAR_MASS_C / MOLAR_MASS_CO2)
    closure_pct = carbon_out_kg / max(carbon_in_kg, 1e-9) * 100
    return {
        "carbon_in_kg": carbon_in_kg,
        "carbon_out_co2_kg": carbon_out_kg,
        "closure_pct": closure_pct,
    }


def run_economics(nh3_kg, energy_kwh, batch_glycerol_kg=BATCH_GLYCEROL_KG):
    scale = batch_glycerol_kg / 100.0
    total_capex = sum(CAPEX_USD.values())

    chem_opex = 12.0 * scale
    maint_opex = 15.0
    elec_budget = 8.0 * scale

    grid_kwh = energy_kwh * (1 - SOLAR_FRACTION)
    solar_kwh = energy_kwh * SOLAR_FRACTION
    elec_cost = grid_kwh * GRID_PRICE_USD_PER_KWH
    elec_opex = min(elec_budget, elec_cost + 0.01 * solar_kwh)

    opex_batch = chem_opex + maint_opex + elec_opex

    n_kg = nitrogen_mass_kg(nh3_kg)
    revenue_usd = n_kg * FERTILIZER_PRICE_USD_PER_KG_N
    profit_usd = revenue_usd - opex_batch

    annual_profit = profit_usd * BATCHES_PER_YEAR
    payback_years = total_capex / annual_profit if annual_profit > 0 else float("inf")

    npv_usd = -total_capex
    for year in range(1, 11):
        npv_usd += annual_profit / ((1 + DISCOUNT_RATE) ** year)

    return {
        "total_capex_usd": total_capex,
        "chem_opex_usd": chem_opex,
        "elec_opex_usd": elec_opex,
        "maint_opex_usd": maint_opex,
        "opex_usd": opex_batch,
        "revenue_usd": revenue_usd,
        "profit_usd": profit_usd,
        "payback_years": payback_years,
        "npv_usd": npv_usd,
    }


# ---------------------------------------------------------------------------
# MAIN SIMULATION
# ---------------------------------------------------------------------------

def simulate_batch(batch_glycerol_kg=BATCH_GLYCEROL_KG,
                    reformer_conversion=REFORMER_CONVERSION,
                    h2_to_nh3_conversion=H2_TO_NH3_CONVERSION):
    """Run one full batch through all four process stages."""
    pretreat = run_pretreatment(batch_glycerol_kg)
    reformer = run_reformer(pretreat["purified_glycerol_kg"], conversion=reformer_conversion)
    purify = run_purification(reformer["h2_produced_kg"])
    electro = run_electrocatalytic(purify["h2_out_kg"], h2_to_nh3=h2_to_nh3_conversion)

    nh3_kg = electro["nh3_produced_kg"]
    energy_kwh = electro["electrical_energy_kwh"]
    econ = run_economics(nh3_kg, energy_kwh, batch_glycerol_kg)
    carbon = carbon_balance(pretreat["purified_glycerol_kg"], reformer["co2_produced_kg"])

    return {
        "batch_glycerol_kg": batch_glycerol_kg,
        "purified_glycerol_kg": pretreat["purified_glycerol_kg"],
        "h2_produced_kg": reformer["h2_produced_kg"],
        "h2_purified_kg": purify["h2_out_kg"],
        "nh3_produced_kg": nh3_kg,
        "nitrogen_kg": nitrogen_mass_kg(nh3_kg),
        "electrical_energy_kwh": energy_kwh,
        "carbon_closure_pct": carbon["closure_pct"],
        **econ,
    }


def print_report(r):
    print("=" * 60)
    print("GLYCEROL TO AMMONIUM FERTILIZER - BATCH RESULTS".center(60))
    print("=" * 60)
    print(f"  Batch feed (crude glycerol)    : {r['batch_glycerol_kg']:.1f} kg")
    print(f"  Purified glycerol              : {r['purified_glycerol_kg']:.1f} kg")
    print(f"  H2 produced (reformer)         : {r['h2_produced_kg']:.2f} kg")
    print(f"  H2 purified                    : {r['h2_purified_kg']:.2f} kg")
    print(f"  NH3 produced                   : {r['nh3_produced_kg']:.2f} kg")
    print(f"  Nitrogen content               : {r['nitrogen_kg']:.2f} kg")
    print(f"  Electrical energy used         : {r['electrical_energy_kwh']:.1f} kWh")
    print(f"  Carbon balance closure         : {r['carbon_closure_pct']:.0f}%")
    print("-" * 60)
    print(f"  Total CapEx                    : ${r['total_capex_usd']:,.0f}")
    print(f"  OpEx per batch                 : ${r['opex_usd']:,.2f}")
    print(f"  Revenue per batch              : ${r['revenue_usd']:,.2f}")
    print(f"  Profit per batch               : ${r['profit_usd']:,.2f}")
    payback = "N/A (never profitable)" if r["payback_years"] == float("inf") else f"{r['payback_years']:.1f} years"
    print(f"  Simple payback                 : {payback}")
    print(f"  10-year NPV                    : ${r['npv_usd']:,.0f}")
    print("=" * 60)


if __name__ == "__main__":
    result = simulate_batch()
    print_report(result)

    plot_mass_flow(result)
    plot_economics(result)
    print("\nCharts saved to output/mass_flow.png and output/economics.png")

    if RUN_SENSITIVITY:
        conversions = np.arange(0.5, 0.95, 0.1)
        plot_reformer_sensitivity(
            lambda reformer_conversion: simulate_batch(reformer_conversion=reformer_conversion),
            conversions,
        )
        print("Sensitivity chart saved to output/reformer_sensitivity.png")

    if RUN_MONTE_CARLO:
        rng = np.random.default_rng(42)
        nh3_samples = []
        profit_samples = []
        for _ in range(MONTE_CARLO_SAMPLES):
            conv = float(np.clip(rng.normal(REFORMER_CONVERSION, 0.06), 0.4, 0.95))
            r = simulate_batch(reformer_conversion=conv)
            nh3_samples.append(r["nh3_produced_kg"])
            profit_samples.append(r["profit_usd"])
        plot_monte_carlo(nh3_samples, profit_samples)
        prob_profitable = sum(p > 0 for p in profit_samples) / len(profit_samples)
        print(f"Monte Carlo done: P(profitable) = {prob_profitable*100:.0f}%")
        print("Chart saved to output/monte_carlo.png")
