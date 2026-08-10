"""Chart generation for the glycerol-to-fertilizer simulation."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path


def plot_mass_flow(results, output_path="output/mass_flow.png"):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    labels = ["Crude glycerol", "Purified glycerol", "H2 produced", "H2 purified", "NH3 produced"]
    values = [
        results["batch_glycerol_kg"],
        results["purified_glycerol_kg"],
        results["h2_produced_kg"],
        results["h2_purified_kg"],
        results["nh3_produced_kg"],
    ]

    plt.figure(figsize=(8, 5))
    plt.barh(labels, values, color="seagreen")
    for i, v in enumerate(values):
        plt.text(v + 0.3, i, f"{v:.1f} kg", va="center")
    plt.xlabel("Mass (kg)")
    plt.title("Mass Flow Through Process Stages")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_economics(results, output_path="output/economics.png"):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    labels = ["Revenue", "Chemicals", "Electricity", "Maintenance", "Profit"]
    values = [
        results["revenue_usd"],
        -results["chem_opex_usd"],
        -results["elec_opex_usd"],
        -results["maint_opex_usd"],
        results["profit_usd"],
    ]
    colors = ["seagreen" if v >= 0 else "indianred" for v in values]

    plt.figure(figsize=(8, 5))
    plt.bar(labels, values, color=colors)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.ylabel("USD per batch")
    plt.title("Batch Economics")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_reformer_sensitivity(sim_function, conversions, output_path="output/reformer_sensitivity.png"):
    """Sweep reformer conversion and plot the effect on NH3 yield and profit."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    nh3_values = []
    profit_values = []
    for c in conversions:
        r = sim_function(reformer_conversion=c)
        nh3_values.append(r["nh3_produced_kg"])
        profit_values.append(r["profit_usd"])

    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax1.plot(conversions, nh3_values, "o-", color="steelblue")
    ax1.set_xlabel("Reformer conversion")
    ax1.set_ylabel("NH3 produced (kg)", color="steelblue")

    ax2 = ax1.twinx()
    ax2.plot(conversions, profit_values, "s-", color="indianred")
    ax2.set_ylabel("Profit (USD)", color="indianred")

    plt.title("Reformer Conversion Sensitivity")
    fig.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_monte_carlo(nh3_samples, profit_samples, output_path="output/monte_carlo.png"):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    axes[0].hist(nh3_samples, bins=30, color="seagreen")
    axes[0].set_title("NH3 Yield Distribution")
    axes[0].set_xlabel("kg per batch")

    axes[1].hist(profit_samples, bins=30, color="steelblue")
    axes[1].axvline(0, color="red", linestyle="--")
    axes[1].set_title("Profit Distribution")
    axes[1].set_xlabel("USD per batch")

    fig.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
