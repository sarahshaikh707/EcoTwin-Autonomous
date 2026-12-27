from config.settings import CONFIG
from app.evaluation.predictive_experiments import (
    run_predictive_experiments,
)


if __name__ == "__main__":
    run_predictive_experiments(CONFIG)
