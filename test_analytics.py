
import random

from production import ProductionSimulation
from analytics import (
    calculate_oee,
    analyse_factory,
    calculate_throughput,
    calculate_yield,
    identify_bottleneck
)


random.seed(42)

SHIFT_DURATION = 480

# Run an eight-hour production shift
simulation = ProductionSimulation(
    arrival_interval=2.0
)

simulation.run(duration=SHIFT_DURATION)

# Verify OEE calculation using known values
test_oee = calculate_oee(
    planned_time=480,
    downtime=48,
    ideal_cycle_time=2.0,
    total_units=205,
    good_units=201
)

assert test_oee["OEE (%)"] == 83.75

print("=" * 75)
print("FORGEIQ - MANUFACTURING PERFORMANCE ANALYTICS")
print("=" * 75)

print("\nOEE FORMULA VERIFICATION: PASSED")

# Analyse individual machines
metrics = analyse_factory(
    simulation.machines,
    SHIFT_DURATION
)

columns = [
    "Machine",
    "Availability (%)",
    "Performance (%)",
    "Quality (%)",
    "OEE (%)",
    "Utilisation (%)"
]

print("\nMACHINE PERFORMANCE")
print("-" * 75)

print(
    metrics[columns].to_string(index=False)
)

# Calculate production throughput
throughput = calculate_throughput(
    simulation.completed,
    SHIFT_DURATION
)

# Calculate production yield
production_yield = calculate_yield(
    simulation.completed,
    simulation.rejected
)

# Identify potential bottleneck
bottleneck = identify_bottleneck(metrics)

print("\nFACTORY KEY PERFORMANCE INDICATORS")
print("-" * 75)

print(f"Completed Units: {simulation.completed}")
print(f"Rejected Units: {simulation.rejected}")
print(f"Throughput: {throughput} units/hr")
print(f"Production Yield: {production_yield}%")
print(f"Potential Bottleneck: {bottleneck}")

print(
    f"Mean Machine OEE: "
    f"{metrics['OEE (%)'].mean():.2f}%"
)

# Check for invalid performance readings
warnings = metrics[
    metrics["Performance Warning"] == True
]

if not warnings.empty:

    print("\nPERFORMANCE WARNINGS")

    for machine in warnings["Machine"]:
        print(f"Review cycle time data: {machine}")

# Export performance data
metrics.to_csv(
    "machine_performance.csv",
    index=False
)

print("\nPERFORMANCE DATA EXPORTED")
print("machine_performance.csv")

print("\nANALYTICS COMPLETE")
