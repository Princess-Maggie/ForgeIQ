
import random


class Machine:

    def __init__(self, name, cycle_time, defect_rate=0.02):

        self.name = name
        self.cycle_time = cycle_time
        self.defect_rate = defect_rate

        self.status = "Idle"
        self.health = 100.0
        self.temperature = 25.0
        self.vibration = 0.5

        self.total_units = 0
        self.good_units = 0
        self.defective_units = 0

        self.operating_time = 0.0
        self.downtime = 0.0
        self.failure_count = 0

    def start(self):

        if self.health > 0:
            self.status = "Running"

    def stop(self):

        self.status = "Idle"

    def produce(self):

        if self.status != "Running":
            return None

        self.total_units += 1
        self.operating_time += self.cycle_time

        self.temperature = min(
            120.0,
            self.temperature + random.uniform(-0.2, 0.5)
        )

        self.vibration = max(
            0.1,
            self.vibration + random.uniform(-0.05, 0.1)
        )

        self.health = max(
            0.0,
            self.health - random.uniform(0.01, 0.05)
        )

        effective_defect_rate = min(
            1.0,
            self.defect_rate + (100 - self.health) / 500
        )

        defective = random.random() < effective_defect_rate

        if defective:
            self.defective_units += 1
        else:
            self.good_units += 1

        if self.health <= 0:
            self.fail()

        return {
            "machine": self.name,
            "unit": self.total_units,
            "quality": "Defective" if defective else "Good",
            "temperature": round(self.temperature, 2),
            "vibration": round(self.vibration, 2),
            "health": round(self.health, 2),
            "cycle_time": self.cycle_time
        }

    def fail(self):

        if self.status != "Failed":
            self.status = "Failed"
            self.failure_count += 1

    def repair(self, repair_time=30):

        self.downtime += repair_time
        self.health = 100.0
        self.temperature = 25.0
        self.vibration = 0.5
        self.status = "Idle"

    def get_status(self):

        return {
            "Machine": self.name,
            "Status": self.status,
            "Health (%)": round(self.health, 2),
            "Temperature (C)": round(self.temperature, 2),
            "Vibration (mm/s)": round(self.vibration, 2),
            "Total Units": self.total_units,
            "Good Units": self.good_units,
            "Defective Units": self.defective_units,
            "Operating Time (min)": self.operating_time,
            "Downtime (min)": self.downtime,
            "Failures": self.failure_count
        }
