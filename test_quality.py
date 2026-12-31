
import numpy as np
import pandas as pd

from quality import QualityControl


np.random.seed(42)

scenarios = [
    ("Healthy Machine", 100),
    ("Moderate Wear", 75),
    ("Severe Wear", 40)
]

all_measurements = []
all_results = []

print("=" * 70)
print("FORGEIQ - STATISTICAL QUALITY CONTROL")
print("=" * 70)

for scenario, health in scenarios:

    qc = QualityControl(
        nominal=20.0,
        tolerance=0.1,
        process_std=0.025
    )

    qc.inspect_batch(
        quantity=200,
        machine_health=health
    )

    statistics = qc.get_statistics()
    capability = qc.calculate_capability()

    print(f"\nSCENARIO: {scenario.upper()}")
    print("-" * 70)

    print(f"Machine Health: {health}%")

    for key, value in statistics.items():
        print(f"{key}: {value}")

    print("\nPROCESS CAPABILITY")

    for key, value in capability.items():
        print(f"{key}: {value}")

    measurements = qc.get_data().copy()

    measurements["Scenario"] = scenario

    all_measurements.append(measurements)

    all_results.append({
        "Scenario": scenario,
        "Machine Health (%)": health,
        **statistics,
        **capability
    })

# Simulate progressive machine degradation
drift_test = QualityControl()

for component_id in range(1, 201):

    if component_id <= 30:
        health = 100

    else:
        health = max(
            40,
            100 - (component_id - 30) * 0.35
        )

    drift_test.inspect_component(
        component_id,
        machine_health=health
    )

control_data = drift_test.get_control_chart(
    baseline_size=30
)

out_of_control = int(
    control_data["Out of Control"].sum()
)

print("\nPROGRESSIVE WEAR CONTROL CHART")
print("-" * 70)

print(
    f"Out of Control Measurements: "
    f"{out_of_control}"
)

# Combine results
results = pd.DataFrame(all_results)

measurements = pd.concat(
    all_measurements,
    ignore_index=True
)

results = pd.DataFrame(all_results)

# Export quality records
results.to_csv(
    "quality_summary.csv",
    index=False
)

measurements.to_csv(
    "quality_measurements.csv",
    index=False
)

control_data.to_csv(
    "spc_control_chart.csv",
    index=False
)

print("\nCAPABILITY COMPARISON")
print("-" * 70)

print(
    results[[
        "Scenario",
        "Machine Health (%)",
        "Acceptance Rate (%)",
        "Cp",
        "Cpk",
        "Assessment"
    ]].to_string(index=False)
)

print("\nQUALITY DATA EXPORTED")
print("quality_summary.csv")
print("quality_measurements.csv")
print("spc_control_chart.csv")

print("\nQUALITY ANALYSIS COMPLETE")
