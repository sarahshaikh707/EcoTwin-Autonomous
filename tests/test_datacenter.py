
from dataclasses import replace

from config.settings import CONFIG
from app.simulation.datacenter import DataCenter
from app.evaluation.metrics import calculate_metrics


def test_datacenter_runs_all_tasks():
    config = replace(
        CONFIG,
        server_count=3,
        task_count=10,
        simulation_time=300
    )

    datacenter = DataCenter(config)
    records = datacenter.run()

    assert len(records) == 10

    assert all(
        record["status"] == "completed"
        for record in records
    )

    assert sum(
        server.completed_tasks
        for server in datacenter.servers
    ) == 10


def test_datacenter_metrics_are_valid():
    config = replace(
        CONFIG,
        server_count=3,
        task_count=10,
        simulation_time=300
    )

    datacenter = DataCenter(config)
    records = datacenter.run()

    metrics = calculate_metrics(
        records,
        datacenter.servers,
        config.simulation_time
    )

    assert metrics["estimated_energy_kwh"] > 0

    assert 0 <= metrics[
        "average_cpu_utilization_percent"
    ] <= 100

    assert 0 <= metrics[
        "average_ram_utilization_percent"
    ] <= 100
