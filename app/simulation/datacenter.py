
import simpy

from app.simulation.server import Server
from app.simulation.workload import generate_workloads


class DataCenter:

    def __init__(self, config):
        self.config = config
        self.env = simpy.Environment()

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

        self.tasks = list(generate_workloads(config))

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
                "status": "pending"
            })

        self.record_by_id = {
            record["task_id"]: record
            for record in self.task_records
        }

    def select_server(self, task):
        # Baseline First Fit scheduling.
        for server in self.servers:
            if server.can_allocate(task):
                return server

        return None

    def process_task(self, task):
        record = self.record_by_id[task.task_id]

        arrival = self.env.now
        record["arrival"] = arrival
        record["status"] = "waiting"

        while True:

            server = self.select_server(task)

            if server is not None:
                break

            # Wait until a running task releases resources.
            events = [
                server.capacity_changed
                for server in self.servers
                if server.active_tasks > 0
            ]

            # No active task can release capacity.
            # The task cannot be accommodated.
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

        self.env.process(self.generate_and_schedule())

        # Simulation uses the interval [0, simulation_time).
        self.env.run(until=self.config.simulation_time)

        # Integrate energy and utilization up to the horizon.
        for server in self.servers:
            server.finalize_energy()

        return self.task_records
