
from factory import Factory
from maintenance import MaintenanceMonitor


factory = Factory()
monitor = MaintenanceMonitor()

# Simulated equipment conditions
conditions = [
    (95, 38, 1.2),
    (35, 92, 8.2),
    (70, 68, 4.8),
    (85, 52, 2.5),
    (98, 30, 0.6)
]

# Apply test conditions
for machine, condition in zip(
    factory.machines,
    conditions
):

    machine.health = condition[0]
    machine.temperature = condition[1]
    machine.vibration = condition[2]

print("=" * 75)
print("FORGEIQ - PREDICTIVE MAINTENANCE TEST")
print("=" * 75)

# Initial inspection
before = monitor.inspect_factory(
    factory.machines
)

columns = [
    "Machine",
    "Condition",
    "Health (%)",
    "Temperature (C)",
    "Vibration (mm/s)",
    "Priority"
]

print("\nINITIAL EQUIPMENT CONDITIONS")
print("-" * 75)

print(
    before[columns].to_string(index=False)
)

# Verify expected classifications
expected = {
    "Material Preparation": "Healthy",
    "CNC Machining": "Critical",
    "Drilling": "Warning",
    "Surface Finishing": "Healthy",
    "Quality Inspection": "Healthy"
}

for _, row in before.iterrows():

    assert row["Condition"] == expected[
        row["Machine"]
    ]

print("\nCONDITION CLASSIFICATION: PASSED")

# Perform maintenance interventions
print("\nMAINTENANCE INTERVENTIONS")
print("-" * 75)

for machine in factory.machines:

    assessment = monitor.inspect_machine(machine)

    condition = assessment["Condition"]

    if condition in ["Critical", "Failed"]:

        record = monitor.perform_maintenance(
            machine,
            duration=45,
            reason="Critical condition intervention"
        )

        print(
            f"{machine.name}: "
            f"{record['Health Before (%)']}% -> "
            f"{record['Health After (%)']}%"
        )

    elif condition == "Warning":

        record = monitor.perform_maintenance(
            machine,
            duration=20,
            reason="Preventive maintenance"
        )

        print(
            f"{machine.name}: "
            f"{record['Health Before (%)']}% -> "
            f"{record['Health After (%)']}%"
        )

# Inspect equipment after maintenance
after = monitor.inspect_factory(
    factory.machines
)

print("\nPOST-MAINTENANCE CONDITIONS")
print("-" * 75)

print(
    after[columns].to_string(index=False)
)

assert all(after["Condition"] == "Healthy")

print("\nMAINTENANCE VERIFICATION: PASSED")

# Calculate maintenance downtime
history = monitor.get_maintenance_history()

total_downtime = history["Duration (min)"].sum()

print("\nMAINTENANCE SUMMARY")
print("-" * 75)

print(f"Machines Serviced: {len(history)}")
print(f"Total Machine Downtime: {total_downtime} min")

# Export maintenance records
before.to_csv(
    "maintenance_before.csv",
    index=False
)

after.to_csv(
    "maintenance_after.csv",
    index=False
)

history.to_csv(
    "maintenance_history.csv",
    index=False
)

print("\nMAINTENANCE DATA EXPORTED")
print("maintenance_before.csv")
print("maintenance_after.csv")
print("maintenance_history.csv")

print("\nMAINTENANCE TEST COMPLETE")
