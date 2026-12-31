
import simpy
import random

from machine import Machine


class ProductionSimulation:

    def __init__(self, arrival_interval=2.0):

        self.env = simpy.Environment()
        self.arrival_interval = arrival_interval

        self.machines = [
            Machine("Material Preparation", 1.5, 0.01),
            Machine("CNC Machining", 2.5, 0.02),
            Machine("Drilling", 1.8, 0.015),
            Machine("Surface Finishing", 2.0, 0.01),
            Machine("Quality Inspection", 1.0, 0.005)
        ]

        self.resources = {
            machine.name: simpy.Resource(
                self.env,
                capacity=1
            )
            for machine in self.machines
        }

        self.total_started = 0
        self.completed = 0
        self.rejected = 0
        self.interrupted = 0

        self.production_history = []
        self.queue_history = []

    def process_component(self, component_id):

        start_time = self.env.now

        component = {
            "Component ID": component_id,
            "Arrival Time": start_time,
            "Total Waiting Time": 0.0,
            "Status": "In Production"
        }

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

                waiting_time = self.env.now - queue_start

                component["Total Waiting Time"] += waiting_time

                if machine.status == "Failed":

                    self.interrupted += 1
                    component["Status"] = "Interrupted"
                    component["Failed Stage"] = machine.name
                    break

                machine.start()

                processing_time = machine.cycle_time

                yield self.env.timeout(processing_time)

                result = machine.produce()

                if machine.status != "Failed":
                    machine.stop()

                if result is None:

                    self.interrupted += 1
                    component["Status"] = "Interrupted"
                    component["Failed Stage"] = machine.name
                    break

                if result["quality"] == "Defective":

                    self.rejected += 1
                    component["Status"] = "Rejected"
                    component["Failed Stage"] = machine.name
                    break

        else:

            self.completed += 1
            component["Status"] = "Completed"

        component["Exit Time"] = self.env.now

        component["Lead Time"] = round(
            self.env.now - start_time, 2
        )

        component["Total Waiting Time"] = round(
            component["Total Waiting Time"], 2
        )

        self.production_history.append(component)

    def generate_components(self):

        while True:

            self.total_started += 1

            self.env.process(
                self.process_component(self.total_started)
            )

            interval = random.expovariate(
                1 / self.arrival_interval
            )

            yield self.env.timeout(interval)

    def run(self, duration=480):

        self.env.process(self.generate_components())

        self.env.run(until=duration)

    def get_summary(self):

        return {
            "Simulation Time (min)": self.env.now,
            "Components Started": self.total_started,
            "Completed": self.completed,
            "Rejected": self.rejected,
            "Interrupted": self.interrupted,
            "Work in Progress": (
                self.total_started
                - self.completed
                - self.rejected
                - self.interrupted
            ),
            "Throughput (units/hr)": round(
                self.completed / (self.env.now / 60), 2
            ) if self.env.now > 0 else 0
        }
