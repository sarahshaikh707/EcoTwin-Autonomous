from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression


class ResourceForecaster:
    """Forecast future CPU and RAM utilization."""

    def __init__(self, random_state=42):
        self.random_state = random_state
        self.models = {
            "linear_regression": LinearRegression(),
            "random_forest": RandomForestRegressor(
                n_estimators=100,
                max_depth=8,
                min_samples_leaf=2,
                random_state=random_state,
                n_jobs=-1
            )
        }
        self.feature_names = None
        self.trained = False

    def fit(self, features, targets):
        if not features or not targets:
            raise ValueError("Training data cannot be empty")

        if len(features) != len(targets):
            raise ValueError("Features and targets must have equal lengths")

        self.feature_names = list(features[0].keys())

        if any(list(row.keys()) != self.feature_names for row in features):
            raise ValueError("All feature rows must have identical columns")

        x = [
            [row[name] for name in self.feature_names]
            for row in features
        ]

        y = [
            [target["cpu"], target["ram"]]
            for target in targets
        ]

        for model in self.models.values():
            model.fit(x, y)

        self.trained = True
        return self

    def predict(self, model_name, feature_row):
        if not self.trained:
            raise RuntimeError("Forecaster has not been trained")

        if model_name not in self.models and model_name != "naive":
            raise ValueError(f"Unknown model: {model_name}")

        if model_name == "naive":
            return {
                "cpu": float(feature_row["cpu_lag_0"]),
                "ram": float(feature_row["ram_lag_0"])
            }

        x = [[feature_row[name] for name in self.feature_names]]
        prediction = self.models[model_name].predict(x)[0]

        return {
            "cpu": float(max(0.0, min(100.0, prediction[0]))),
            "ram": float(max(0.0, min(100.0, prediction[1])))
        }

    def predict_all(self, feature_row):
        return {
            name: self.predict(name, feature_row)
            for name in ("naive", "linear_regression", "random_forest")
        }
