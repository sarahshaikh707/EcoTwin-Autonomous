
from dataclasses import replace

from config.settings import CONFIG
from app.evaluation.experiment_engine import (
    run_experiments,
    WORKLOAD_PATTERNS
)


def main():

    experiment_config = replace(
        CONFIG,
        task_count=150,
        simulation_time=180
    )

    seeds = range(42, 52)

    print("\n" + "=" * 75)
    print("       ECOTWIN AUTONOMOUS - EXPERIMENT ENGINE")
    print("=" * 75)

    print(f"\nServers          : {experiment_config.server_count}")
    print(f"Tasks per run    : {experiment_config.task_count}")
    print(f"Simulation time  : {experiment_config.simulation_time}s")
    print(f"Workload patterns: {len(WORKLOAD_PATTERNS)}")
    print(f"Random seeds     : {len(seeds)}")
    print(f"Algorithms       : 3")

    print("\nExpected simulations: 90")
    print("-" * 75)

    result = run_experiments(
        config=experiment_config,
        patterns=WORKLOAD_PATTERNS,
        seeds=seeds,
        output_dir="reports/experiments"
    )

    print("\n" + "=" * 75)
    print("EXPERIMENT ENGINE COMPLETED")
    print("=" * 75)

    print(f"\nExperiment records : {result['experiment_count']}")
    print(f"CSV dataset        : {result['csv_path']}")
    print(f"JSON dataset       : {result['json_path']}")
    print(f"Aggregate results  : {result['aggregate_path']}")

    print("\nGenerated graphs:")

    for graph in result["graph_files"]:
        print(f"  {graph}")

    print("\n" + "=" * 75)


if __name__ == "__main__":
    main()
