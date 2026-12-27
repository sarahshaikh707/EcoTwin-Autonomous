
import random

from app.simulation.workload import Task


WORKLOAD_PROFILES = {
    "light": {
        "cpu": (10, 40),
        "ram": (4, 24),
        "duration": (5, 15),
        "arrival_mean": 6.0
    },
    "moderate": {
        "cpu": (20, 70),
        "ram": (8, 48),
        "duration": (8, 25),
        "arrival_mean": 3.0
    },
    "bursty": {
        "cpu": (20, 80),
        "ram": (16, 64),
        "duration": (10, 30),
        "arrival_mean": 3.0
    }
}


def generate_experiment_workload(config, pattern, seed=None):

    if pattern not in WORKLOAD_PROFILES:
        raise ValueError(f"Unknown workload pattern: {pattern}")

    rng = random.Random(
        config.random_seed if seed is None else seed
    )

    profile = WORKLOAD_PROFILES[pattern]
    tasks = []
    current_time = 0.0

    for task_id in range(1, config.task_count + 1):

        if pattern == "bursty":

            # Five tasks arrive in each short burst.
            group_index = (task_id - 1) // 5
            current_time = (
                group_index * 4.5 + rng.uniform(0, 1.5)
            )

        else:

            current_time += rng.expovariate(
                1 / profile["arrival_mean"]
            )

        tasks.append(
            Task(
                task_id=task_id,
                cpu_required=rng.uniform(*profile["cpu"]),
                ram_required_gb=rng.uniform(*profile["ram"]),
                duration=rng.uniform(*profile["duration"]),
                arrival_time=current_time
            )
        )

    # Tasks must be processed in chronological arrival order.
    tasks.sort(key=lambda task: (task.arrival_time, task.task_id))

    return tasks
