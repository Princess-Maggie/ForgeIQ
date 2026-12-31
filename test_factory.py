
from factory import Factory
import pandas as pd


factory = Factory()

print("=" * 65)
print("FORGEIQ - FACTORY PRODUCTION SIMULATION")
print("=" * 65)

# Run a production batch of 500 components
factory.run_batch(500)

# Display factory performance
print("\nFACTORY PERFORMANCE")
print("-" * 65)

for key, value in factory.get_summary().items():
    print(f"{key}: {value}")

# Display individual machine performance
print("\nMACHINE PERFORMANCE")
print("-" * 65)

machine_data = pd.DataFrame(
    factory.get_machine_status()
)

print(machine_data.to_string(index=False))

# Analyse production rejections
rejections = {}

for component in factory.production_history:

    if component["status"] == "Rejected":

        stage = component["failed_stage"]

        rejections[stage] = rejections.get(stage, 0) + 1

print("\nREJECTION ANALYSIS")
print("-" * 65)

for stage, count in rejections.items():
    print(f"{stage}: {count} rejected components")

# Verify production records
summary = factory.get_summary()

assert summary["Total Started"] == 500

assert (
    summary["Finished Units"]
    + summary["Rejected Units"]
    + summary["Interrupted Units"]
    == summary["Total Started"]
)

print("\nPRODUCTION ACCOUNTING: PASSED")

print("\nSIMULATION COMPLETE")
