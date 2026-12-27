import simpy

from app.simulation.server import Server
from app.simulation.workload import generate_workloads
from app.simulation.schedulers import FirstFitScheduler
from app.monitoring.telemetry import TelemetryCollector


class DataCenter:

    def __init__(
        self,
        config,
        scheduler=None,
        tasks=None,
        telemetry_interval=1.0
    ):

        self.config = config
        self.env = simpy.Environment()

        if config.sla_multiplier <= 0:
            raise ValueError("SLA multiplier must be positive")

        self.scheduler = scheduler or FirstFitScheduler()

        self.servers = [
            Server(
                env=self.env,
                server_id=i + 1,
                cpu_capacity=config.cpu_capacity,
                ram_capacity=config.ram_capacity_gb,
                idle_power=config.idle_power_w,
                max_power=config.max_power_w
            )
            for i in range(config.server_count)
        ]

        self.telemetry = TelemetryCollector(
            env=self.env,
            servers=self.servers,
            sampling_interval=telemetry_interval
        )

        self.tasks = (
            list(tasks)
            if tasks is not None
            else list(generate_workloads(config))
        )

        self.task_records = []

        for task in self.tasks:

            self.task_records.append({
                "task_id": task.task_id,
                "arrival": task.arrival_time,
                "server_id": None,
                "start": None,
                "completion": None,
                "waiting_time": None,
                "turnaround_time": None,
                "sla_deadline": (
                    task.arrival_time
                    + task.duration * config.sla_multiplier
                ),
                "status": "pending"
            })

        self.record_by_id = {
            record["task_id"]: record
            for record in self.task_records
        }

    def select_server(self, task):

        if hasattr(self.scheduler, "attach_telemetry"):
            self.scheduler.attach_telemetry(self.telemetry)

        return self.scheduler.select_server(
            self.servers,
            task
        )

    def process_task(self, task):

        record = self.record_by_id[task.task_id]

        arrival = self.env.now

        record["arrival"] = arrival
        record["status"] = "waiting"

        while True:

            server = self.select_server(task)

            if server is not None:
                break

            events = [
                server.capacity_changed
                for server in self.servers
                if server.active_tasks > 0
            ]

            if not events:
                record["status"] = "rejected"
                return

            yield self.env.any_of(events)

        start = self.env.now

        record["server_id"] = server.server_id
        record["start"] = start
        record["waiting_time"] = start - arrival
        record["status"] = "running"

        yield self.env.process(server.run_task(task))

        completion = self.env.now

        record["completion"] = completion
        record["turnaround_time"] = completion - arrival
        record["status"] = "completed"

    def generate_and_schedule(self):

        for task in self.tasks:

            delay = task.arrival_time - self.env.now

            yield self.env.timeout(delay)

            self.env.process(self.process_task(task))

    def run(self):

        # Start online telemetry collection.
        self.env.process(self.telemetry.run())

        self.env.process(self.generate_and_schedule())

        # Half-open simulation interval: [0, simulation_time).
        self.env.run(until=self.config.simulation_time)

        for server in self.servers:
            server.finalize_energy()

        return self.task_records
