from math import sqrt

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def evaluate_forecasts(actual, predicted):
    """
    Evaluate CPU and RAM forecasts independently.

    Both arguments must be lists of dictionaries containing
    cpu and ram values.
    """

    if not actual or not predicted:
        raise ValueError("Evaluation data cannot be empty")

    if len(actual) != len(predicted):
        raise ValueError("Actual and predicted lengths must match")

    results = {}

    for resource in ("cpu", "ram"):
        y_true = [float(row[resource]) for row in actual]
        y_pred = [float(row[resource]) for row in predicted]

        mae = mean_absolute_error(y_true, y_pred)
        mse = mean_squared_error(y_true, y_pred)

        results[resource] = {
            "mae": float(mae),
            "rmse": float(sqrt(mse)),
            "r2": (
                float(r2_score(y_true, y_pred))
                if len(y_true) >= 2 else None
            )
        }

    return results
