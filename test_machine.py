
from machine import Machine

# Create a virtual CNC machine
cnc = Machine(
    name="CNC-01",
    cycle_time=2.5,
    defect_rate=0.02
)

# Start the machine
cnc.start()

print("=" * 50)
print("FORGEIQ - MACHINE SIMULATION TEST")
print("=" * 50)

# Simulate manufacturing 100 components
for i in range(100):

    result = cnc.produce()

    if result is not None:

        if (i + 1) % 10 == 0:
            print(
                f"Unit: {result['unit']} | "
                f"Quality: {result['quality']} | "
                f"Health: {result['health']}% | "
                f"Temperature: {result['temperature']} C"
            )

# Stop the machine
cnc.stop()

# Display final machine statistics
print("\nFINAL MACHINE STATISTICS")
print("-" * 50)

for key, value in cnc.get_status().items():
    print(f"{key}: {value}")

# Calculate quality rate
quality_rate = (cnc.good_units / cnc.total_units) * 100

print(f"\nQuality Rate: {quality_rate:.2f}%")

print("\nSIMULATION COMPLETE")
