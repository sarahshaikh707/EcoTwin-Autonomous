
from app.simulation.datacenter import DataCenter
from app.simulation.schedulers import (
    FirstFitScheduler,
    BestFitScheduler,
    EESAScheduler
)
from app.evaluation.metrics import calculate_metrics


def run_benchmark(config, schedulers=None):

    if schedulers is None:
        schedulers = {
            "first_fit": FirstFitScheduler(),
            "best_fit": BestFitScheduler(),
            "eesa": EESAScheduler()
        }

    results = {}

    for name, scheduler in schedulers.items():

        datacenter = DataCenter(
            config=config,
            scheduler=scheduler
        )

        records = datacenter.run()

        metrics = calculate_metrics(
            records,
            datacenter.servers,
            config.simulation_time
        )

        results[name] = {
            "scheduler": name,
            "metrics": metrics,
            "task_records": records
        }

    return results
