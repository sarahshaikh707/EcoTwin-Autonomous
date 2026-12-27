
from pathlib import Path

import pandas as pd
import pytest

from dataclasses import replace

from config.settings import CONFIG
from app.simulation.experiment_workloads import (
    generate_experiment_workload
)
from app.evaluation.experiment_engine import run_experiments


# --------------------------------------------------
# 1. Workload Reproducibility
# --------------------------------------------------

def test_workload_generation_is_reproducible():
    config = replace(CONFIG, task_count=10)

    first = generate_experiment_workload(
        config=config,
        pattern="moderate",
        seed=42
    )

    second = generate_experiment_workload(
        config=config,
        pattern="moderate",
        seed=42
    )

    assert first == second


# --------------------------------------------------
# 2. Arrival Time Ordering
# --------------------------------------------------

def test_workload_arrivals_are_sorted():
    config = replace(CONFIG, task_count=20)

    tasks = generate_experiment_workload(
        config=config,
        pattern="bursty",
        seed=42
    )

    arrival_times = [
        task.arrival_time for task in tasks
    ]

    assert arrival_times == sorted(arrival_times)


# --------------------------------------------------
# 3. All Workload Patterns
# --------------------------------------------------

@pytest.mark.parametrize(
    "pattern",
    ["light", "moderate", "bursty"]
)
def test_all_workload_patterns_are_generated(pattern):
    config = replace(CONFIG, task_count=10)

    tasks = generate_experiment_workload(
        config=config,
        pattern=pattern,
        seed=42
    )

    assert len(tasks) == config.task_count


# --------------------------------------------------
# 4. Invalid Workload Pattern
# --------------------------------------------------

def test_unknown_workload_pattern_is_rejected():
    config = replace(CONFIG, task_count=5)

    with pytest.raises(ValueError):
        generate_experiment_workload(
            config=config,
            pattern="unknown",
            seed=42
        )


# --------------------------------------------------
# 5. Workload Task IDs
# --------------------------------------------------

def test_workload_contains_unique_task_ids():
    config = replace(CONFIG, task_count=20)

    tasks = generate_experiment_workload(
        config=config,
        pattern="moderate",
        seed=42
    )

    task_ids = [task.task_id for task in tasks]

    assert len(task_ids) == len(set(task_ids))
    assert len(task_ids) == config.task_count


# --------------------------------------------------
# 6. Experiment Dataset and Graph Generation
# --------------------------------------------------

def test_experiment_engine_creates_datasets_and_graphs(tmp_path):
    config = replace(
        CONFIG,
        server_count=2,
        task_count=8,
        simulation_time=100
    )

    result = run_experiments(
        config=config,
        patterns=["light"],
        seeds=[42],
        output_dir=tmp_path
    )

    assert result["experiment_count"] == 3
    assert len(result["results"]) == 3

    assert (tmp_path / "experiment_results.csv").exists()
    assert (tmp_path / "experiment_results.json").exists()
    assert (tmp_path / "aggregate_results.csv").exists()

    assert len(result["graph_files"]) == 5

    for graph in result["graph_files"]:
        assert Path(graph).exists()


# --------------------------------------------------
# 7. All Scheduling Algorithms Are Evaluated
# --------------------------------------------------

def test_experiment_results_contain_all_schedulers(tmp_path):
    config = replace(
        CONFIG,
        server_count=2,
        task_count=8,
        simulation_time=100
    )

    result = run_experiments(
        config=config,
        patterns=["moderate"],
        seeds=[42],
        output_dir=tmp_path
    )

    dataframe = pd.read_csv(result["csv_path"])

    expected_schedulers = {
        "first_fit",
        "best_fit",
        "eesa"
    }

    assert set(dataframe["scheduler"]) == expected_schedulers
    assert set(dataframe["workload_pattern"]) == {"moderate"}


# --------------------------------------------------
# 8. Aggregate Results Validation
# --------------------------------------------------

def test_aggregate_results_contain_mean_and_std(tmp_path):
    config = replace(
        CONFIG,
        server_count=2,
        task_count=8,
        simulation_time=100
    )

    run_experiments(
        config=config,
        patterns=["light"],
        seeds=[42, 43],
        output_dir=tmp_path
    )

    aggregate = pd.read_csv(
        tmp_path / "aggregate_results.csv"
    )

    assert len(aggregate) == 3

    assert "sla_compliance_percent_mean" in aggregate.columns
    assert "sla_compliance_percent_std" in aggregate.columns

    assert aggregate["sla_compliance_percent_mean"].notna().all()


# --------------------------------------------------
# 9. Experiment Record Completeness
# --------------------------------------------------

def test_experiment_records_contain_required_metrics(tmp_path):
    config = replace(
        CONFIG,
        server_count=2,
        task_count=8,
        simulation_time=100
    )

    result = run_experiments(
        config=config,
        patterns=["light"],
        seeds=[42],
        output_dir=tmp_path
    )

    required_columns = {
        "workload_pattern",
        "random_seed",
        "scheduler",
        "total_tasks",
        "completed_tasks",
        "rejected_tasks",
        "sla_violations",
        "completion_rate_percent",
        "sla_compliance_percent",
        "average_waiting_time_seconds",
        "average_turnaround_time_seconds",
        "estimated_energy_kwh",
        "throughput_tasks_per_second"
    }

    dataframe = pd.DataFrame(result["results"])

    assert required_columns.issubset(dataframe.columns)
