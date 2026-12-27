"""Leakage-safe training and held-out evaluation for EcoTwin Autonomous."""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px

from app.evaluation.metrics import calculate_metrics
from app.ml.evaluation import evaluate_forecasts
from app.ml.features import build_supervised_dataset
from app.ml.forecaster import ResourceForecaster
from app.simulation.datacenter import DataCenter
from app.simulation.experiment_workloads import (
    WORKLOAD_PROFILES,
    generate_experiment_workload,
)
from app.simulation.predictive_scheduler import PredictiveScheduler
from app.simulation.schedulers import (
    BestFitScheduler,
    EESAScheduler,
    FirstFitScheduler,
)


WORKLOAD_PATTERNS = ("light", "moderate", "bursty")
TRAIN_SEEDS = tuple(range(42, 47))
TEST_SEEDS = tuple(range(47, 52))

HISTORY_STEPS = 5
HORIZON_STEPS = 5

FORECAST_MODELS = (
    "naive",
    "linear_regression",
    "random_forest",
)

SCHEDULERS = (
    "first_fit",
    "best_fit",
    "eesa",
    "predictive",
)


def _validate_experiment_inputs(
    patterns, train_seeds, test_seeds, scheduling_model
):
    if not patterns:
        raise ValueError("At least one workload pattern is required")

    unknown = set(patterns) - set(WORKLOAD_PROFILES)
    if unknown:
        raise ValueError(f"Unknown workload patterns: {sorted(unknown)}")

    if not train_seeds or not test_seeds:
        raise ValueError("Training and testing seeds cannot be empty")

    if len(set(train_seeds)) != len(train_seeds):
        raise ValueError("Training seeds must be unique")

    if len(set(test_seeds)) != len(test_seeds):
        raise ValueError("Testing seeds must be unique")

    overlap = set(train_seeds) & set(test_seeds)
    if overlap:
        raise ValueError(
            f"Training and testing seeds must be disjoint: {sorted(overlap)}"
        )

    if scheduling_model not in FORECAST_MODELS:
        raise ValueError(f"Unknown scheduling model: {scheduling_model}")


def _collect_telemetry(config, pattern, seed):
    """Run an independent Best Fit simulation and return its telemetry."""
    tasks = generate_experiment_workload(config, pattern, seed)

    datacenter = DataCenter(
        config=config,
        scheduler=BestFitScheduler(),
        tasks=tasks,
    )

    datacenter.run()
    return datacenter.telemetry.snapshots


def _train_forecaster(config, patterns, train_seeds):
    all_features = []
    all_targets = []
    training_runs = []

    for pattern in patterns:
        for seed in train_seeds:
            snapshots = _collect_telemetry(config, pattern, seed)

            features, targets = build_supervised_dataset(
                snapshots,
                history_steps=HISTORY_STEPS,
                horizon_steps=HORIZON_STEPS,
            )

            all_features.extend(features)
            all_targets.extend(targets)

            training_runs.append({
                "workload_pattern": pattern,
                "random_seed": seed,
                "telemetry_snapshots": len(snapshots),
                "training_samples": len(features),
            })

            print(
                f"Training data: {pattern} | seed {seed} "
                f"| {len(features)} samples"
            )

    if not all_features:
        raise ValueError(
            "No training samples generated. Increase simulation_time."
        )

    forecaster = ResourceForecaster(random_state=42)
    forecaster.fit(all_features, all_targets)

    return forecaster, training_runs, len(all_features)


def _evaluate_forecasting(
    config, forecaster, patterns, test_seeds
):
    rows = []

    for pattern in patterns:
        for seed in test_seeds:
            # Held-out telemetry is never used to fit the models.
            snapshots = _collect_telemetry(config, pattern, seed)

            features, actual = build_supervised_dataset(
                snapshots,
                history_steps=HISTORY_STEPS,
                horizon_steps=HORIZON_STEPS,
            )

            if not features:
                raise ValueError(
                    f"Insufficient test telemetry: {pattern}, seed {seed}"
                )

            for model_name in FORECAST_MODELS:
                predicted = [
                    forecaster.predict(model_name, row)
                    for row in features
                ]

                evaluation = evaluate_forecasts(actual, predicted)

                rows.append({
                    "workload_pattern": pattern,
                    "random_seed": seed,
                    "model": model_name,
                    "samples": len(actual),
                    "cpu_mae": evaluation["cpu"]["mae"],
                    "cpu_rmse": evaluation["cpu"]["rmse"],
                    "cpu_r2": evaluation["cpu"]["r2"],
                    "ram_mae": evaluation["ram"]["mae"],
                    "ram_rmse": evaluation["ram"]["rmse"],
                    "ram_r2": evaluation["ram"]["r2"],
                })

            print(f"Forecast evaluation: {pattern} | seed {seed}")

    return rows


