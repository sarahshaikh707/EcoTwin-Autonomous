import pytest

from app.ml.forecaster import ResourceForecaster


def make_training_data():
    features = []
    targets = []

    for i in range(30):
        features.append({
            "cpu_lag_2": float(i),
            "cpu_lag_1": float(i + 1),
            "cpu_lag_0": float(i + 2),
            "ram_lag_2": float(i * 2),
            "ram_lag_1": float(i * 2 + 1),
            "ram_lag_0": float(i * 2 + 2)
        })

        targets.append({
            "cpu": float(i + 3),
            "ram": float(i * 2 + 3)
        })

    return features, targets


def test_models_train_successfully():
    features, targets = make_training_data()

    forecaster = ResourceForecaster().fit(features, targets)

    assert forecaster.trained is True
    assert "linear_regression" in forecaster.models
    assert "random_forest" in forecaster.models


def test_naive_forecast_uses_latest_observation():
    forecaster = ResourceForecaster()

    forecaster.fit(*make_training_data())

    prediction = forecaster.predict(
        "naive",
        {
            "cpu_lag_0": 45,
            "ram_lag_0": 60
        }
    )

    assert prediction == {"cpu": 45.0, "ram": 60.0}


@pytest.mark.parametrize(
    "model_name",
    ["linear_regression", "random_forest"]
)
def test_ml_models_produce_valid_predictions(model_name):
    features, targets = make_training_data()
    forecaster = ResourceForecaster().fit(features, targets)

    prediction = forecaster.predict(model_name, features[0])

    assert 0 <= prediction["cpu"] <= 100
    assert 0 <= prediction["ram"] <= 100


def test_predict_all_returns_three_models():
    features, targets = make_training_data()
    forecaster = ResourceForecaster().fit(features, targets)

    predictions = forecaster.predict_all(features[0])

    assert set(predictions) == {
        "naive",
        "linear_regression",
        "random_forest"
    }


def test_prediction_before_training_fails():
    forecaster = ResourceForecaster()

    with pytest.raises(RuntimeError):
        forecaster.predict("naive", {"cpu_lag_0": 10, "ram_lag_0": 20})


def test_empty_training_data_fails():
    with pytest.raises(ValueError):
        ResourceForecaster().fit([], [])


def test_mismatched_training_lengths_fail():
    features, targets = make_training_data()

    with pytest.raises(ValueError):
        ResourceForecaster().fit(features, targets[:-1])


def test_unknown_model_fails():
    forecaster = ResourceForecaster().fit(*make_training_data())

    with pytest.raises(ValueError):
        forecaster.predict("unknown", make_training_data()[0][0])
