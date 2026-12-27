
from app.models.energy import EnergyModel


class Server:

    def __init__(
        self,
        env,
        server_id,
        cpu_capacity,
        ram_capacity,
        idle_power,
        max_power
    ):

        self.env = env
        self.server_id = server_id

        self.cpu_capacity = cpu_capacity
        self.ram_capacity = ram_capacity

        self.available_cpu = cpu_capacity
        self.available_ram = ram_capacity

        self.active_tasks = 0
        self.completed_tasks = 0

        self.energy_model = EnergyModel(
            idle_power,
            max_power
        )

        self.idle_energy_kwh = 0.0
        self.dynamic_energy_kwh = 0.0
        self.energy_kwh = 0.0

        self.last_update = 0.0

        self.cpu_utilization_area = 0.0
        self.ram_utilization_area = 0.0

        self.capacity_changed = env.event()

    @property
    def cpu_utilization(self):

        return 1.0 - self.available_cpu / self.cpu_capacity

    @property
    def ram_utilization(self):

        return 1.0 - self.available_ram / self.ram_capacity

    def can_allocate(self, task):

        return (
            task.cpu_required <= self.available_cpu
            and task.ram_required_gb <= self.available_ram
        )

    def update_energy(self):

        elapsed = self.env.now - self.last_update

        if elapsed <= 0:
            return

        cpu_util = self.cpu_utilization
        ram_util = self.ram_utilization

        idle_power, dynamic_power = (
            self.energy_model.calculate_power_components(cpu_util)
        )

        self.idle_energy_kwh += (
            self.energy_model.calculate_energy(
                idle_power, elapsed
            )
        )

        self.dynamic_energy_kwh += (
            self.energy_model.calculate_energy(
                dynamic_power, elapsed
            )
        )

        self.energy_kwh = (
            self.idle_energy_kwh + self.dynamic_energy_kwh
        )

        self.cpu_utilization_area += cpu_util * elapsed
        self.ram_utilization_area += ram_util * elapsed

        self.last_update = self.env.now

    def average_cpu_utilization(self, simulation_time):

        if simulation_time <= 0:
            return 0.0

        return self.cpu_utilization_area / simulation_time

    def average_ram_utilization(self, simulation_time):

        if simulation_time <= 0:
            return 0.0

        return self.ram_utilization_area / simulation_time

    def average_power(self, simulation_time):

        if simulation_time <= 0:
            return 0.0

        return self.energy_kwh * 3_600_000 / simulation_time

    def run_task(self, task):

        self.update_energy()

        self.available_cpu -= task.cpu_required
        self.available_ram -= task.ram_required_gb

        self.active_tasks += 1

        try:

            yield self.env.timeout(task.duration)

        finally:

            self.update_energy()

            self.available_cpu += task.cpu_required
            self.available_ram += task.ram_required_gb

            self.active_tasks -= 1
            self.completed_tasks += 1

            old_event = self.capacity_changed
            self.capacity_changed = self.env.event()

            old_event.succeed()

    def finalize_energy(self):

        self.update_energy()
