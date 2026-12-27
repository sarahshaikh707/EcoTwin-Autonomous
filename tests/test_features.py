import pytest

from app.ml.features import build_supervised_dataset


def make_snapshots(count=12):
    return [
        {
            "timestamp": float(i),
            "avg_cpu_utilization_percent": float(i * 2),
            "avg_ram_utilization_percent": float(i * 3),
            "active_tasks": i
        }
        for i in range(count)
    ]


def test_dataset_creation():
    features, targets = build_supervised_dataset(
        make_snapshots(12),
        history_steps=3,
        horizon_steps=2
    )

    assert len(features) == 8
    assert len(targets) == 8


def test_features_use_only_historical_values():
    snapshots = make_snapshots(10)

    features, targets = build_supervised_dataset(
        snapshots,
        history_steps=3,
        horizon_steps=2
    )

    # First feature row uses snapshots 0, 1 and 2 only.
    assert features[0]["cpu_lag_2"] == 0
    assert features[0]["cpu_lag_1"] == 2
    assert features[0]["cpu_lag_0"] == 4

    # Its target comes from snapshot 4.
    assert targets[0]["cpu"] == 8
    assert targets[0]["ram"] == 12


def test_rolling_features():
    features, _ = build_supervised_dataset(
        make_snapshots(10),
        history_steps=3,
        horizon_steps=2
    )

    assert features[0]["cpu_mean"] == 2
    assert features[0]["ram_mean"] == 3
    assert features[0]["cpu_change"] == 4
    assert features[0]["ram_change"] == 6
    assert features[0]["active_tasks_current"] == 2


def test_insufficient_snapshots_returns_empty_dataset():
    features, targets = build_supervised_dataset(
        make_snapshots(5),
        history_steps=3,
        horizon_steps=3
    )

    assert features == []
    assert targets == []


def test_invalid_window_sizes():
    snapshots = make_snapshots()

    with pytest.raises(ValueError):
        build_supervised_dataset(snapshots, history_steps=0)

    with pytest.raises(ValueError):
        build_supervised_dataset(snapshots, horizon_steps=0)


def test_missing_snapshot_field():
    snapshots = make_snapshots()
    del snapshots[0]["active_tasks"]

    with pytest.raises(ValueError, match="missing fields"):
        build_supervised_dataset(snapshots)


def test_out_of_order_snapshots():
    snapshots = make_snapshots()
    snapshots[3]["timestamp"] = 1.5

    with pytest.raises(ValueError, match="chronological"):
        build_supervised_dataset(snapshots)
