from dataclasses import replace

from config.settings import CONFIG
from app.simulation.datacenter import DataCenter


def test_datacenter_collects_telemetry():
    config = replace(
        CONFIG,
        server_count=2,
        task_count=5,
        simulation_time=20
    )

    datacenter = DataCenter(config)
    datacenter.run()

    snapshots = datacenter.telemetry.snapshots

    assert len(snapshots) > 1
    assert snapshots[0]["timestamp"] == 0
    assert snapshots[1]["timestamp"] == 1


def test_telemetry_tracks_server_count():
    config = replace(
        CONFIG,
        server_count=4,
        task_count=3,
        simulation_time=10
    )

    datacenter = DataCenter(config)
    datacenter.run()

    assert all(
        snapshot["server_count"] == 4
        for snapshot in datacenter.telemetry.snapshots
    )


def test_telemetry_values_are_valid():
    config = replace(
        CONFIG,
        server_count=3,
        task_count=10,
        simulation_time=30
    )

    datacenter = DataCenter(config)
    datacenter.run()

    for snapshot in datacenter.telemetry.snapshots:
        assert 0 <= snapshot["avg_cpu_utilization_percent"] <= 100
        assert 0 <= snapshot["avg_ram_utilization_percent"] <= 100
        assert snapshot["active_tasks"] >= 0


def test_custom_telemetry_interval():
    config = replace(
        CONFIG,
        server_count=2,
        task_count=2,
        simulation_time=10
    )

    datacenter = DataCenter(
        config,
        telemetry_interval=2
    )

    datacenter.run()

    timestamps = [
        snapshot["timestamp"]
        for snapshot in datacenter.telemetry.snapshots
    ]

    assert timestamps == [0, 2, 4, 6, 8]
