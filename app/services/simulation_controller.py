import threading

from config.settings import CONFIG
from app.simulation.datacenter import DataCenter
from app.simulation.schedulers import (
    FirstFitScheduler,
    BestFitScheduler,
    EESAScheduler,
)


SCHEDULERS = {
    "first_fit": FirstFitScheduler,
    "best_fit": BestFitScheduler,
    "eesa": EESAScheduler,
}


class SimulationController:
    """
    Controls a real SimPy data-center simulation.

    SimPy events are advanced individually by a background thread.
    All environment access is protected by one condition lock.
    """

    def __init__(self, config=CONFIG, realtime_delay=0.04):
        self.config = config
        self.realtime_delay = realtime_delay

        self._condition = threading.Condition()
        self._thread = None
        self._stop_requested = False

        self.datacenter = None
        self.status = "idle"
        self.scheduler_name = None
        self.error = None

    def start(self, scheduler_name="first_fit"):
        if scheduler_name not in SCHEDULERS:
            raise ValueError(
                f"Unsupported scheduler: {scheduler_name}"
            )

        with self._condition:
            if self.status in ("running", "paused"):
                raise RuntimeError(
                    "Simulation is already active. Reset it first."
                )

            scheduler = SCHEDULERS[scheduler_name]()

            self.datacenter = DataCenter(
                config=self.config,
                scheduler=scheduler,
            )

            self.scheduler_name = scheduler_name
            self.error = None
            self._stop_requested = False

            self.datacenter.env.process(
                self.datacenter.telemetry.run()
            )
            self.datacenter.env.process(
                self.datacenter.generate_and_schedule()
            )

            self.status = "running"

            self._thread = threading.Thread(
                target=self._run_loop,
                name="ecotwin-simulation",
                daemon=True,
            )
            self._thread.start()

        return self.get_snapshot()

    def _run_loop(self):
        try:
            while True:
                with self._condition:

                    while (
                        self.status == "paused"
                        and not self._stop_requested
                    ):
                        self._condition.wait()

                    if self._stop_requested:
                        return

                    if self.status != "running":
                        return

                    env = self.datacenter.env

                    # Stop at the configured half-open time boundary.
                    if env.peek() >= self.config.simulation_time:
                        for server in self.datacenter.servers:
                            server.finalize_energy()

                        self.status = "completed"
                        self._condition.notify_all()
                        return

                    # Process exactly one SimPy event.
                    env.step()

                    self._condition.notify_all()

                    # Release the lock between simulation events.
                    self._condition.wait(
                        timeout=self.realtime_delay
                    )

        except Exception as exc:
            with self._condition:
                self.error = str(exc)
                self.status = "failed"
                self._condition.notify_all()

    def pause(self):
        with self._condition:
            if self.status != "running":
                raise RuntimeError(
                    "Only a running simulation can be paused."
                )

            self.status = "paused"
            self._condition.notify_all()

            return self.get_snapshot()

    def resume(self):
        with self._condition:
            if self.status != "paused":
                raise RuntimeError(
                    "Only a paused simulation can be resumed."
                )

            self.status = "running"
            self._condition.notify_all()

            return self.get_snapshot()

    def reset(self):
        with self._condition:
            self._stop_requested = True
            self._condition.notify_all()
            worker = self._thread

        if worker and worker.is_alive():
            worker.join(timeout=5)

            if worker.is_alive():
                raise RuntimeError(
                    "Simulation worker did not stop safely."
                )

        with self._condition:
            self.datacenter = None
            self._thread = None
            self.scheduler_name = None
            self.error = None
            self.status = "idle"
            self._stop_requested = False

            return self.get_snapshot()

    def get_snapshot(self):
        with self._condition:
            if self.datacenter is None:
                return {
                    "status": self.status,
                    "scheduler": None,
                    "simulation_time": 0.0,
                    "simulation_limit": self.config.simulation_time,
                    "progress_percent": 0.0,
                    "metrics": self._empty_metrics(),
                    "servers": [],
                    "tasks": [],
                    "telemetry": [],
                    "error": self.error,
                }

            dc = self.datacenter
            now = float(dc.env.now)

            # Bring energy accounting up to the current SimPy time.
            if self.status not in ("completed", "failed"):
                for server in dc.servers:
                    server.update_energy()

            latest = (
                dc.telemetry.snapshots[-1]
                if dc.telemetry.snapshots
                else {}
            )

            records = dc.task_records

            completed = [
                task for task in records
                if task["status"] == "completed"
            ]

            sla_met = sum(
                task["completion"] <= task["sla_deadline"]
                for task in completed
            )

            total_energy = sum(
                server.energy_kwh for server in dc.servers
            )

            server_data = []

            for server in dc.servers:
                power = server.energy_model.calculate_power(
                    server.cpu_utilization
                )

                server_data.append({
                    "server_id": server.server_id,
                    "cpu_utilization_percent": round(
                        server.cpu_utilization * 100, 2
                    ),
                    "ram_utilization_percent": round(
                        server.ram_utilization * 100, 2
                    ),
                    "available_cpu": round(
                        server.available_cpu, 2
                    ),
                    "available_ram_gb": round(
                        server.available_ram, 2
                    ),
                    "active_tasks": server.active_tasks,
                    "completed_tasks": server.completed_tasks,
                    "energy_kwh": round(
                        server.energy_kwh, 8
                    ),
                    "power_w": round(power, 2),
                })

            metrics = {
                "avg_cpu_utilization_percent": round(
                    latest.get(
                        "avg_cpu_utilization_percent", 0.0
                    ), 2
                ),
                "avg_ram_utilization_percent": round(
                    latest.get(
                        "avg_ram_utilization_percent", 0.0
                    ), 2
                ),
                "active_tasks": sum(
                    server.active_tasks for server in dc.servers
                ),
                "completed_tasks": len(completed),
                "pending_tasks": sum(
                    task["status"] == "pending"
                    for task in records
                ),
                "waiting_tasks": sum(
                    task["status"] == "waiting"
                    for task in records
                ),
                "running_tasks": sum(
                    task["status"] == "running"
                    for task in records
                ),
                "rejected_tasks": sum(
                    task["status"] == "rejected"
                    for task in records
                ),
                "total_tasks": len(records),
                "total_energy_kwh": round(total_energy, 8),
                "sla_met": sla_met,
                "sla_violated": len(completed) - sla_met,
                "sla_compliance_percent": round(
                    sla_met / len(completed) * 100, 2
                ) if completed else 0.0,
            }

            progress = min(
                now / self.config.simulation_time * 100,
                100.0,
            )

            return {
                "status": self.status,
                "scheduler": self.scheduler_name,
                "simulation_time": round(now, 3),
                "simulation_limit": self.config.simulation_time,
                "progress_percent": round(progress, 2),
                "metrics": metrics,
                "servers": server_data,
                "tasks": [
                    {
                        key: value
                        for key, value in task.items()
                    }
                    for task in records
                ],
                "telemetry": list(dc.telemetry.snapshots),
                "error": self.error,
            }

    @staticmethod
    def _empty_metrics():
        return {
            "avg_cpu_utilization_percent": 0.0,
            "avg_ram_utilization_percent": 0.0,
            "active_tasks": 0,
            "completed_tasks": 0,
            "pending_tasks": 0,
            "waiting_tasks": 0,
            "running_tasks": 0,
            "rejected_tasks": 0,
            "total_tasks": 0,
            "total_energy_kwh": 0.0,
            "sla_met": 0,
            "sla_violated": 0,
            "sla_compliance_percent": 0.0,
        }
