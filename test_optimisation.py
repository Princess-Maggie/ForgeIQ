
from optimisation import ProductionOptimiser


print("=" * 80)
print("FORGEIQ - PRODUCTION OPTIMISATION")
print("=" * 80)

optimiser = ProductionOptimiser(
    duration=480,
    initial_health=100,
    replications=5
)

arrival_intervals = [
    1.0,
    1.5,
    2.0,
    2.5,
    3.0,
    3.5,
    4.0,
    5.0
]

print("\nRunning 40 factory simulations...")

results = optimiser.optimise(
    arrival_intervals=arrival_intervals,
    auto_maintenance=True
)

print("\nPRODUCTION OPTIMISATION RESULTS")
print("-" * 80)

columns = [
    "Arrival Interval (min)",
    "Input Rate (units/hr)",
    "Completed Units",
    "Throughput (units/hr)",
    "Yield (%)",
    "Work in Progress",
    "Average Waiting Time (min)"
]

print(
    results[columns]
    .round(2)
    .to_string(index=False)
)

# Identify maximum throughput
best = optimiser.get_best_throughput()

print("\nMAXIMUM THROUGHPUT SCENARIO")
print("-" * 80)

print(
    f"Arrival Interval: "
    f"{best['Arrival Interval (min)']:.2f} min"
)

print(
    f"Input Rate: "
    f"{best['Input Rate (units/hr)']:.2f} units/hr"
)

print(
    f"Throughput: "
    f"{best['Throughput (units/hr)']:.2f} units/hr"
)

print(
    f"Work in Progress: "
    f"{best['Work in Progress']:.2f}"
)

print(
    f"Average Waiting Time: "
    f"{best['Average Waiting Time (min)']:.2f} min"
)

# Apply operating constraints
recommended = optimiser.get_recommended_scenario(
    maximum_wip=20,
    maximum_waiting=15
)

print("\nRECOMMENDED OPERATING CONDITIONS")
print("-" * 80)

if recommended:

    for key, value in recommended.items():

        if isinstance(value, bool):
            print(f"{key}: {value}")

        elif isinstance(value, (int, float)):
            print(f"{key}: {value:.2f}")

        else:
            print(f"{key}: {value}")

    throughput_difference = (
        best["Throughput (units/hr)"]
        - recommended["Throughput (units/hr)"]
    )

    wip_reduction = (
        best["Work in Progress"]
        - recommended["Work in Progress"]
    )

    waiting_reduction = (
        best["Average Waiting Time (min)"]
        - recommended["Average Waiting Time (min)"]
    )

    print("\nOPTIMISATION TRADE-OFF")
    print("-" * 80)

    print(
        f"Throughput Sacrificed: "
        f"{throughput_difference:.2f} units/hr"
    )

    print(
        f"Work in Progress Reduction: "
        f"{wip_reduction:.2f} units"
    )

    print(
        f"Waiting Time Reduction: "
        f"{waiting_reduction:.2f} min"
    )

else:

    print(
        "No scenario satisfies the operating constraints."
    )

# Validate experimental results
assert len(results) == len(arrival_intervals)

assert (
    results["Throughput (units/hr)"] >= 0
).all()

assert (
    results["Work in Progress"] >= 0
).all()

assert (
    results["Yield (%)"].between(0, 100)
).all()

print("\nOPTIMISATION VALIDATION: PASSED")

# Export results
optimiser.export_results()

print("\nResults exported to optimisation_results.csv")

print("\nPRODUCTION OPTIMISATION COMPLETE")
