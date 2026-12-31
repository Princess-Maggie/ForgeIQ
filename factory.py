
from machine import Machine


class Factory:

    def __init__(self, name="ForgeIQ Manufacturing"):

        self.name = name

        self.machines = [
            Machine("Material Preparation", 1.5, 0.01),
            Machine("CNC Machining", 2.5, 0.02),
            Machine("Drilling", 1.8, 0.015),
            Machine("Surface Finishing", 2.0, 0.01),
            Machine("Quality Inspection", 1.0, 0.005)
        ]

        self.total_started = 0
        self.finished_units = 0
        self.rejected_units = 0
        self.production_history = []

    def start_factory(self):

        for machine in self.machines:
            machine.start()

    def stop_factory(self):

        for machine in self.machines:
            machine.stop()

    def produce_component(self):

        self.total_started += 1

        component = {
            "component_id": self.total_started,
            "status": "In Production",
            "stages": []
        }

        for machine in self.machines:

            result = machine.produce()

            if result is None:

                component["status"] = "Interrupted"
                component["failed_stage"] = machine.name

                self.production_history.append(component)

                return component

            component["stages"].append(result)

            if result["quality"] == "Defective":

                self.rejected_units += 1

                component["status"] = "Rejected"
                component["failed_stage"] = machine.name

                self.production_history.append(component)

                return component

        self.finished_units += 1

        component["status"] = "Completed"

        self.production_history.append(component)

        return component

    def run_batch(self, quantity):

        self.start_factory()

        for _ in range(quantity):
            self.produce_component()

        self.stop_factory()

    def get_machine_status(self):

        return [
            machine.get_status()
            for machine in self.machines
        ]

    def get_bottleneck(self):

        return max(
            self.machines,
            key=lambda machine: machine.cycle_time
        )

    def get_summary(self):

        quality_rate = (
            self.finished_units / self.total_started * 100
            if self.total_started > 0 else 0
        )

        bottleneck = self.get_bottleneck()

        return {
            "Factory": self.name,
            "Total Started": self.total_started,
            "Finished Units": self.finished_units,
            "Rejected Units": self.rejected_units,
            "Interrupted Units": (
                self.total_started
                - self.finished_units
                - self.rejected_units
            ),
            "Production Yield (%)": round(quality_rate, 2),
            "Bottleneck": bottleneck.name,
            "Theoretical Capacity (units/hr)": round(
                60 / bottleneck.cycle_time, 2
            )
        }
