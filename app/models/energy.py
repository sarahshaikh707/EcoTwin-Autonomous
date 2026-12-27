
class EnergyModel:

    def __init__(self, idle_power_w, max_power_w):

        if idle_power_w < 0 or max_power_w < idle_power_w:
            raise ValueError("Invalid power configuration")

        self.idle_power_w = idle_power_w
        self.max_power_w = max_power_w

    def calculate_power_components(self, cpu_utilization):

        utilization = max(0.0, min(1.0, cpu_utilization))

        idle_power = self.idle_power_w

        dynamic_power = (
            self.max_power_w - self.idle_power_w
        ) * utilization

        return idle_power, dynamic_power

    def calculate_power(self, cpu_utilization):

        idle_power, dynamic_power = (
            self.calculate_power_components(cpu_utilization)
        )

        return idle_power + dynamic_power

    @staticmethod
    def calculate_energy(power_w, duration_seconds):

        return power_w * duration_seconds / 3_600_000
