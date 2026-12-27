class TelemetryCollector:
    """
    Collects time-series resource telemetry from simulated servers.
    All utilization values are percentages.
    """

    def __init__(self, env, servers, sampling_interval=1.0):
        if sampling_interval <= 0:
            raise ValueError("Sampling interval must be positive")

        self.env = env
        self.servers = servers
        self.sampling_interval = sampling_interval
        self.snapshots = []

    def sample(self):
        server_count = len(self.servers)

        if server_count:
            cpu = sum(
                server.cpu_utilization for server in self.servers
            ) / server_count * 100

            ram = sum(
                server.ram_utilization for server in self.servers
            ) / server_count * 100
        else:
            cpu = 0.0
            ram = 0.0

        snapshot = {
            "timestamp": float(self.env.now),
            "avg_cpu_utilization_percent": cpu,
            "avg_ram_utilization_percent": ram,
            "active_tasks": sum(
                server.active_tasks for server in self.servers
            ),
            "server_count": server_count,
            "servers": [
                {
                    "server_id": server.server_id,
                    "cpu_utilization_percent": (
                        server.cpu_utilization * 100
                    ),
                    "ram_utilization_percent": (
                        server.ram_utilization * 100
                    ),
                    "active_tasks": server.active_tasks
                }
                for server in self.servers
            ]
        }

        self.snapshots.append(snapshot)
        return snapshot

    def run(self):
        # Capture the initial state at simulation time zero.
        self.sample()

        while True:
            yield self.env.timeout(self.sampling_interval)
            self.sample()
