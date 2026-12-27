
from config.settings import CONFIG
from app.simulation.datacenter import DataCenter
from app.evaluation.metrics import calculate_metrics


def print_section(title):

    print("\n" + "-" * 65)
    print(title)
    print("-" * 65)


def main():

    print("\n" + "=" * 65)
    print("             ECOTWIN AUTONOMOUS - DIGITAL TWIN")
    print("=" * 65)

    datacenter = DataCenter(CONFIG)
    records = datacenter.run()

    metrics = calculate_metrics(
        records,
        datacenter.servers,
        CONFIG.simulation_time
    )

    print_section("SIMULATION CONFIGURATION")

    print(f"Virtual servers          : {CONFIG.server_count}")
    print(f"Generated tasks          : {CONFIG.task_count}")
    print(f"Simulation horizon       : {CONFIG.simulation_time} seconds")
    print(f"SLA multiplier           : {CONFIG.sla_multiplier}")

    print_section("TASK LIFECYCLE SUMMARY")

    labels = [
        ("total_tasks", "Total generated"),
        ("arrived_tasks", "Arrived"),
        ("completed_tasks", "Completed"),
        ("running_tasks", "Running"),
        ("waiting_tasks", "Waiting"),
        ("pending_tasks", "Pending"),
        ("rejected_tasks", "Rejected")
    ]

    for key, label in labels:
        print(f"{label:35}: {metrics[key]}")

    print_section("SLA PERFORMANCE")

    print(f"Eligible tasks                    : {metrics['sla_eligible_tasks']}")
    print(f"SLA compliant tasks               : {metrics['sla_compliant_tasks']}")
    print(f"SLA violations                    : {metrics['sla_violations']}")
    print(f"SLA compliance (%)                : {metrics['sla_compliance_percent']:.2f}")

    print_section("TASK PERFORMANCE")

    performance = [
        ("completion_rate_percent", "Completion rate (%)"),
        ("throughput_tasks_per_second", "Throughput (tasks/sec)"),
        ("average_waiting_time_seconds", "Average waiting time (sec)"),
        ("average_turnaround_time_seconds", "Average turnaround time (sec)")
    ]

    for key, label in performance:
        print(f"{label:35}: {metrics[key]:.4f}")

    print_section("ENERGY AND POWER ANALYSIS")

    energy_metrics = [
        ("total_idle_energy_kwh", "Idle energy (kWh)"),
        ("total_dynamic_energy_kwh", "Dynamic energy (kWh)"),
        ("estimated_energy_kwh", "Total estimated energy (kWh)"),
        ("average_power_w", "Average power (W)"),
        ("idle_energy_percentage", "Idle energy share (%)"),
        ("dynamic_energy_percentage", "Dynamic energy share (%)")
    ]

    for key, label in energy_metrics:
        print(f"{label:35}: {metrics[key]:.6f}")

    print_section("RESOURCE UTILIZATION")

    print(
        f"Average CPU utilization (%)       : "
        f"{metrics['average_cpu_utilization_percent']:.2f}"
    )

    print(
        f"Average RAM utilization (%)       : "
        f"{metrics['average_ram_utilization_percent']:.2f}"
    )

    print(
        f"Average unutilized capacity (%)   : "
        f"{metrics['average_unutilized_capacity_percent']:.2f}"
    )

    print_section("INDIVIDUAL SERVER PERFORMANCE")

    print(
        f"{'Server':<10}"
        f"{'CPU %':>10}"
        f"{'RAM %':>10}"
        f"{'Tasks':>10}"
        f"{'Energy kWh':>15}"
        f"{'Power W':>12}"
    )

    for server in metrics["server_performance"]:

        print(
            f"{server['server_id']:<10}"
            f"{server['average_cpu_utilization_percent']:>10.2f}"
            f"{server['average_ram_utilization_percent']:>10.2f}"
            f"{server['completed_tasks']:>10}"
            f"{server['total_energy_kwh']:>15.6f}"
            f"{server['average_power_w']:>12.2f}"
        )

    print_section("TASK ACCOUNTING CHECK")

    accounted_tasks = sum(
        metrics[key]
        for key in [
            "completed_tasks",
            "running_tasks",
            "waiting_tasks",
            "pending_tasks",
            "rejected_tasks"
        ]
    )

    print(f"Total generated : {metrics['total_tasks']}")
    print(f"Total accounted : {accounted_tasks}")
    print(f"Accounting valid: {accounted_tasks == metrics['total_tasks']}")

    print("\n" + "=" * 65)
    print("SIMULATION COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
