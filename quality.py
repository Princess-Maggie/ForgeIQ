
import numpy as np
import pandas as pd


class QualityControl:

    def __init__(
        self,
        nominal=20.0,
        tolerance=0.1,
        process_std=0.025
    ):

        self.nominal = nominal
        self.tolerance = tolerance
        self.process_std = process_std

        self.usl = nominal + tolerance
        self.lsl = nominal - tolerance

        self.measurements = []

    def inspect_component(
        self,
        component_id,
        machine_health=100.0
    ):

        health = np.clip(machine_health, 0, 100)

        wear = (100 - health) / 100

        # Machine wear introduces dimensional drift
        drift = wear * 0.15

        # Machine wear increases process variation
        variation = self.process_std * (1 + wear)

        measurement = np.random.normal(
            self.nominal + drift,
            variation
        )

        accepted = (
            self.lsl <= measurement <= self.usl
        )

        result = {
            "Component ID": component_id,
            "Diameter (mm)": round(measurement, 4),
            "Nominal (mm)": self.nominal,
            "LSL": self.lsl,
            "USL": self.usl,
            "Deviation (mm)": round(
                measurement - self.nominal, 4
            ),
            "Machine Health (%)": health,
            "Result": "Pass" if accepted else "Fail"
        }

        self.measurements.append(result)

        return result

    def inspect_batch(
        self,
        quantity,
        machine_health=100.0
    ):

        for _ in range(quantity):

            component_id = len(self.measurements) + 1

            self.inspect_component(
                component_id,
                machine_health
            )

        return self.get_data()

    def get_data(self):

        return pd.DataFrame(self.measurements)

    def get_statistics(self):

        data = self.get_data()

        if data.empty:
            return {}

        values = data["Diameter (mm)"]

        total = len(data)

        passed = (
            data["Result"] == "Pass"
        ).sum()

        failed = total - passed

        mean = values.mean()

        std = (
            values.std(ddof=1)
            if total > 1 else 0.0
        )

        return {
            "Inspected Units": total,
            "Accepted Units": int(passed),
            "Rejected Units": int(failed),
            "Acceptance Rate (%)": round(
                passed / total * 100, 2
            ),
            "Mean Diameter (mm)": round(mean, 4),
            "Standard Deviation (mm)": round(std, 4),
            "Minimum Diameter (mm)": round(
                values.min(), 4
            ),
            "Maximum Diameter (mm)": round(
                values.max(), 4
            )
        }


    def calculate_capability(self):

        data = self.get_data()

        if len(data) < 2:
            return {}

        values = data["Diameter (mm)"]

        mean = values.mean()
        std = values.std(ddof=1)

        if std <= 0:
            return {
                "Cp": None,
                "Cpk": None,
                "Assessment": "Insufficient variation"
            }

        cp = (self.usl - self.lsl) / (6 * std)

        cpu = (self.usl - mean) / (3 * std)
        cpl = (mean - self.lsl) / (3 * std)

        cpk = min(cpu, cpl)

        if cpk >= 1.67:
            assessment = "Highly Capable"

        elif cpk >= 1.33:
            assessment = "Capable"

        elif cpk >= 1.0:
            assessment = "Marginally Capable"

        else:
            assessment = "Not Capable"

        return {
            "Cp": round(cp, 3),
            "Cpk": round(cpk, 3),
            "Cpu": round(cpu, 3),
            "Cpl": round(cpl, 3),
            "Process Mean": round(mean, 4),
            "Standard Deviation": round(std, 4),
            "Assessment": assessment
        }

    def get_control_chart(self, baseline_size=30):

        data = self.get_data().copy()

        if baseline_size < 2:
            raise ValueError(
                "Baseline must contain at least 2 samples"
            )

        if len(data) < baseline_size:
            return pd.DataFrame()

        baseline = data["Diameter (mm)"].iloc[
            :baseline_size
        ]

        centre = baseline.mean()
        std = baseline.std(ddof=1)

        ucl = centre + 3 * std
        lcl = centre - 3 * std

        data["Centre Line"] = centre
        data["UCL"] = ucl
        data["LCL"] = lcl

        data["Out of Control"] = (
            (data["Diameter (mm)"] > ucl)
            | (data["Diameter (mm)"] < lcl)
        )

        return data


    def reset(self):

        self.measurements = []
