import simpy
import pytest

from types import SimpleNamespace
from app.monitoring.telemetry import TelemetryCollector


def make_server(server_id, cpu, ram, active_tasks):
    return SimpleNamespace(
        server_id=server_id,
        cpu_utilization=cpu,
        ram_utilization=ram,
        active_tasks=active_tasks
    )


def test_initial_telemetry_snapshot():
    env = simpy.Environment()
    servers = [
        make_server(1, 0.5, 0.25, 2),
        make_server(2, 0.3, 0.75, 1)
    ]

    collector = TelemetryCollector(env, servers)
    snapshot = collector.sample()

    assert snapshot["timestamp"] == 0
    assert snapshot["avg_cpu_utilization_percent"] == 40
    assert snapshot["avg_ram_utilization_percent"] == 50
    assert snapshot["active_tasks"] == 3
    assert snapshot["server_count"] == 2


def test_telemetry_records_individual_servers():
    env = simpy.Environment()
    servers = [make_server(1, 0.6, 0.4, 2)]

    collector = TelemetryCollector(env, servers)
    snapshot = collector.sample()

    assert len(snapshot["servers"]) == 1
    assert snapshot["servers"][0]["server_id"] == 1
    assert snapshot["servers"][0]["cpu_utilization_percent"] == 60
    assert snapshot["servers"][0]["ram_utilization_percent"] == 40


def test_periodic_sampling():
    env = simpy.Environment()
    servers = [make_server(1, 0.2, 0.3, 1)]

    collector = TelemetryCollector(env, servers, sampling_interval=1)
    env.process(collector.run())
    env.run(until=3.5)

    assert [s["timestamp"] for s in collector.snapshots] == [0, 1, 2, 3]


def test_empty_server_list():
    env = simpy.Environment()
    collector = TelemetryCollector(env, [])

    snapshot = collector.sample()

    assert snapshot["avg_cpu_utilization_percent"] == 0
    assert snapshot["avg_ram_utilization_percent"] == 0
    assert snapshot["active_tasks"] == 0


def test_invalid_sampling_interval():
    env = simpy.Environment()

    with pytest.raises(ValueError):
        TelemetryCollector(env, [], sampling_interval=0)

    with pytest.raises(ValueError):
        TelemetryCollector(env, [], sampling_interval=-1)
