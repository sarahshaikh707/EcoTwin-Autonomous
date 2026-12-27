
import json
from pathlib import Path
from statistics import mean, pstdev

import pandas as pd
import plotly.express as px

from app.evaluation.benchmark import run_benchmark
from app.simulation.experiment_workloads import (
    generate_experiment_workload
)


WORKLOAD_PATTERNS = ("light", "moderate", "bursty")

ALGORITHMS = ("first_fit", "best_fit", "eesa")

METRICS = {
    "sla_compliance_percent": "SLA Compliance (%)",
    "average_waiting_time_seconds": "Average Waiting Time (s)",
    "average_turnaround_time_seconds": "Average Turnaround Time (s)",
    "estimated_energy_kwh": "Estimated Energy (kWh)",
    "throughput_tasks_per_second": "Throughput (tasks/s)"
}


def run_experiments(
    config,
    patterns=WORKLOAD_PATTERNS,
    seeds=range(42, 52),
    output_dir="reports/experiments"
):

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    rows = []

    for pattern in patterns:

        for seed in seeds:

            tasks = generate_experiment_workload(
                config,
                pattern,
                seed
            )

            benchmark_results = run_benchmark(
                config,
                tasks=tasks
            )

            for algorithm in ALGORITHMS:

                metrics = benchmark_results[algorithm]["metrics"]

                row = {
                    "workload_pattern": pattern,
                    "random_seed": seed,
                    "scheduler": algorithm,
                    "total_tasks": metrics["total_tasks"],
                    "completed_tasks": metrics["completed_tasks"],
                    "rejected_tasks": metrics["rejected_tasks"],
                    "sla_violations": metrics["sla_violations"],
                    "completion_rate_percent": (
                        metrics["completion_rate_percent"]
                    )
                }

                for metric in METRICS:
                    row[metric] = metrics[metric]

                rows.append(row)

            print(
                f"Completed: {pattern} workload | seed {seed}"
            )

    if not rows:
        raise ValueError("No experiments were executed")

    # Save individual experiment results.
    csv_path = output_path / "experiment_results.csv"
    json_path = output_path / "experiment_results.json"

    dataframe = pd.DataFrame(rows)

    dataframe.to_csv(csv_path, index=False)

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(rows, file, indent=4)

    # Calculate mean and population standard deviation.
    grouping = ["workload_pattern", "scheduler"]

    aggregate = dataframe.groupby(grouping).agg(
        {
            metric: ["mean", "std"]
            for metric in METRICS
        }
    )

    aggregate.columns = [
        f"{metric}_{statistic}"
        for metric, statistic in aggregate.columns
    ]

    aggregate = aggregate.reset_index()

    # A single experiment has zero variation.
    aggregate = aggregate.fillna(0)

    aggregate_path = output_path / "aggregate_results.csv"
    aggregate.to_csv(aggregate_path, index=False)

    # Generate individual comparison graphs.
    graph_files = []

    for metric, title in METRICS.items():

        figure = px.bar(
            aggregate,
            x="workload_pattern",
            y=f"{metric}_mean",
            color="scheduler",
            barmode="group",
            title=f"{title} - Scheduler Comparison",
            labels={
                "workload_pattern": "Workload Pattern",
                f"{metric}_mean": title,
                "scheduler": "Scheduling Algorithm"
            }
        )

        figure.update_layout(
            template="plotly_white",
            legend_title_text="Scheduler"
        )

        graph_path = output_path / f"{metric}_comparison.html"

        figure.write_html(str(graph_path))

        graph_files.append(str(graph_path))

    return {
        "results": rows,
        "aggregate": aggregate,
        "csv_path": str(csv_path),
        "json_path": str(json_path),
        "aggregate_path": str(aggregate_path),
        "graph_files": graph_files,
        "experiment_count": len(rows)
    }
