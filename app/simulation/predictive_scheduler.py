from app.ml.features import build_latest_features
from app.simulation.schedulers import BestFitScheduler


class PredictiveScheduler:
    """
    Forecast-aware server placement.

    Uses historical telemetry to forecast cluster-level CPU/RAM
    pressure, then scores feasible servers using projected utilization.
    """

    name = "predictive"

    def __init__(
        self,
        forecaster,
        model_name="random_forest",
        history_steps=5,
        fallback_scheduler=None
    ):
        if history_steps < 1:
            raise ValueError("History steps must be positive")

        self.forecaster = forecaster
        self.model_name = model_name
        self.history_steps = history_steps
        self.fallback_scheduler = (
            fallback_scheduler or BestFitScheduler()
        )
        self.telemetry_collector = None
        self.last_prediction = None

    def attach_telemetry(self, telemetry_collector):
        self.telemetry_collector = telemetry_collector

    def select_server(self, servers, task):
        if self.telemetry_collector is None:
            return self.fallback_scheduler.select_server(servers, task)

        snapshots = self.telemetry_collector.snapshots

        features = build_latest_features(
            snapshots,
            history_steps=self.history_steps
        )

        if features is None:
            return self.fallback_scheduler.select_server(servers, task)

        prediction = self.forecaster.predict(
            self.model_name,
            features
        )
        self.last_prediction = prediction

        cpu_weight = 1.0 + prediction["cpu"] / 100.0
        ram_weight = 1.0 + prediction["ram"] / 100.0

        candidates = []

        for server in servers:
            # Predictions never override actual capacity constraints.
            if not server.can_allocate(task):
                continue

            projected_cpu = (
                server.cpu_capacity
                - server.available_cpu
                + task.cpu_required
            ) / server.cpu_capacity * 100.0

            projected_ram = (
                server.ram_capacity
                - server.available_ram
                + task.ram_required_gb
            ) / server.ram_capacity * 100.0

            score = (
                cpu_weight * projected_cpu
                + ram_weight * projected_ram
            )

            candidates.append(
                (score, server.server_id, server)
            )

        if not candidates:
            return None

        return min(
            candidates,
            key=lambda item: (item[0], item[1])
        )[2]
