
from config.settings import CONFIG
from app.simulation.datacenter import DataCenter
from app.evaluation.metrics import calculate_metrics


def main():
    print("\n" + "=" * 55)
    print("       ECOTWIN AUTONOMOUS - DIGITAL TWIN")
    print("=" * 55)

    datacenter = DataCenter(CONFIG)
    records = datacenter.run()

    metrics = calculate_metrics(
        records,
        datacenter.servers,
        CONFIG.simulation_time
    )

    print("\nSIMULATION CONFIGURATION")
    print(f"Virtual servers: {CONFIG.server_count}")
    print(f"Generated tasks: {CONFIG.task_count}")
    print(f"Simulation horizon: {CONFIG.simulation_time} seconds")

    print("\nSIMULATION RESULTS")

    for key, value in metrics.items():
        label = key.replace("_", " ").title()

        if isinstance(value, float):
            print(f"{label:40}: {value:.4f}")
        else:
            print(f"{label:40}: {value}")

    print("\nSERVER STATUS")

    for server in datacenter.servers:
        avg_cpu = (
            server.average_cpu_utilization(CONFIG.simulation_time)
            * 100
        )

        avg_ram = (
            server.average_ram_utilization(CONFIG.simulation_time)
            * 100
        )

        print(
            f"Server {server.server_id:02} | "
            f"Avg CPU: {avg_cpu:6.2f}% | "
            f"Avg RAM: {avg_ram:6.2f}% | "
            f"Completed: {server.completed_tasks:3} | "
            f"Energy: {server.energy_kwh:.6f} kWh"
        )

    print("\nSimulation completed successfully!")


if __name__ == "__main__":
    main()
