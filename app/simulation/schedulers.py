
class FirstFitScheduler:
    """Select the first server that can accommodate the task."""

    name = "first_fit"

    def select_server(self, servers, task):
        for server in servers:
            if server.can_allocate(task):
                return server

        return None


class BestFitScheduler:
    """
    Select the feasible server with the least normalized
    unused CPU and RAM capacity after allocation.
    """

    name = "best_fit"

    def select_server(self, servers, task):
        candidates = []

        for server in servers:
            if not server.can_allocate(task):
                continue

            remaining_cpu = (
                server.available_cpu - task.cpu_required
            ) / server.cpu_capacity

            remaining_ram = (
                server.available_ram - task.ram_required_gb
            ) / server.ram_capacity

            score = remaining_cpu + remaining_ram

            candidates.append((score, server.server_id, server))

        if not candidates:
            return None

        return min(candidates, key=lambda item: (item[0], item[1]))[2]


class EESAScheduler:
    """
    Energy-aware heuristic.

    Scores feasible servers using estimated power after allocation
    and a RAM-pressure penalty. This is a placement heuristic,
    not a guarantee of total data-center energy savings.
    """

    name = "eesa"

    def __init__(self, ram_penalty_factor=0.25):
        if ram_penalty_factor < 0:
            raise ValueError("RAM penalty factor cannot be negative")

        self.ram_penalty_factor = ram_penalty_factor

    def select_server(self, servers, task):
        candidates = []

        for server in servers:
            if not server.can_allocate(task):
                continue

            projected_cpu = (
                server.cpu_capacity
                - server.available_cpu
                + task.cpu_required
            ) / server.cpu_capacity

            projected_ram = (
                server.ram_capacity
                - server.available_ram
                + task.ram_required_gb
            ) / server.ram_capacity

            energy_model = server.energy_model

            projected_power = (
                energy_model.idle_power_w
                + (
                    energy_model.max_power_w
                    - energy_model.idle_power_w
                ) * projected_cpu
            )

            ram_penalty = (
                energy_model.max_power_w
                - energy_model.idle_power_w
            ) * self.ram_penalty_factor * projected_ram

            score = projected_power + ram_penalty

            candidates.append((score, server.server_id, server))

        if not candidates:
            return None

        return min(candidates, key=lambda item: (item[0], item[1]))[2]
