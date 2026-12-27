
import simpy

from app.simulation.server import Server
from app.simulation.workload import Task


def test_server_allocates_and_releases_resources():
    env = simpy.Environment()

    server = Server(
        env=env,
        server_id=1,
        cpu_capacity=100,
        ram_capacity=128,
        idle_power=100,
        max_power=250
    )

    task = Task(
        task_id=1,
        cpu_required=50,
        ram_required_gb=32,
        duration=10,
        arrival_time=0
    )

    assert server.can_allocate(task)

    env.process(server.run_task(task))
    env.run()

    assert server.available_cpu == 100
    assert server.available_ram == 128
    assert server.active_tasks == 0
    assert server.completed_tasks == 1


def test_server_energy_and_utilization_are_recorded():
    env = simpy.Environment()

    server = Server(
        env=env,
        server_id=1,
        cpu_capacity=100,
        ram_capacity=128,
        idle_power=100,
        max_power=250
    )

    task = Task(1, 50, 32, 10, 0)

    env.process(server.run_task(task))
    env.run()

    server.finalize_energy()

    assert server.energy_kwh > 0
    assert server.average_cpu_utilization(10) == 0.5
    assert server.average_ram_utilization(10) == 0.25
