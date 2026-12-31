
from production import ProductionSimulation
import pandas as pd
import random


# Ensure repeatable simulation results
random.seed(42)

SHIFT_DURATION = 480

simulation = ProductionSimulation(
    arrival_interval=2.0
)

simulation.run(duration=SHIFT_DURATION)

print("=" * 70)
print("FORGEIQ - EIGHT HOUR PRODUCTION SHIFT")
print("=" * 70)

# Production summary
print("\nPRODUCTION SUMMARY")
print("-" * 70)

for key, value in simulation.get_summary().items():
    print(f"{key}: {value}")

# Production history
history = pd.DataFrame(
    simulation.production_history
)

completed = history[
    history["Status"] == "Completed"
]

print("\nPRODUCTION TIME ANALYSIS")
print("-" * 70)

print(
    f"Average Lead Time: "
    f"{completed['Lead Time'].mean():.2f} min"
)

print(
    f"Average Waiting Time: "
    f"{completed['Total Waiting Time'].mean():.2f} min"
)

print(
    f"Maximum Lead Time: "
    f"{completed['Lead Time'].max():.2f} min"
)

# Machine utilisation
print("\nMACHINE UTILISATION")
print("-" * 70)

for machine in simulation.machines:

    utilisation = (
        machine.operating_time / SHIFT_DURATION
    ) * 100

    print(
        f"{machine.name}: "
        f"{utilisation:.2f}%"
    )

# Queue analysis
queues = pd.DataFrame(
    simulation.queue_history
)

queue_summary = queues.groupby(
    "Machine"
)["Queue Length"].agg(
    ["mean", "max"]
)

queue_summary.columns = [
    "Average Observed Queue",
    "Maximum Observed Queue"
]

print("\nQUEUE ANALYSIS")
print("-" * 70)

print(queue_summary.round(2).to_string())

# Export production data
history.to_csv(
    "production_history.csv",
    index=False
)

queues.to_csv(
    "queue_history.csv",
    index=False
)

print("\nDATA EXPORT COMPLETE")
print("production_history.csv")
print("queue_history.csv")

print("\nSIMULATION COMPLETE")
