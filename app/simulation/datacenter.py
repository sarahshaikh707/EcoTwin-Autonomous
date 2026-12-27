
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

        self.task_records = []

    def select_server(self, task):
        for server in self.servers:
            if server.can_allocate(task):
                return server

        return None

    def process_task(self, task):
        arrival = self.env.now

        server = self.select_server(task)

        while server is None:
            events = [
                s.capacity_changed
                for s in self.servers
                if s.active_tasks > 0
            ]

            if not events:
                self.task_records.append({
                    "task_id": task.task_id,
                    "status": "rejected",
                    "arrival": arrival
                })
                return

            yield self.env.any_of(events)
            server = self.select_server(task)

        start = self.env.now

        yield self.env.process(server.run_task(task))

        completion = self.env.now

        self.task_records.append({
            "task_id": task.task_id,
            "server_id": server.server_id,
            "arrival": arrival,
            "start": start,
            "completion": completion,
            "waiting_time": start - arrival,
            "turnaround_time": completion - arrival,
            "status": "completed"
        })

    def generate_and_schedule(self):
        for task in generate_workloads(self.config):
            delay = task.arrival_time - self.env.now
            yield self.env.timeout(delay)

            self.env.process(self.process_task(task))

    def run(self):
        self.env.process(self.generate_and_schedule())

        self.env.run(until=self.config.simulation_time)

        for server in self.servers:
            server.finalize_energy()

        return self.task_records
