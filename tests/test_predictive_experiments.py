import json
from dataclasses import replace

import pandas as pd
import pytest

from config.settings import CONFIG
from app.evaluation.predictive_experiments import (
    run_predictive_experiments,
    _validate_experiment_inputs,
)


@pytest.fixture
def small_config():
    return replace(
        CONFIG,
        server_count=2,
        task_count=8,
        simulation_time=40,
    )


def test_training_and_testing_seeds_must_be_disjoint():
    with pytest.raises(ValueError, match="disjoint"):
        _validate_experiment_inputs(
            ("light",), (42, 43), (43, 44), "random_forest"
        )


def test_unknown_scheduling_model_is_rejected():
    with pytest.raises(ValueError, match="Unknown scheduling model"):
        _validate_experiment_inputs(
            ("light",), (42,), (43,), "unknown"
        )


def test_predictive_pipeline_generates_reports(small_config, tmp_path):
    result = run_predictive_experiments(
        config=small_config,
        patterns=("light",),
        train_seeds=(42,),
        test_seeds=(43,),
        output_dir=tmp_path,
    )

    assert len(result["forecast_results"]) == 3
    assert len(result["scheduling_results"]) == 4

    assert (tmp_path / "forecast_results.csv").exists()
    assert (tmp_path / "predictive_scheduling_results.csv").exists()
    assert (tmp_path / "forecast_aggregate_results.csv").exists()
    assert (tmp_path / "predictive_scheduling_aggregate.csv").exists()
    assert (tmp_path / "experiment_metadata.json").exists()

    forecast = pd.read_csv(tmp_path / "forecast_results.csv")
    scheduling = pd.read_csv(
        tmp_path / "predictive_scheduling_results.csv"
    )

    assert set(forecast["model"]) == {
        "naive", "linear_regression", "random_forest"
    }

    assert set(scheduling["scheduler"]) == {
        "first_fit", "best_fit", "eesa", "predictive"
    }

    metadata = json.loads(
        (tmp_path / "experiment_metadata.json").read_text()
    )

    assert metadata["training_seeds"] == [42]
    assert metadata["testing_seeds"] == [43]
    assert metadata["training_sample_count"] > 0


def test_pipeline_rejects_empty_patterns(small_config, tmp_path):
    with pytest.raises(ValueError, match="workload pattern"):
        run_predictive_experiments(
            config=small_config,
            patterns=(),
            train_seeds=(42,),
            test_seeds=(43,),
            output_dir=tmp_path,
        )