def _run_scheduler_comparison(
    config, forecaster, patterns, test_seeds, scheduling_model
):
    rows = []

    for pattern in patterns:
        for seed in test_seeds:
            # Generate the workload once and reuse its immutable tasks.
            tasks = generate_experiment_workload(config, pattern, seed)

            schedulers = {
                "first_fit": FirstFitScheduler(),
                "best_fit": BestFitScheduler(),
                "eesa": EESAScheduler(),
                "predictive": PredictiveScheduler(
                    forecaster=forecaster,
                    model_name=scheduling_model,
                    history_steps=HISTORY_STEPS,
                    fallback_scheduler=BestFitScheduler(),
                ),
            }

            for scheduler_name, scheduler in schedulers.items():
                datacenter = DataCenter(
                    config=config,
                    scheduler=scheduler,
                    tasks=tasks,
                )

                records = datacenter.run()

                metrics = calculate_metrics(
                    records,
                    datacenter.servers,
                    config.simulation_time,
                )

                # Keep scalar metrics in tabular output.
                row = {
                    "workload_pattern": pattern,
                    "random_seed": seed,
                    "scheduler": scheduler_name,
                    "forecast_model": (
                        scheduling_model
                        if scheduler_name == "predictive"
                        else None
                    ),
                    "total_tasks": metrics["total_tasks"],
                }

                row.update({
                    key: value
                    for key, value in metrics.items()
                    if isinstance(value, (int, float, bool))
                    and not isinstance(value, complex)
                })

                rows.append(row)

            print(f"Scheduling evaluation: {pattern} | seed {seed}")

    return rows


def _save_results(output_path, forecast_rows, scheduling_rows):
    output_path.mkdir(parents=True, exist_ok=True)

    forecast_df = pd.DataFrame(forecast_rows)
    scheduling_df = pd.DataFrame(scheduling_rows)

    forecast_csv = output_path / "forecast_results.csv"
    scheduling_csv = output_path / "predictive_scheduling_results.csv"

    forecast_df.to_csv(forecast_csv, index=False)
    scheduling_df.to_csv(scheduling_csv, index=False)

    forecast_aggregate = (
        forecast_df.groupby(["workload_pattern", "model"])
        .agg({
            "cpu_mae": ["mean", "std"],
            "cpu_rmse": ["mean", "std"],
            "cpu_r2": ["mean", "std"],
            "ram_mae": ["mean", "std"],
            "ram_rmse": ["mean", "std"],
            "ram_r2": ["mean", "std"],
        })
    )

    forecast_aggregate.columns = [
        f"{metric}_{stat}"
        for metric, stat in forecast_aggregate.columns
    ]
    forecast_aggregate = forecast_aggregate.reset_index().fillna(0)

    scheduling_metrics = [
        "sla_compliance_percent",
        "average_waiting_time_seconds",
        "average_turnaround_time_seconds",
        "estimated_energy_kwh",
        "throughput_tasks_per_second",
        "average_cpu_utilization_percent",
        "average_ram_utilization_percent",
        "completion_rate_percent",
    ]

    scheduling_aggregate = (
        scheduling_df.groupby(["workload_pattern", "scheduler"])[
            scheduling_metrics
        ]
        .agg(["mean", "std"])
    )

    scheduling_aggregate.columns = [
        f"{metric}_{stat}"
        for metric, stat in scheduling_aggregate.columns
    ]
    scheduling_aggregate = scheduling_aggregate.reset_index().fillna(0)

    forecast_aggregate_path = (
        output_path / "forecast_aggregate_results.csv"
    )
    scheduling_aggregate_path = (
        output_path / "predictive_scheduling_aggregate.csv"
    )

    forecast_aggregate.to_csv(forecast_aggregate_path, index=False)
    scheduling_aggregate.to_csv(
        scheduling_aggregate_path, index=False
    )

    # Forecasting accuracy comparison.
    forecast_long = forecast_aggregate.melt(
        id_vars=["workload_pattern", "model"],
        value_vars=["cpu_mae_mean", "ram_mae_mean"],
        var_name="resource",
        value_name="mean_mae",
    )

    forecast_figure = px.bar(
        forecast_long,
        x="workload_pattern",
        y="mean_mae",
        color="model",
        facet_col="resource",
        barmode="group",
        title="Held-out Forecast MAE Comparison",
    )
    forecast_figure.update_layout(template="plotly_white")
    forecast_graph = output_path / "forecast_mae_comparison.html"
    forecast_figure.write_html(str(forecast_graph))

    # Scheduling comparison graphs.
    graph_files = [str(forecast_graph)]

    graph_metrics = {
        "sla_compliance_percent_mean": "SLA Compliance (%)",
        "average_waiting_time_seconds_mean": "Average Waiting Time (s)",
        "estimated_energy_kwh_mean": "Estimated Energy (kWh)",
    }

    for metric, title in graph_metrics.items():
        figure = px.bar(
            scheduling_aggregate,
            x="workload_pattern",
            y=metric,
            color="scheduler",
            barmode="group",
            title=f"{title} - Scheduler Comparison",
        )
        figure.update_layout(template="plotly_white")

        graph_path = output_path / f"{metric}_comparison.html"
        figure.write_html(str(graph_path))
        graph_files.append(str(graph_path))

    return {
        "forecast_csv": str(forecast_csv),
        "scheduling_csv": str(scheduling_csv),
        "forecast_aggregate_csv": str(forecast_aggregate_path),
        "scheduling_aggregate_csv": str(scheduling_aggregate_path),
        "graph_files": graph_files,
    }


