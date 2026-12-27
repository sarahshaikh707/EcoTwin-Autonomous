from types import SimpleNamespace

import pytest

from app.ml.features import build_latest_features
from app.simulation.predictive_scheduler import PredictiveScheduler


def make_snapshot(timestamp, cpu=20, ram=30, active=2):
    return {
        "timestamp": timestamp,
        "avg_cpu_utilization_percent": cpu,
        "avg_ram_utilization_percent": ram,
        "active_tasks": active,
    }


class FakeForecaster:
    def __init__(self, prediction):
        self.prediction = prediction

    def predict(self, model_name, features):
        return self.prediction


class FakeServer:
    def __init__(
        self,
        server_id,
        cpu_capacity,
        available_cpu,
        ram_capacity,
        available_ram
    ):
        self.server_id = server_id
        self.cpu_capacity = cpu_capacity
        self.available_cpu = available_cpu
        self.ram_capacity = ram_capacity
        self.available_ram = available_ram

    def can_allocate(self, task):
        return (
            task.cpu_required <= self.available_cpu
            and task.ram_required_gb <= self.available_ram
        )


@pytest.fixture
def task():
    return SimpleNamespace(
        cpu_required=10,
        ram_required_gb=10
    )


def test_latest_features_use_only_latest_history():
    snapshots = [
        make_snapshot(i, cpu=i * 10, ram=i * 5)
        for i in range(7)
    ]

    features = build_latest_features(snapshots, history_steps=5)

    assert features["cpu_lag_4"] == 20
    assert features["cpu_lag_0"] == 60
    assert features["ram_lag_0"] == 30


def test_latest_features_require_enough_history():
    assert build_latest_features(
        [make_snapshot(0), make_snapshot(1)],
        history_steps=5
    ) is None


def test_predictive_scheduler_uses_fallback_without_history(task):
    scheduler = PredictiveScheduler(FakeForecaster({"cpu": 50, "ram": 50}))
    scheduler.attach_telemetry(
        SimpleNamespace(snapshots=[make_snapshot(0)])
    )

    first = FakeServer(1, 100, 50, 100, 50)
    second = FakeServer(2, 100, 80, 100, 80)

    selected = scheduler.select_server([first, second], task)

    assert selected is first
    assert scheduler.last_prediction is None


def test_predictive_scheduler_uses_forecast(task):
    scheduler = PredictiveScheduler(
        FakeForecaster({"cpu": 80, "ram": 20})
    )
    scheduler.attach_telemetry(
        SimpleNamespace(
            snapshots=[make_snapshot(i) for i in range(5)]
        )
    )

    first = FakeServer(1, 100, 50, 100, 90)
    second = FakeServer(2, 100, 90, 100, 50)

    selected = scheduler.select_server([first, second], task)

    assert selected is second
    assert scheduler.last_prediction == {"cpu": 80, "ram": 20}


def test_predictive_scheduler_never_exceeds_capacity(task):
    scheduler = PredictiveScheduler(
        FakeForecaster({"cpu": 50, "ram": 50})
    )
    scheduler.attach_telemetry(
        SimpleNamespace(
            snapshots=[make_snapshot(i) for i in range(5)]
        )
    )

    insufficient = FakeServer(1, 100, 5, 100, 5)

    assert scheduler.select_server([insufficient], task) is None


def test_predictive_scheduler_returns_none_without_feasible_server(task):
    scheduler = PredictiveScheduler(
        FakeForecaster({"cpu": 50, "ram": 50})
    )
    scheduler.attach_telemetry(
        SimpleNamespace(
            snapshots=[make_snapshot(i) for i in range(5)]
        )
    )

    insufficient = FakeServer(1, 100, 5, 100, 5)

    assert scheduler.select_server([insufficient], task) is None
