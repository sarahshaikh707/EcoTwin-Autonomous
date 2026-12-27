
from dataclasses import replace

from config.settings import CONFIG
from app.simulation.workload import Task
from app.simulation.datacenter import DataCenter
from app.evaluation.metrics import calculate_metrics


def test_task_lifecycle_at_simulation_horizon(monkeypatch):

    tasks = [
        Task(1, 60, 10, 10, 0),
        Task(2, 60, 10, 10, 1),
        Task(3, 20, 10, 5, 20)
    ]

    monkeypatch.setattr(
        "app.simulation.datacenter.generate_workloads",
        lambda config: iter(tasks)
    )

    config = replace(
        CONFIG,
        server_count=1,
        simulation_time=5
    )

    datacenter = DataCenter(config)
    records = datacenter.run()

    statuses = {
        record["task_id"]: record["status"]
        for record in records
    }

    assert statuses[1] == "running"
    assert statuses[2] == "waiting"
    assert statuses[3] == "pending"

    metrics = calculate_metrics(
        records,
        datacenter.servers,
        config.simulation_time
    )

    assert metrics["total_tasks"] == 3
    assert metrics["arrived_tasks"] == 2
    assert metrics["running_tasks"] == 1
    assert metrics["waiting_tasks"] == 1
    assert metrics["pending_tasks"] == 1
    assert metrics["completed_tasks"] == 0


def test_impossible_task_is_rejected(monkeypatch):

    tasks = [
        Task(1, 150, 10, 5, 0)
    ]

    monkeypatch.setattr(
        "app.simulation.datacenter.generate_workloads",
        lambda config: iter(tasks)
    )

    config = replace(
        CONFIG,
        server_count=1,
        simulation_time=10
    )

    datacenter = DataCenter(config)
    records = datacenter.run()

    assert records[0]["status"] == "rejected"


def test_task_accounting_is_complete(monkeypatch):

    tasks = [
        Task(1, 60, 10, 10, 0),
        Task(2, 60, 10, 10, 1),
        Task(3, 20, 10, 5, 20)
    ]

    monkeypatch.setattr(
        "app.simulation.datacenter.generate_workloads",
        lambda config: iter(tasks)
    )

    config = replace(
        CONFIG,
        server_count=1,
        simulation_time=5
    )

    datacenter = DataCenter(config)
    records = datacenter.run()

    metrics = calculate_metrics(
        records,
        datacenter.servers,
        config.simulation_time
    )

    accounted = (
        metrics["completed_tasks"]
        + metrics["running_tasks"]
        + metrics["waiting_tasks"]
        + metrics["pending_tasks"]
        + metrics["rejected_tasks"]
    )

    assert accounted == metrics["total_tasks"]
