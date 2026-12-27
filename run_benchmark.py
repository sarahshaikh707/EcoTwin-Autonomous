
from dataclasses import replace
from statistics import mean, pstdev

from config.settings import CONFIG
from app.evaluation.benchmark import run_benchmark


def main():

    seeds = range(42, 52)

    algorithms = ["first_fit", "best_fit", "eesa"]

    metrics_to_compare = [
        ("SLA compliance (%)", "sla_compliance_percent"),
        ("SLA violations", "sla_violations"),
        ("Average waiting time (s)", "average_waiting_time_seconds"),
        ("Average turnaround (s)", "average_turnaround_time_seconds"),
        ("Estimated energy (kWh)", "estimated_energy_kwh"),
        ("Completion rate (%)", "completion_rate_percent"),
    ]

    collected = {
        algorithm: {
            key: [] for _, key in metrics_to_compare
        }
        for algorithm in algorithms
    }

    print("\n" + "=" * 85)
    print("       ECOTWIN AUTONOMOUS - MULTI-SEED BENCHMARK")
    print("=" * 85)

    print("\nRunning 10 workloads across 3 scheduling algorithms...")

    for seed in seeds:

        stress_config = replace(
            CONFIG,
            task_count=150,
            arrival_mean=0.5,
            simulation_time=180,
            random_seed=seed
        )

        results = run_benchmark(stress_config)

        for algorithm in algorithms:

            metrics = results[algorithm]["metrics"]

            for _, key in metrics_to_compare:
                collected[algorithm][key].append(metrics[key])

        print(f"Completed random seed: {seed}")

    print("\n" + "-" * 85)
    print("AVERAGE PERFORMANCE ACROSS 10 RANDOM SEEDS")
    print("-" * 85)

    print(
        f"{'Metric':<32}"
        f"{'First Fit':>17}"
        f"{'Best Fit':>17}"
        f"{'EESA':>17}"
    )

    print("-" * 85)

    for label, key in metrics_to_compare:

        formatted_values = []

        for algorithm in algorithms:

            values = collected[algorithm][key]

            avg = mean(values)
            deviation = pstdev(values)

            formatted_values.append(
                f"{avg:.3f} ± {deviation:.3f}"
            )

        print(
            f"{label:<32}"
            f"{formatted_values[0]:>17}"
            f"{formatted_values[1]:>17}"
            f"{formatted_values[2]:>17}"
        )

    print("\n" + "-" * 85)
    print("SLA COMPLIANCE BY RANDOM SEED")
    print("-" * 85)

    print(
        f"{'Seed':<12}"
        f"{'First Fit':>17}"
        f"{'Best Fit':>17}"
        f"{'EESA':>17}"
    )

    for index, seed in enumerate(seeds):

        values = [
            collected[algorithm]["sla_compliance_percent"][index]
            for algorithm in algorithms
        ]

        print(
            f"{seed:<12}"
            f"{values[0]:>16.2f}%"
            f"{values[1]:>16.2f}%"
            f"{values[2]:>16.2f}%"
        )

    print("\n" + "=" * 85)
    print("MULTI-SEED BENCHMARK COMPLETED")
    print("10 workloads x 3 algorithms = 30 simulations")
    print("=" * 85)


if __name__ == "__main__":
    main()