def run_predictive_experiments(
    config,
    patterns=WORKLOAD_PATTERNS,
    train_seeds=TRAIN_SEEDS,
    test_seeds=TEST_SEEDS,
    output_dir="reports/predictive_experiments",
    scheduling_model="random_forest",
):
    patterns = tuple(patterns)
    train_seeds = tuple(train_seeds)
    test_seeds = tuple(test_seeds)

    _validate_experiment_inputs(
        patterns,
        train_seeds,
        test_seeds,
        scheduling_model,
    )

    print("\n========== TRAINING FORECAST MODELS ==========")

    forecaster, training_runs, training_sample_count = (
        _train_forecaster(config, patterns, train_seeds)
    )

    print("\n========== HELD-OUT FORECAST EVALUATION ==========")

    forecast_rows = _evaluate_forecasting(
        config, forecaster, patterns, test_seeds
    )

    print("\n========== SCHEDULER COMPARISON ==========")

    scheduling_rows = _run_scheduler_comparison(
        config,
        forecaster,
        patterns,
        test_seeds,
        scheduling_model,
    )

    output_path = Path(output_dir)

    saved = _save_results(
        output_path,
        forecast_rows,
        scheduling_rows,
    )

    metadata = {
        "training_seeds": list(train_seeds),
        "testing_seeds": list(test_seeds),
        "workload_patterns": list(patterns),
        "history_steps": HISTORY_STEPS,
        "forecast_horizon_steps": HORIZON_STEPS,
        "training_sample_count": training_sample_count,
        "training_runs": training_runs,
        "forecast_models": list(FORECAST_MODELS),
        "scheduling_model": scheduling_model,
        "schedulers": list(SCHEDULERS),
        "forecast_evaluation_runs": len(forecast_rows),
        "scheduling_evaluation_runs": len(scheduling_rows),
        "energy_note": (
            "Energy values are simulation estimates from the project's "
            "simplified energy model, not physical measurements."
        ),
        "files": saved,
    }

    metadata_path = output_path / "experiment_metadata.json"
    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("\n========== EXPERIMENTS COMPLETED ==========")
    print(f"Training samples: {training_sample_count}")
    print(f"Forecast evaluation rows: {len(forecast_rows)}")
    print(f"Scheduling evaluation rows: {len(scheduling_rows)}")
    print(f"Reports: {output_path.resolve()}")

    return {
        "metadata": metadata,
        "forecast_results": forecast_rows,
        "scheduling_results": scheduling_rows,
        "output_dir": str(output_path),
        **saved,
    }
