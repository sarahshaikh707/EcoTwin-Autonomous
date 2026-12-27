"""
Feature engineering for online resource-utilization forecasting.

Features use only historical and current telemetry.
Targets are taken from future snapshots exclusively for training.
"""

REQUIRED_FIELDS = (
    "timestamp",
    "avg_cpu_utilization_percent",
    "avg_ram_utilization_percent",
    "active_tasks",
)


def build_supervised_dataset(
    snapshots,
    history_steps=5,
    horizon_steps=5
):
    if history_steps < 1:
        raise ValueError("history_steps must be at least 1")

    if horizon_steps < 1:
        raise ValueError("horizon_steps must be at least 1")

    if not snapshots:
        return [], []

    for index, snapshot in enumerate(snapshots):
        missing = [
            field for field in REQUIRED_FIELDS
            if field not in snapshot
        ]

        if missing:
            raise ValueError(
                f"Snapshot {index} missing fields: {missing}"
            )

    timestamps = [s["timestamp"] for s in snapshots]

    if any(
        timestamps[i] <= timestamps[i - 1]
        for i in range(1, len(timestamps))
    ):
        raise ValueError("Snapshots must be in chronological order")

    feature_rows = []
    targets = []

    first_target_index = history_steps - 1
    last_target_index = len(snapshots) - horizon_steps

    for current_index in range(
        first_target_index,
        last_target_index
    ):
        history = snapshots[
            current_index - history_steps + 1:
            current_index + 1
        ]

        cpu_values = [
            item["avg_cpu_utilization_percent"]
            for item in history
        ]

        ram_values = [
            item["avg_ram_utilization_percent"]
            for item in history
        ]

        active_values = [
            item["active_tasks"]
            for item in history
        ]

        features = {}

        for lag in range(history_steps):
            suffix = f"lag_{history_steps - lag - 1}"

            features[f"cpu_{suffix}"] = cpu_values[lag]
            features[f"ram_{suffix}"] = ram_values[lag]
            features[f"active_tasks_{suffix}"] = active_values[lag]

        features["cpu_mean"] = sum(cpu_values) / history_steps
        features["ram_mean"] = sum(ram_values) / history_steps

        features["cpu_change"] = cpu_values[-1] - cpu_values[0]
        features["ram_change"] = ram_values[-1] - ram_values[0]

        features["active_tasks_current"] = active_values[-1]

        future = snapshots[current_index + horizon_steps]

        target = {
            "cpu": future["avg_cpu_utilization_percent"],
            "ram": future["avg_ram_utilization_percent"],
        }

        feature_rows.append(features)
        targets.append(target)

    return feature_rows, targets


def build_latest_features(snapshots, history_steps=5):
    """
    Build features from the latest historical telemetry only.
    Does not access future snapshots or generate prediction targets.
    """

    if history_steps < 1:
        raise ValueError("history_steps must be at least 1")

    if len(snapshots) < history_steps:
        return None

    for index, snapshot in enumerate(snapshots):
        missing = [
            field for field in REQUIRED_FIELDS
            if field not in snapshot
        ]
        if missing:
            raise ValueError(
                f"Snapshot {index} missing fields: {missing}"
            )

    history = snapshots[-history_steps:]
    timestamps = [item["timestamp"] for item in history]

    if any(
        timestamps[i] <= timestamps[i - 1]
        for i in range(1, len(timestamps))
    ):
        raise ValueError("Snapshots must be in chronological order")

    cpu_values = [
        item["avg_cpu_utilization_percent"] for item in history
    ]
    ram_values = [
        item["avg_ram_utilization_percent"] for item in history
    ]
    active_values = [
        item["active_tasks"] for item in history
    ]

    features = {}

    for lag in range(history_steps):
        suffix = f"lag_{history_steps - lag - 1}"
        features[f"cpu_{suffix}"] = cpu_values[lag]
        features[f"ram_{suffix}"] = ram_values[lag]
        features[f"active_tasks_{suffix}"] = active_values[lag]

    features["cpu_mean"] = sum(cpu_values) / history_steps
    features["ram_mean"] = sum(ram_values) / history_steps
    features["cpu_change"] = cpu_values[-1] - cpu_values[0]
    features["ram_change"] = ram_values[-1] - ram_values[0]
    features["active_tasks_current"] = active_values[-1]

    return features
