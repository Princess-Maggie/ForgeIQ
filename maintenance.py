
import pandas as pd


class MaintenanceMonitor:

    def __init__(self):

        self.inspection_history = []
        self.maintenance_history = []

        self.thresholds = {
            "health_warning": 75,
            "health_critical": 40,
            "temperature_warning": 65,
            "temperature_critical": 85,
            "vibration_warning": 4.5,
            "vibration_critical": 7.1,
            "service_interval_hours": 100
        }

    def inspect_machine(self, machine):

        warnings = []
        critical = []

        health = machine.health
        temperature = machine.temperature
        vibration = machine.vibration

        operating_hours = machine.operating_time / 60

        # Machine health assessment
        if health <= self.thresholds["health_critical"]:
            critical.append("Severe equipment degradation")

        elif health <= self.thresholds["health_warning"]:
            warnings.append("Equipment health deteriorating")

        # Temperature assessment
        if temperature >= self.thresholds["temperature_critical"]:
            critical.append("Critical operating temperature")

        elif temperature >= self.thresholds["temperature_warning"]:
            warnings.append("Elevated operating temperature")

        # Vibration assessment
        if vibration >= self.thresholds["vibration_critical"]:
            critical.append("Critical vibration level")

        elif vibration >= self.thresholds["vibration_warning"]:
            warnings.append("Elevated vibration level")

        # Scheduled maintenance assessment
        service_hours = getattr(
            machine,
            "last_service_hours",
            0.0
        )

        hours_since_service = operating_hours - service_hours

        if hours_since_service >= self.thresholds[
            "service_interval_hours"
        ]:
            warnings.append("Scheduled maintenance overdue")

        # Assign maintenance priority
        if machine.status == "Failed":
            condition = "Failed"
            priority = 4
            action = "Repair equipment before restarting"

        elif critical:
            condition = "Critical"
            priority = 3
            action = "Stop and inspect equipment"

        elif warnings:
            condition = "Warning"
            priority = 2
            action = "Schedule maintenance inspection"

        else:
            condition = "Healthy"
            priority = 1
            action = "Continue monitoring"

        # Estimate remaining cycles from average wear
        average_wear_per_cycle = 0.03

        remaining_cycles = max(
            0,
            int(health / average_wear_per_cycle)
        )

        remaining_hours = (
            remaining_cycles * machine.cycle_time / 60
        )

        result = {
            "Machine": machine.name,
            "Condition": condition,
            "Priority": priority,
            "Health (%)": round(health, 2),
            "Temperature (C)": round(temperature, 2),
            "Vibration (mm/s)": round(vibration, 2),
            "Operating Hours": round(operating_hours, 2),
            "Hours Since Service": round(
                hours_since_service, 2
            ),
            "Estimated Remaining Cycles": remaining_cycles,
            "Estimated Remaining Hours": round(
                remaining_hours, 2
            ),
            "Warnings": " | ".join(warnings),
            "Critical Alerts": " | ".join(critical),
            "Recommended Action": action
        }

        self.inspection_history.append(result)

        return result

    def inspect_factory(self, machines):

        results = [
            self.inspect_machine(machine)
            for machine in machines
        ]

        if not results:
            return pd.DataFrame()

        return pd.DataFrame(results).sort_values(
            "Priority",
            ascending=False
        )

    def perform_maintenance(
        self,
        machine,
        duration=30,
        reason="Preventive maintenance"
    ):

        if duration < 0:
            raise ValueError(
                "Maintenance duration cannot be negative"
            )

        health_before = machine.health
        temperature_before = machine.temperature
        vibration_before = machine.vibration

        machine.repair(repair_time=duration)

        machine.last_service_hours = (
            machine.operating_time / 60
        )

        record = {
            "Machine": machine.name,
            "Reason": reason,
            "Duration (min)": duration,
            "Health Before (%)": round(health_before, 2),
            "Health After (%)": machine.health,
            "Temperature Before (C)": round(
                temperature_before, 2
            ),
            "Vibration Before (mm/s)": round(
                vibration_before, 2
            ),
            "Status": "Completed"
        }

        self.maintenance_history.append(record)

        return record

    def get_maintenance_history(self):

        return pd.DataFrame(
            self.maintenance_history
        )

    def get_inspection_history(self):

        return pd.DataFrame(
            self.inspection_history
        )
