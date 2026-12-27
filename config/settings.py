
from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationConfig:
    server_count: int = 10
    cpu_capacity: float = 100.0
    ram_capacity_gb: float = 128.0

    idle_power_w: float = 100.0
    max_power_w: float = 250.0

    simulation_time: float = 180.0
    task_count: int = 30
    arrival_mean: float = 3.0
    random_seed: int = 42

    # A task gets 1.5 times its execution duration as its SLA allowance.
    sla_multiplier: float = 1.5


CONFIG = SimulationConfig()

