
from dataclasses import replace

from config.settings import CONFIG
from app.simulation.workload import Task
from app.simulation.datacenter import DataCenter
from app.evaluation.metrics import calculate_metrics


def run_custom_simulation(monkeypatch, tasks, **config_changes):

    monkeypatch.setattr(
        "app.simulation.datacenter.generate_workloads",
        lambda config: iter(tasks)
    )

    config = replace(CONFIG, **config_changes)

    datacenter = DataCenter(config)
    records = datacenter.run()

    metrics = calculate_metrics(
        records,
        datacenter.servers,
        config.simulation_time
    )

    return datacenter, records, metrics


# --------------------------------------------------
# TEST 1: SLA DEADLINE GENERATION
# --------------------------------------------------

def test_sla_deadline_is_generated(monkeypatch):

    tasks = [
        Task(1, 40, 10, 10, 0)
    ]

    _, records, _ = run_custom_simulation(
        monkeypatch,
        tasks,
        server_count=1,
        simulation_time=20,
        sla_multiplier=1.5
    )

    assert records[0]["sla_deadline"] == 15


# --------------------------------------------------
# TEST 2: LATE TASK SLA VIOLATION
# --------------------------------------------------

def test_late_task_causes_sla_violation(monkeypatch):

    tasks = [
        Task(1, 40, 10, 10, 0)
    ]

    _, records, metrics = run_custom_simulation(
        monkeypatch,
        tasks,
        server_count=1,
        simulation_time=11,
        sla_multiplier=0.5
    )

    assert records[0]["status"] == "completed"
    assert records[0]["completion"] == 10

    assert metrics["sla_eligible_tasks"] == 1
    assert metrics["sla_violations"] == 1
    assert metrics["sla_compliant_tasks"] == 0
    assert metrics["sla_pending_tasks"] == 0
    assert metrics["sla_compliance_percent"] == 0


# --------------------------------------------------
# TEST 3: IDLE AND DYNAMIC ENERGY SEPARATION
# --------------------------------------------------

def test_energy_is_separated_correctly(monkeypatch):

    tasks = [
        Task(1, 50, 20, 5, 0)
    ]

    datacenter, _, metrics = run_custom_simulation(
        monkeypatch,
        tasks,
        server_count=1,
        simulation_time=10
    )

    server = datacenter.servers[0]

    assert server.idle_energy_kwh > 0
    assert server.dynamic_energy_kwh > 0

    assert abs(
        server.energy_kwh
        - server.idle_energy_kwh
        - server.dynamic_energy_kwh
    ) < 1e-12

    assert abs(
        metrics["estimated_energy_kwh"]
        - metrics["total_idle_energy_kwh"]
        - metrics["total_dynamic_energy_kwh"]
    ) < 1e-12


# --------------------------------------------------
# TEST 4: RESOURCE METRICS VALIDATION
# --------------------------------------------------

def test_resource_metrics_are_within_valid_range(monkeypatch):

    tasks = [
        Task(1, 50, 20, 5, 0)
    ]

    _, _, metrics = run_custom_simulation(
        monkeypatch,
        tasks,
        server_count=2,
        simulation_time=10
    )

    assert 0 <= metrics["average_cpu_utilization_percent"] <= 100

    assert 0 <= metrics["average_ram_utilization_percent"] <= 100

    assert (
        0 <= metrics["average_unutilized_capacity_percent"] <= 100
    )


# --------------------------------------------------
# TEST 5: SERVER PERFORMANCE REPORTING
# --------------------------------------------------

def test_server_performance_is_reported(monkeypatch):

    tasks = [
        Task(1, 40, 10, 5, 0),
        Task(2, 30, 15, 5, 6)
    ]

    _, _, metrics = run_custom_simulation(
        monkeypatch,
        tasks,
        server_count=2,
        simulation_time=15
    )

    server_data = metrics["server_performance"]

    assert len(server_data) == 2

    for server in server_data:

        assert "average_cpu_utilization_percent" in server

        assert "average_ram_utilization_percent" in server

        assert "unutilized_capacity_percent" in server

        assert "completed_tasks" in server

        assert "idle_energy_kwh" in server

        assert "dynamic_energy_kwh" in server

        assert "total_energy_kwh" in server

        assert "average_power_w" in server


# --------------------------------------------------
# TEST 6: UNFINISHED TASK BEFORE DEADLINE
# --------------------------------------------------

def test_unfinished_task_before_deadline_is_not_compliant_yet(
    monkeypatch
):

    tasks = [
        Task(1, 40, 10, 10, 0)
    ]

    _, records, metrics = run_custom_simulation(
        monkeypatch,
        tasks,
        server_count=1,
        simulation_time=5,
        sla_multiplier=2.0
    )

    assert records[0]["status"] == "running"

    assert metrics["sla_eligible_tasks"] == 0

    assert metrics["sla_pending_tasks"] == 1

    assert metrics["sla_violations"] == 0

    assert metrics["sla_compliant_tasks"] == 0

    assert metrics["sla_compliance_percent"] == 0
