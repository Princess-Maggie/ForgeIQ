
import simpy
import random
import pandas as pd

from machine import Machine
from quality import QualityControl
from maintenance import MaintenanceMonitor
from analytics import analyse_factory


class IntegratedFactory:

    def __init__(
        self,
        arrival_interval=2.0,
        auto_maintenance=True,
        initial_health=100.0
    ):

        if arrival_interval <= 0:
            raise ValueError(
                "Arrival interval must be positive"
            )

        if not 0 <= initial_health <= 100:
            raise ValueError("Invalid initial health")

        self.env = simpy.Environment()

        self.arrival_interval = arrival_interval
        self.auto_maintenance = auto_maintenance

        self.machines = [
            Machine("Material Preparation", 1.5, 0.01),
            Machine("CNC Machining", 2.5, 0.02),
            Machine("Drilling", 1.8, 0.015),
            Machine("Surface Finishing", 2.0, 0.01),
            Machine("Quality Inspection", 1.0, 0.005)
        ]

        for machine in self.machines:
            machine.health = initial_health

        self.resources = {
            machine.name: simpy.Resource(
                self.env,
                capacity=1
            )
            for machine in self.machines
        }

        self.quality = QualityControl()

        self.maintenance = MaintenanceMonitor()

        self.total_started = 0
        self.completed = 0
        self.rejected = 0
        self.interrupted = 0

        self.production_history = []
        self.queue_history = []
        self.machine_history = []
        self.maintenance_events = []

        self.active_maintenance = {}

    def service_machine(self, machine, assessment):

        duration = (
            45 if assessment["Priority"] >= 3
            else 20
        )

        start_time = self.env.now

        machine.status = "Maintenance"

        self.active_maintenance[machine.name] = {
            "Start": start_time,
            "Duration": duration
        }

        # Maintenance occupies the machine resource
        yield self.env.timeout(duration)

        record = self.maintenance.perform_maintenance(
            machine,
            duration=duration,
            reason=assessment["Recommended Action"]
        )

        record["Start Time"] = start_time
        record["End Time"] = self.env.now

        self.maintenance_events.append(record)

        del self.active_maintenance[machine.name]

    def process_component(self, component_id):

        start_time = self.env.now

        component = {
            "Component ID": component_id,
            "Arrival Time": start_time,
            "Waiting Time": 0.0,
            "Status": "In Production"
        }

        cnc_health = 100.0

        for machine in self.machines:

            resource = self.resources[machine.name]

            queue_start = self.env.now

            self.queue_history.append({
                "Time": self.env.now,
                "Machine": machine.name,
                "Queue Length": len(resource.queue)
            })

            with resource.request() as request:

                yield request

                component["Waiting Time"] += (
                    self.env.now - queue_start
                )

                assessment = (
                    self.maintenance.inspect_machine(
                        machine
                    )
                )

                # Automatically service deteriorating equipment
                if (
                    self.auto_maintenance
                    and assessment["Priority"] >= 2
                ):

                    yield self.env.process(
                        self.service_machine(
                            machine,
                            assessment
                        )
                    )

                if machine.status == "Failed":

                    self.interrupted += 1

                    component["Status"] = "Interrupted"
                    component["Failed Stage"] = machine.name

                    break

                machine.start()

                yield self.env.timeout(
                    machine.cycle_time
                )

                result = machine.produce()

                if machine.status != "Failed":
                    machine.stop()

                if result is None:

                    self.interrupted += 1

                    component["Status"] = "Interrupted"
                    component["Failed Stage"] = machine.name

                    break

                if machine.name == "CNC Machining":
                    cnc_health = machine.health

                if result["quality"] == "Defective":

                    self.rejected += 1

                    component["Status"] = "Rejected"
                    component["Failed Stage"] = machine.name

                    break

                # Dimensional inspection at the final station
                if machine.name == "Quality Inspection":

                    inspection = (
                        self.quality.inspect_component(
                            component_id,
                            machine_health=cnc_health
                        )
                    )

                    component["Diameter (mm)"] = (
                        inspection["Diameter (mm)"]
                    )

                    if inspection["Result"] == "Fail":

                        # Reclassify the inspected unit
                        machine.good_units -= 1
                        machine.defective_units += 1

                        self.rejected += 1

                        component["Status"] = "Rejected"

                        component["Failed Stage"] = (
                            "Dimensional Inspection"
                        )

                        break

        else:

            self.completed += 1

            component["Status"] = "Completed"

        component["Exit Time"] = self.env.now

        component["Lead Time"] = round(
            self.env.now - start_time, 2
        )

        component["Waiting Time"] = round(
            component["Waiting Time"], 2
        )

        self.production_history.append(component)

    def generate_components(self):

        while True:

            self.total_started += 1

            self.env.process(
                self.process_component(
                    self.total_started
                )
            )

            interval = random.expovariate(
                1 / self.arrival_interval
            )

            yield self.env.timeout(interval)

    def record_machine_data(self, interval=10):

        while True:

            for machine in self.machines:

                self.machine_history.append({
                    "Time": self.env.now,
                    "Machine": machine.name,
                    "Health (%)": machine.health,
                    "Temperature (C)": machine.temperature,
                    "Vibration (mm/s)": machine.vibration,
                    "Status": machine.status,
                    "Total Units": machine.total_units
                })

            yield self.env.timeout(interval)

    def run(self, duration=480):

        if duration <= 0:
            raise ValueError(
                "Simulation duration must be positive"
            )

        if self.env.now > 0:
            raise RuntimeError(
                "Create a new factory for each simulation"
            )

        self.env.process(
            self.generate_components()
        )

        self.env.process(
            self.record_machine_data()
        )

        self.env.run(until=duration)

    def get_summary(self):

        duration = self.env.now

        processed = self.completed + self.rejected

        yield_rate = (
            self.completed / processed * 100
            if processed > 0 else 0
        )

        ongoing_downtime = sum(
            duration - event["Start"]
            for event in self.active_maintenance.values()
        )

        total_downtime = sum(
            machine.downtime
            for machine in self.machines
        ) + ongoing_downtime

        return {
            "Simulation Duration (min)": duration,
            "Components Started": self.total_started,
            "Completed Units": self.completed,
            "Rejected Units": self.rejected,
            "Interrupted Units": self.interrupted,
            "Work in Progress": (
                self.total_started
                - self.completed
                - self.rejected
                - self.interrupted
            ),
            "Production Yield (%)": round(yield_rate, 2),
            "Throughput (units/hr)": round(
                self.completed / (duration / 60), 2
            ) if duration > 0 else 0,
            "Maintenance Events": len(
                self.maintenance_events
            ),
            "Machine Downtime (min)": round(
                total_downtime, 2
            )
        }

    def get_performance(self):

        if self.env.now <= 0:
            return pd.DataFrame()

        # Include maintenance still underway at shift end
        adjustments = []

        for machine in self.machines:

            if machine.name in self.active_maintenance:

                event = self.active_maintenance[
                    machine.name
                ]

                elapsed = self.env.now - event["Start"]

                machine.downtime += elapsed

                adjustments.append(
                    (machine, elapsed)
                )

        try:

            return analyse_factory(
                self.machines,
                self.env.now
            )

        finally:

            for machine, elapsed in adjustments:
                machine.downtime -= elapsed

    def get_production_data(self):

        return pd.DataFrame(
            self.production_history
        )

    def get_queue_data(self):

        return pd.DataFrame(
            self.queue_history
        )

    def get_machine_history(self):

        return pd.DataFrame(
            self.machine_history
        )

    def get_maintenance_data(self):

        return pd.DataFrame(
            self.maintenance_events
        )
    