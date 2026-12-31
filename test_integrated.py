
import random
import numpy as np
import pandas as pd

from integrated_factory import IntegratedFactory


DURATION = 1440
ARRIVAL_INTERVAL = 2.0
INITIAL_HEALTH = 65

scenarios = [
    ("Without Maintenance", False),
    ("Automatic Maintenance", True)
]

summaries = []
performance_records = []
production_records = []
machine_records = []
maintenance_records = []
quality_records = []

print("=" * 75)
print("FORGEIQ - INTEGRATED FACTORY EXPERIMENT")
print("=" * 75)

for scenario, maintenance_enabled in scenarios:

    # Reset random seeds for reproducibility
    random.seed(42)
    np.random.seed(42)

    factory = IntegratedFactory(
        arrival_interval=ARRIVAL_INTERVAL,
        auto_maintenance=maintenance_enabled,
        initial_health=INITIAL_HEALTH
    )

    factory.run(duration=DURATION)

    summary = factory.get_summary()

    print(f"\nSCENARIO: {scenario.upper()}")
    print("-" * 75)

    for key, value in summary.items():
        print(f"{key}: {value}")

    # Verify production accounting
    assert (
        summary["Completed Units"]
        + summary["Rejected Units"]
        + summary["Interrupted Units"]
        + summary["Work in Progress"]
        == summary["Components Started"]
    )

    print("\nPRODUCTION ACCOUNTING: PASSED")

    # Equipment performance
    performance = factory.get_performance()

    performance["Scenario"] = scenario

    performance_records.append(performance)

    # Production history
    production = factory.get_production_data()

    production["Scenario"] = scenario

    production_records.append(production)

    # Machine history
    machines = factory.get_machine_history()

    machines["Scenario"] = scenario

    machine_records.append(machines)

    # Maintenance history
    maintenance = factory.get_maintenance_data()

    if not maintenance.empty:

        maintenance["Scenario"] = scenario

        maintenance_records.append(maintenance)

    # Quality measurements
    quality = factory.quality.get_data()

    if not quality.empty:

        quality["Scenario"] = scenario

        quality_records.append(quality)

    # Capability analysis
    capability = factory.quality.calculate_capability()

    summaries.append({
        "Scenario": scenario,
        **summary,
        "Mean Machine OEE (%)": round(
            performance["OEE (%)"].mean(), 2
        ),
        "Cp": capability.get("Cp"),
        "Cpk": capability.get("Cpk")
    })

# Create comparison table
comparison = pd.DataFrame(summaries)

print("\nMAINTENANCE STRATEGY COMPARISON")
print("=" * 75)

print(
    comparison[[
        "Scenario",
        "Completed Units",
        "Rejected Units",
        "Production Yield (%)",
        "Throughput (units/hr)",
        "Maintenance Events",
        "Machine Downtime (min)",
        "Mean Machine OEE (%)"
    ]].to_string(index=False)
)

# Calculate improvement
baseline = comparison.iloc[0]
maintained = comparison.iloc[1]

production_change = (
    maintained["Completed Units"]
    - baseline["Completed Units"]
)

yield_change = (
    maintained["Production Yield (%)"]
    - baseline["Production Yield (%)"]
)

print("\nMAINTENANCE IMPACT")
print("-" * 75)

print(
    f"Change in Completed Units: "
    f"{production_change:+.0f}"
)

print(
    f"Change in Production Yield: "
    f"{yield_change:+.2f} percentage points"
)

# Export comparison records
comparison.to_csv(
    "strategy_comparison.csv",
    index=False
)

pd.concat(
    performance_records,
    ignore_index=True
).to_csv(
    "integrated_performance.csv",
    index=False
)

pd.concat(
    production_records,
    ignore_index=True
).to_csv(
    "integrated_production.csv",
    index=False
)

pd.concat(
    machine_records,
    ignore_index=True
).to_csv(
    "integrated_machine_history.csv",
    index=False
)

if maintenance_records:

    pd.concat(
        maintenance_records,
        ignore_index=True
    ).to_csv(
        "integrated_maintenance.csv",
        index=False
    )

if quality_records:

    pd.concat(
        quality_records,
        ignore_index=True
    ).to_csv(
        "integrated_quality.csv",
        index=False
    )

print("\nEXPERIMENT DATA EXPORTED")

print("\nINTEGRATED SIMULATION COMPLETE")
