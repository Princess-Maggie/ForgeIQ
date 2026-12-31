
import random
import numpy as np
import pandas as pd

from integrated_factory import IntegratedFactory


class ProductionOptimiser:

    def __init__(
        self,
        duration=480,
        initial_health=100,
        replications=5
    ):

        self.duration = duration
        self.initial_health = initial_health
        self.replications = replications

        self.results = []

    def evaluate_scenario(
        self,
        arrival_interval,
        auto_maintenance=True
    ):

        if arrival_interval <= 0:
            raise ValueError(
                "Arrival interval must be positive"
            )

        runs = []

        for replication in range(self.replications):

            seed = 42 + replication

            random.seed(seed)
            np.random.seed(seed)

            factory = IntegratedFactory(
                arrival_interval=arrival_interval,
                auto_maintenance=auto_maintenance,
                initial_health=self.initial_health
            )

            factory.run(duration=self.duration)

            summary = factory.get_summary()

            production = factory.get_production_data()

            performance = factory.get_performance()

            completed = production[
                production["Status"] == "Completed"
            ] if not production.empty else pd.DataFrame()

            average_waiting = (
                completed["Waiting Time"].mean()
                if not completed.empty else np.nan
            )

            average_lead_time = (
                completed["Lead Time"].mean()
                if not completed.empty else np.nan
            )

            runs.append({
                "Completed Units":
                    summary["Completed Units"],

                "Rejected Units":
                    summary["Rejected Units"],

                "Throughput (units/hr)":
                    summary["Throughput (units/hr)"],

                "Yield (%)":
                    summary["Production Yield (%)"],

                "Work in Progress":
                    summary["Work in Progress"],

                "Average Waiting Time (min)":
                    average_waiting,

                "Average Lead Time (min)":
                    average_lead_time,

                "Maintenance Events":
                    summary["Maintenance Events"],

                "Downtime (min)":
                    summary["Machine Downtime (min)"],

                "Mean Machine OEE (%)":
                    performance["OEE (%)"].mean()
            })

        run_data = pd.DataFrame(runs)

        averages = run_data.mean().to_dict()

        result = {
            "Arrival Interval (min)": arrival_interval,

            "Input Rate (units/hr)":
                round(60 / arrival_interval, 2),

            "Automatic Maintenance":
                auto_maintenance,

            "Replications":
                self.replications,

            **averages,

            "Throughput Std Dev":
                run_data["Throughput (units/hr)"].std(
                    ddof=0
                )
        }

        self.results.append(result)

        return result

    def optimise(
        self,
        arrival_intervals=None,
        auto_maintenance=True
    ):

        if arrival_intervals is None:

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

        self.results = []

        for interval in arrival_intervals:

            self.evaluate_scenario(
                arrival_interval=interval,
                auto_maintenance=auto_maintenance
            )

        return self.get_results()

    def get_results(self):

        return pd.DataFrame(self.results)

    def get_best_throughput(self):

        data = self.get_results()

        if data.empty:
            return {}

        return data.loc[
            data["Throughput (units/hr)"].idxmax()
        ].to_dict()

    def get_recommended_scenario(
        self,
        maximum_wip=20,
        maximum_waiting=15
    ):

        data = self.get_results()

        if data.empty:
            return {}

        feasible = data[
            (data["Work in Progress"] <= maximum_wip)
            &
            (
                data["Average Waiting Time (min)"]
                <= maximum_waiting
            )
        ]

        if feasible.empty:
            return {}

        return feasible.loc[
            feasible["Throughput (units/hr)"].idxmax()
        ].to_dict()

    def export_results(
        self,
        filename="optimisation_results.csv"
    ):

        self.get_results().to_csv(
            filename,
            index=False
        )
