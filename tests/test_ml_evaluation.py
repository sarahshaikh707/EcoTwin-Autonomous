import pytest

from app.ml.evaluation import evaluate_forecasts


def test_forecast_metrics():
    actual = [
        {"cpu": 20, "ram": 30},
        {"cpu": 40, "ram": 50},
        {"cpu": 60, "ram": 70}
    ]

    predicted = [
        {"cpu": 22, "ram": 32},
        {"cpu": 38, "ram": 48},
        {"cpu": 62, "ram": 72}
    ]

    results = evaluate_forecasts(actual, predicted)

    assert results["cpu"]["mae"] == pytest.approx(2)
    assert results["ram"]["mae"] == pytest.approx(2)
    assert results["cpu"]["rmse"] == pytest.approx(2)
    assert results["ram"]["rmse"] == pytest.approx(2)
    assert results["cpu"]["r2"] is not None


def test_empty_evaluation_fails():
    with pytest.raises(ValueError):
        evaluate_forecasts([], [])


def test_mismatched_lengths_fail():
    with pytest.raises(ValueError):
        evaluate_forecasts(
            [{"cpu": 20, "ram": 30}],
            []
        )


def test_single_sample_has_no_r2():
    result = evaluate_forecasts(
        [{"cpu": 20, "ram": 30}],
        [{"cpu": 22, "ram": 28}]
    )

    assert result["cpu"]["r2"] is None
    assert result["ram"]["r2"] is None
