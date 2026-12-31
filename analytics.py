
import pandas as pd


def calculate_oee(
    planned_time,
    downtime,
    ideal_cycle_time,
    total_units,
    good_units
):

    if planned_time <= 0:
        raise ValueError("Planned time must be positive")

    if downtime < 0 or downtime > planned_time:
        raise ValueError("Invalid downtime")

    if ideal_cycle_time <= 0:
        raise ValueError("Cycle time must be positive")

    if total_units < 0 or not 0 <= good_units <= total_units:
        raise ValueError("Invalid production quantities")

    run_time = planned_time - downtime

    availability = run_time / planned_time

    performance = (
        ideal_cycle_time * total_units / run_time
        if run_time > 0 else 0
    )

    quality = (
        good_units / total_units
        if total_units > 0 else 0
    )

    oee = availability * performance * quality

    return {
        "Availability (%)": round(availability * 100, 2),
        "Performance (%)": round(performance * 100, 2),
        "Quality (%)": round(quality * 100, 2),
        "OEE (%)": round(oee * 100, 2),
        "Run Time (min)": run_time,
        "Downtime (min)": downtime,
        "Performance Warning": performance > 1
    }


def calculate_machine_metrics(machine, planned_time):

    metrics = calculate_oee(
        planned_time=planned_time,
        downtime=machine.downtime,
        ideal_cycle_time=machine.cycle_time,
        total_units=machine.total_units,
        good_units=machine.good_units
    )

    utilisation = (
        machine.operating_time / planned_time
    ) * 100

    return {
        "Machine": machine.name,
        **metrics,
        "Utilisation (%)": round(utilisation, 2),
        "Total Units": machine.total_units,
        "Good Units": machine.good_units,
        "Defective Units": machine.defective_units
    }


def analyse_factory(machines, planned_time):

    results = []

    for machine in machines:

        metrics = calculate_machine_metrics(
            machine,
            planned_time
        )

        results.append(metrics)

    return pd.DataFrame(results)


def calculate_throughput(completed_units, duration):

    if duration <= 0:
        return 0

    return round(
        completed_units / (duration / 60),
        2
    )


def calculate_yield(completed_units, rejected_units):

    total_processed = completed_units + rejected_units

    if total_processed == 0:
        return 0

    return round(
        completed_units / total_processed * 100,
        2
    )


def identify_bottleneck(machine_metrics):

    if machine_metrics.empty:
        return None

    index = machine_metrics["Utilisation (%)"].idxmax()

    return machine_metrics.loc[index, "Machine"]
