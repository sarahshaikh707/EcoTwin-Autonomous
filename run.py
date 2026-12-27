
from config.settings import CONFIG
from app.simulation.datacenter import DataCenter
from app.evaluation.metrics import calculate_metrics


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

    print("\nSIMULATION CONFIGURATION")
    print(f"Virtual servers          : {CONFIG.server_count}")
    print(f"Generated tasks          : {CONFIG.task_count}")
    print(f"Simulation horizon       : {CONFIG.simulation_time} seconds")

    print("\nTASK LIFECYCLE SUMMARY")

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
        print(f"{label:28}: {metrics[key]}")

    print("\nPERFORMANCE METRICS")

    performance = [
        ("completion_rate_percent", "Completion rate (%)"),
        ("throughput_tasks_per_second", "Throughput (tasks/sec)"),
        ("average_waiting_time_seconds", "Average waiting time (sec)"),
        ("average_turnaround_time_seconds", "Average turnaround time (sec)"),
        ("estimated_energy_kwh", "Estimated energy (kWh)"),
        ("average_cpu_utilization_percent", "Average CPU utilization (%)"),
        ("average_ram_utilization_percent", "Average RAM utilization (%)")
    ]

    for key, label in performance:
        print(f"{label:35}: {metrics[key]:.4f}")

    print("\nSERVER STATUS")

    for server in datacenter.servers:

        avg_cpu = (
            server.average_cpu_utilization(CONFIG.simulation_time) * 100
        )

        avg_ram = (
            server.average_ram_utilization(CONFIG.simulation_time) * 100
        )

        print(
            f"Server {server.server_id:02} | "
            f"CPU: {avg_cpu:6.2f}% | "
            f"RAM: {avg_ram:6.2f}% | "
            f"Completed: {server.completed_tasks:3} | "
            f"Energy: {server.energy_kwh:.6f} kWh"
        )

    print("\nTASK ACCOUNTING CHECK")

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
