
from dataclasses import dataclass
import random


@dataclass(frozen=True)
class Task:
    task_id: int
    cpu_required: float
    ram_required_gb: float
    duration: float
    arrival_time: float


def generate_workloads(config):
    rng = random.Random(config.random_seed)

    current_time = 0.0

    for task_id in range(1, config.task_count + 1):
        current_time += rng.expovariate(1 / config.arrival_mean)

        yield Task(
            task_id=task_id,
            cpu_required=rng.uniform(10, 70),
            ram_required_gb=rng.uniform(4, 32),
            duration=rng.uniform(5, 25),
            arrival_time=current_time
        )
