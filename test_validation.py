
import random
import numpy as np

from machine import Machine
from integrated_factory import IntegratedFactory
from analytics import calculate_oee
from quality import QualityControl
from maintenance import MaintenanceMonitor


passed = 0
failed = 0


def run_test(name, test_function):

    global passed, failed

    try:

        test_function()

        passed += 1

        print(f"PASS | {name}")

    except Exception as error:

        failed += 1

        print(f"FAIL | {name}")
        print(f"       {error}")


# TEST 1 - MACHINE PRODUCTION

def test_machine_production():

    random.seed(42)

    machine = Machine(
        "Validation Machine",
        2.0,
        0.02
    )

    machine.start()

    for _ in range(100):

        machine.produce()

    assert machine.total_units == 100

    assert (
        machine.good_units
        + machine.defective_units
        == machine.total_units
    )

    assert machine.operating_time == 200

    assert 0 <= machine.health <= 100


# TEST 2 - MACHINE STOP

def test_machine_stop():

    machine = Machine("Test Machine", 2.0)

    machine.start()
    machine.stop()

    result = machine.produce()

    assert result is None

    assert machine.total_units == 0


# TEST 3 - MACHINE REPAIR

def test_machine_repair():

    machine = Machine("Test Machine", 2.0)

    machine.health = 20
    machine.temperature = 90
    machine.vibration = 8

    machine.fail()

    assert machine.status == "Failed"

    machine.repair(repair_time=30)

    assert machine.health == 100
    assert machine.temperature == 25
    assert machine.vibration == 0.5
    assert machine.downtime == 30
    assert machine.status == "Idle"


# TEST 4 - PERFECT OEE

def test_perfect_oee():

    result = calculate_oee(
        planned_time=480,
        downtime=0,
        ideal_cycle_time=2,
        total_units=240,
        good_units=240
    )

    assert abs(result["OEE (%)"] - 100) < 0.01


# TEST 5 - KNOWN OEE CALCULATION

def test_known_oee():

    result = calculate_oee(
        planned_time=480,
        downtime=48,
        ideal_cycle_time=2,
        total_units=205,
        good_units=201
    )

    assert abs(
        result["OEE (%)"] - 83.75
    ) < 0.05


# TEST 6 - ZERO PRODUCTION

def test_zero_production():

    result = calculate_oee(
        planned_time=480,
        downtime=0,
        ideal_cycle_time=2,
        total_units=0,
        good_units=0
    )

    assert result["OEE (%)"] == 0


# TEST 7 - QUALITY RECORD INTEGRITY

def test_quality_records():

    np.random.seed(42)

    quality = QualityControl()

    quality.inspect_batch(
        200,
        machine_health=100
    )

    statistics = quality.get_statistics()

    assert statistics["Inspected Units"] == 200

    assert (
        statistics["Accepted Units"]
        + statistics["Rejected Units"]
        == 200
    )


# TEST 8 - PROCESS CAPABILITY

def test_process_capability():

    np.random.seed(42)

    quality = QualityControl()

    quality.inspect_batch(
        1000,
        machine_health=100
    )

    capability = quality.calculate_capability()

    assert capability["Cp"] > 0

    assert (
        capability["Cpk"]
        <= capability["Cp"] + 0.01
    )


# TEST 9 - EQUIPMENT WEAR AND QUALITY

def test_equipment_wear():

    np.random.seed(42)

    healthy = QualityControl()

    healthy.inspect_batch(
        1000,
        machine_health=100
    )

    np.random.seed(42)

    worn = QualityControl()

    worn.inspect_batch(
        1000,
        machine_health=40
    )

    healthy_stats = healthy.get_statistics()

    worn_stats = worn.get_statistics()

    assert (
        healthy_stats["Acceptance Rate (%)"]
        > worn_stats["Acceptance Rate (%)"]
    )


# TEST 10 - MAINTENANCE CLASSIFICATION

def test_maintenance_classification():

    machine = Machine("Test Machine", 2.0)

    monitor = MaintenanceMonitor()

    healthy = monitor.inspect_machine(machine)

    assert healthy["Condition"] == "Healthy"

    machine.health = 65

    warning = monitor.inspect_machine(machine)

    assert warning["Priority"] == 2

    machine.health = 20

    critical = monitor.inspect_machine(machine)

    assert critical["Priority"] == 3

    machine.fail()

    failed_machine = monitor.inspect_machine(machine)

    assert failed_machine["Priority"] == 4


