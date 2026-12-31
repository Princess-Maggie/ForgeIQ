
import random
import numpy as np
import pandas as pd

from integrated_factory import IntegratedFactory


DURATION = 480
REPLICATIONS = 5


# EXPERIMENTAL SCENARIOS

scenarios = [

    ("Baseline", 2.5, 100, True),

    ("High Demand", 1.0, 100, True),

    ("Low Demand", 5.0, 100, True),

    ("Moderate Equipment Wear", 2.5, 75, True),

    ("Severe Equipment Wear", 2.5, 40, True),

    ("No Automatic Maintenance", 2.5, 100, False),

    ("Worn Equipment Without Maintenance",
     2.5, 40, False),

    ("High Demand With Worn Equipment",
     1.0, 40, True)
]


results = []


print("=" * 65)
print("FORGEIQ - ENGINEERING SENSITIVITY ANALYSIS")
print("=" * 65)


# RUN EXPERIMENTS

for name, arrival, health, maintenance in scenarios:

    print(f"\nRunning scenario: {name}")

    for replication in range(REPLICATIONS):

        seed = 42 + replication

        random.seed(seed)
        np.random.seed(seed)

        factory = IntegratedFactory(
            arrival_interval=arrival,
            initial_health=health,
            auto_maintenance=maintenance
        )

        factory.run(duration=DURATION)

        summary = factory.get_summary()

        performance = factory.get_performance()

        production = factory.get_production_data()

        average_wait = np.nan
        average_lead = np.nan

        if not production.empty:

            completed = production[
                production["Status"] == "Completed"
            ]

            if not completed.empty:

                average_wait = completed[
                    "Waiting Time"
                ].mean()

                average_lead = completed[
                    "Lead Time"
                ].mean()

        results.append({

            "Scenario": name,

            "Replication": replication + 1,

            "Seed": seed,

            "Arrival Interval (min)": arrival,

            "Input Rate (units/hr)": 60 / arrival,

            "Initial Health (%)": health,

            "Automatic Maintenance": maintenance,

            "Completed Units":
                summary["Completed Units"],

            "Rejected Units":
                summary["Rejected Units"],

            "Interrupted Units":
                summary["Interrupted Units"],

            "Throughput (units/hr)":
                summary["Throughput (units/hr)"],

            "Yield (%)":
                summary["Production Yield (%)"],

            "Work in Progress":
                summary["Work in Progress"],

            "Maintenance Events":
                summary["Maintenance Events"],

            "Downtime (min)":
                summary["Machine Downtime (min)"],

            "Mean Machine OEE (%)":
                performance["OEE (%)"].mean(),

            "Average Waiting Time (min)":
                average_wait,

            "Average Lead Time (min)":
                average_lead
        })

        print(
            f"  Replication {replication + 1}"
            f"/{REPLICATIONS} complete"
        )


# CREATE RESULTS DATAFRAME

data = pd.DataFrame(results)


# CALCULATE SCENARIO AVERAGES

metrics = [

    "Completed Units",

    "Rejected Units",

    "Interrupted Units",

    "Throughput (units/hr)",

    "Yield (%)",

    "Work in Progress",

    "Maintenance Events",

    "Downtime (min)",

    "Mean Machine OEE (%)",

    "Average Waiting Time (min)",

    "Average Lead Time (min)"
]


scenario_summary = data.groupby(
    "Scenario",
    sort=False
)[metrics].mean().reset_index()


# CALCULATE THROUGHPUT VARIABILITY

variability = data.groupby(
    "Scenario",
    sort=False
)["Throughput (units/hr)"].std()


scenario_summary["Throughput Std Dev"] = (
    scenario_summary["Scenario"].map(variability)
)


# COMPARE AGAINST BASELINE

baseline = scenario_summary.loc[
    scenario_summary["Scenario"] == "Baseline"
].iloc[0]


for metric in [

    "Throughput (units/hr)",

    "Completed Units",

    "Work in Progress",

    "Mean Machine OEE (%)",

    "Average Waiting Time (min)"
]:

    baseline_value = baseline[metric]

    if pd.notna(baseline_value) and baseline_value != 0:

        scenario_summary[
            f"{metric} Change (%)"
        ] = (

            (
                scenario_summary[metric]
                - baseline_value
            )
            / baseline_value

        ) * 100

    else:

        scenario_summary[
            f"{metric} Change (%)"
        ] = np.nan


# YIELD CHANGE IN PERCENTAGE POINTS

scenario_summary["Yield Change (pp)"] = (

    scenario_summary["Yield (%)"]
    - baseline["Yield (%)"]
)


scenario_summary = scenario_summary.round(2)


# DISPLAY RESULTS

print("\n" + "=" * 65)
print("SCENARIO COMPARISON")
print("=" * 65)


display_columns = [

    "Scenario",

    "Throughput (units/hr)",

    "Yield (%)",

    "Work in Progress",

    "Mean Machine OEE (%)"
]


print(

    scenario_summary[
        display_columns
    ].to_string(index=False)

)


# IDENTIFY BEST PERFORMING SCENARIOS

best_throughput = scenario_summary.loc[

    scenario_summary[
        "Throughput (units/hr)"
    ].idxmax()

]


best_quality = scenario_summary.loc[

    scenario_summary[
        "Yield (%)"
    ].idxmax()

]


lowest_wip = scenario_summary.loc[

    scenario_summary[
        "Work in Progress"
    ].idxmin()

]


print("\nENGINEERING FINDINGS")

print(
    f"\nHighest Throughput: "
    f"{best_throughput['Scenario']}"
)

print(
    f"Highest Production Yield: "
    f"{best_quality['Scenario']}"
)

print(
    f"Lowest Work in Progress: "
    f"{lowest_wip['Scenario']}"
)


# VALIDATE EXPERIMENT

assert len(data) == (
    len(scenarios) * REPLICATIONS
)

assert len(scenario_summary) == len(scenarios)

assert (data["Completed Units"] >= 0).all()

assert (data["Work in Progress"] >= 0).all()

assert data["Yield (%)"].between(0, 100).all()

assert (
    data["Throughput (units/hr)"] <= 24.01
).all()


# EXPORT RESULTS

data.to_csv(
    "sensitivity_raw_results.csv",
    index=False
)

scenario_summary.to_csv(
    "sensitivity_summary.csv",
    index=False
)


with pd.ExcelWriter(
    "ForgeIQ_Sensitivity_Analysis.xlsx",
    engine="openpyxl"
) as writer:

    scenario_summary.to_excel(
        writer,
        sheet_name="Scenario Comparison",
        index=False
    )

    data.to_excel(
        writer,
        sheet_name="Raw Simulation Results",
        index=False
    )


print("\n" + "=" * 65)
print("SENSITIVITY ANALYSIS COMPLETE")
print("=" * 65)

print(f"Scenarios: {len(scenarios)}")
print(f"Total Simulations: {len(data)}")
print(f"Replications Per Scenario: {REPLICATIONS}")

print("\nExported Files:")

print("sensitivity_raw_results.csv")
print("sensitivity_summary.csv")
print("ForgeIQ_Sensitivity_Analysis.xlsx")

print("\nALL EXPERIMENT VALIDATION CHECKS PASSED")
