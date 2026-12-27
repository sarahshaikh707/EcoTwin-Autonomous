
import simpy
from dataclasses import replace

from config.settings import CONFIG
from app.simulation.server import Server
from app.simulation.workload import Task
from app.simulation.schedulers import (
    FirstFitScheduler,
    BestFitScheduler,
    EESAScheduler
)
from app.evaluation.benchmark import run_benchmark


def create_server(server_id, available_cpu=100, available_ram=100):

    server = Server(
        env=simpy.Environment(),
        server_id=server_id,
        cpu_capacity=100,
        ram_capacity=100,
        idle_power=100,
        max_power=250
    )

    server.available_cpu = available_cpu
    server.available_ram = available_ram

    return server


# --------------------------------------------------
# TEST 1: FIRST FIT
# --------------------------------------------------

def test_first_fit_selects_first_feasible_server():

    servers = [
        create_server(1, 80, 80),
        create_server(2, 90, 90)
    ]

    task = Task(1, 20, 20, 10, 0)

    selected = FirstFitScheduler().select_server(
        servers, task
    )

    assert selected.server_id == 1


# --------------------------------------------------
# TEST 2: BEST FIT
# --------------------------------------------------

def test_best_fit_selects_least_remaining_capacity():

    servers = [
        create_server(1, 70, 80),
        create_server(2, 50, 50)
    ]

    task = Task(1, 30, 20, 10, 0)

    selected = BestFitScheduler().select_server(
        servers, task
    )

    assert selected.server_id == 2


# --------------------------------------------------
# TEST 3: EESA
# --------------------------------------------------

def test_eesa_selects_lower_projected_score():

    servers = [
        create_server(1, 70, 80),
        create_server(2, 50, 50)
    ]

    task = Task(1, 30, 20, 10, 0)

    selected = EESAScheduler().select_server(
        servers, task
    )

    assert selected.server_id == 1


# --------------------------------------------------
# TEST 4: NO FEASIBLE SERVER
# --------------------------------------------------

def test_scheduler_returns_none_when_no_server_is_feasible():

    servers = [
        create_server(1, 10, 10),
        create_server(2, 15, 15)
    ]

    task = Task(1, 30, 20, 10, 0)

    schedulers = [
        FirstFitScheduler(),
        BestFitScheduler(),
        EESAScheduler()
    ]

    for scheduler in schedulers:

        assert scheduler.select_server(
            servers, task
        ) is None


# --------------------------------------------------
# TEST 5: INVALID EESA CONFIGURATION
# --------------------------------------------------

def test_eesa_rejects_negative_ram_penalty():

    try:
        EESAScheduler(ram_penalty_factor=-0.1)
        assert False, "Expected ValueError"
    except ValueError:
        pass


# --------------------------------------------------
# TEST 6: BENCHMARK RUNS ALL ALGORITHMS
# --------------------------------------------------

def test_benchmark_runs_all_schedulers():

    config = replace(
        CONFIG,
        server_count=2,
        task_count=8,
        simulation_time=100,
        arrival_mean=2
    )

    results = run_benchmark(config)

    assert set(results.keys()) == {
        "first_fit",
        "best_fit",
        "eesa"
    }

    for result in results.values():

        assert "metrics" in result
        assert "task_records" in result

        assert len(result["task_records"]) == config.task_count


# --------------------------------------------------
# TEST 7: BENCHMARK USES IDENTICAL WORKLOADS
# --------------------------------------------------

def test_benchmark_uses_identical_workloads():

    config = replace(
        CONFIG,
        server_count=2,
        task_count=8,
        simulation_time=100,
        arrival_mean=2
    )

    results = run_benchmark(config)

    first_fit_records = results["first_fit"]["task_records"]

    for name in ["best_fit", "eesa"]:

        other_records = results[name]["task_records"]

        assert [
            record["task_id"] for record in first_fit_records
        ] == [
            record["task_id"] for record in other_records
        ]

        assert [
            record["arrival"] for record in first_fit_records
        ] == [
            record["arrival"] for record in other_records
        ]