# TEST 11 - COMPONENT CONSERVATION

def test_component_conservation():

    random.seed(42)
    np.random.seed(42)

    factory = IntegratedFactory(
        arrival_interval=2.5,
        auto_maintenance=True
    )

    factory.run(duration=480)

    summary = factory.get_summary()

    accounted_components = (

        summary["Completed Units"]
        + summary["Rejected Units"]
        + summary["Interrupted Units"]
        + summary["Work in Progress"]
    )

    assert (
        summary["Components Started"]
        == accounted_components
    )


# TEST 12 - PRODUCTION CAPACITY

def test_production_capacity():

    random.seed(42)
    np.random.seed(42)

    factory = IntegratedFactory(
        arrival_interval=0.5,
        auto_maintenance=True
    )

    factory.run(duration=480)

    summary = factory.get_summary()

    slowest_cycle = max(
        machine.cycle_time
        for machine in factory.machines
    )

    maximum_throughput = 60 / slowest_cycle

    assert (
        summary["Throughput (units/hr)"]
        <= maximum_throughput + 0.01
    )


# TEST 13 - AUTOMATIC MAINTENANCE

def test_automatic_maintenance():

    random.seed(42)
    np.random.seed(42)

    factory = IntegratedFactory(
        arrival_interval=2.5,
        auto_maintenance=True,
        initial_health=30
    )

    factory.run(duration=480)

    summary = factory.get_summary()

    assert summary["Maintenance Events"] > 0

    assert summary["Machine Downtime (min)"] > 0


# TEST 14 - REPRODUCIBILITY

def test_reproducibility():

    results = []

    for _ in range(2):

        random.seed(42)
        np.random.seed(42)

        factory = IntegratedFactory(
            arrival_interval=2.5,
            auto_maintenance=True
        )

        factory.run(duration=480)

        results.append(factory.get_summary())

    assert results[0] == results[1]


# TEST 15 - SIMULATION BOUNDARIES

def test_simulation_boundaries():

    random.seed(42)
    np.random.seed(42)

    factory = IntegratedFactory(
        arrival_interval=2.5,
        auto_maintenance=True
    )

    factory.run(duration=60)

    summary = factory.get_summary()

    assert summary["Work in Progress"] >= 0

    assert summary["Completed Units"] >= 0

    assert (
        0 <= summary["Production Yield (%)"] <= 100
    )

    for machine in factory.machines:

        assert 0 <= machine.health <= 100

        assert machine.downtime >= 0

        assert machine.operating_time >= 0


# EXECUTE VALIDATION SUITE

print("=" * 65)
print("FORGEIQ - ENGINEERING VERIFICATION AND VALIDATION")
print("=" * 65)

tests = [

    ("Machine production", test_machine_production),

    ("Machine stop behaviour", test_machine_stop),

    ("Machine repair", test_machine_repair),

    ("Perfect OEE", test_perfect_oee),

    ("Known OEE calculation", test_known_oee),

    ("Zero production", test_zero_production),

    ("Quality record integrity", test_quality_records),

    ("Process capability", test_process_capability),

    ("Equipment wear and quality", test_equipment_wear),

    ("Maintenance classification", test_maintenance_classification),

    ("Component conservation", test_component_conservation),

    ("Production capacity", test_production_capacity),

    ("Automatic maintenance", test_automatic_maintenance),

    ("Simulation reproducibility", test_reproducibility),

    ("Simulation boundaries", test_simulation_boundaries)
]

for name, function in tests:

    run_test(name, function)


# FINAL RESULTS

total = passed + failed

print("\n" + "=" * 65)
print("VALIDATION SUMMARY")
print("=" * 65)

print(f"Total Tests: {total}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Pass Rate: {passed / total * 100:.2f}%")

if failed == 0:

    print("\nALL ENGINEERING TESTS PASSED")

else:

    print("\nVALIDATION REQUIRES FURTHER INVESTIGATION")

    raise SystemExit(1)
