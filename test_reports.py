
import random
import numpy as np

from pathlib import Path
from openpyxl import load_workbook

from integrated_factory import IntegratedFactory
from optimisation import ProductionOptimiser
from reports import EngineeringReport


# REPRODUCIBLE SIMULATION

random.seed(42)
np.random.seed(42)

print("=" * 60)
print("FORGEIQ - ENGINEERING REPORT TEST")
print("=" * 60)


# RUN FACTORY SIMULATION

print("\nRunning factory simulation...")

factory = IntegratedFactory(
    arrival_interval=2.5,
    auto_maintenance=True,
    initial_health=65.0
)

factory.run(duration=480)

summary = factory.get_summary()

print("\nFactory Simulation Results")

for key, value in summary.items():

    print(f"{key}: {value}")


# RUN OPTIMISATION EXPERIMENT

print("\nRunning optimisation experiment...")

optimiser = ProductionOptimiser(
    duration=480,
    initial_health=100,
    replications=3
)

optimiser.optimise(
    arrival_intervals=[
        1.5,
        2.0,
        2.5,
        3.0,
        4.0
    ],
    auto_maintenance=True
)


# GENERATE ENGINEERING REPORT

print("\nGenerating engineering report...")

report = EngineeringReport(
    factory=factory,
    optimisation=optimiser
)

filename = report.save_report(
    "ForgeIQ_Engineering_Report.xlsx"
)

report_path = Path(filename)

assert report_path.exists(), (
    "Report file was not created."
)

assert report_path.stat().st_size > 0, (
    "Report file is empty."
)


# VALIDATE EXCEL WORKBOOK

print("\nValidating Excel workbook...")

workbook = load_workbook(filename)

expected_sheets = [
    "Executive Summary",
    "Equipment Performance",
    "Production History",
    "Quality Inspection",
    "Process Capability",
    "Maintenance History",
    "Equipment History",
    "Optimisation"
]

assert workbook.sheetnames == expected_sheets, (
    "Workbook worksheets do not match."
)

print("\nWorksheet Validation")

for sheet_name in expected_sheets:

    worksheet = workbook[sheet_name]

    print(
        f"PASS | {sheet_name:<25} "
        f"| Rows: {worksheet.max_row}"
    )

    assert worksheet.max_row >= 2, (
        f"{sheet_name} contains no report data."
    )

    assert worksheet.freeze_panes == "A2", (
        f"{sheet_name} freeze panes missing."
    )


# VALIDATE SUMMARY VALUES

summary_sheet = workbook["Executive Summary"]

exported_summary = {
    row[0]: row[1]
    for row in summary_sheet.iter_rows(
        min_row=2,
        values_only=True
    )
}

for metric in [
    "Completed Units",
    "Rejected Units",
    "Work in Progress",
    "Maintenance Events"
]:

    assert exported_summary[metric] == summary[metric], (
        f"Incorrect exported value: {metric}"
    )

    print(f"PASS | {metric}")


# VALIDATE EQUIPMENT RECORDS

equipment_sheet = workbook[
    "Equipment Performance"
]

assert equipment_sheet.max_row == (
    len(factory.machines) + 1
), "Equipment record count mismatch."

print("PASS | Equipment record count")


# VALIDATE OPTIMISATION RECORDS

optimisation_sheet = workbook["Optimisation"]

assert optimisation_sheet.max_row == 6, (
    "Optimisation record count mismatch."
)

print("PASS | Optimisation record count")


# VALIDATE IN-MEMORY DOWNLOAD

memory_report = report.generate_report()

assert len(memory_report.getvalue()) > 0, (
    "In-memory report generation failed."
)

memory_workbook = load_workbook(memory_report)

assert memory_workbook.sheetnames == expected_sheets

memory_workbook.close()
workbook.close()

print("PASS | In-memory report generation")


# FINAL TEST RESULTS

print("\n" + "=" * 60)
print("ALL ENGINEERING REPORT TESTS PASSED")
print("=" * 60)

print(
    f"\nReport location: "
    f"{report_path.resolve()}"
)

print(
    f"File size: "
    f"{report_path.stat().st_size / 1024:.2f} KB"
)

print("\nReport generation complete.")
