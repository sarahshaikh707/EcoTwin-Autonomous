
def calculate_metrics(records, servers, simulation_time):

    completed = [
        r for r in records
        if r["status"] == "completed"
    ]

    rejected = [
        r for r in records
        if r["status"] == "rejected"
    ]

    total_energy = sum(
        server.energy_kwh for server in servers
    )

    waiting_times = [
        r["waiting_time"] for r in completed
    ]

    turnaround_times = [
        r["turnaround_time"] for r in completed
    ]

    average_cpu = (
        sum(
            s.average_cpu_utilization(simulation_time)
            for s in servers
        ) / len(servers) * 100
        if servers else 0.0
    )

    average_ram = (
        sum(
            s.average_ram_utilization(simulation_time)
            for s in servers
        ) / len(servers) * 100
        if servers else 0.0
    )

    return {
        "total_tasks": len(records),
        "completed_tasks": len(completed),
        "rejected_tasks": len(rejected),

        "completion_rate_percent": (
            len(completed) / len(records) * 100
            if records else 0
        ),

        "throughput_tasks_per_second": (
            len(completed) / simulation_time
            if simulation_time > 0 else 0
        ),

        "average_waiting_time_seconds": (
            sum(waiting_times) / len(waiting_times)
            if waiting_times else 0
        ),

        "average_turnaround_time_seconds": (
            sum(turnaround_times) / len(turnaround_times)
            if turnaround_times else 0
        ),

        "estimated_energy_kwh": total_energy,
        "average_cpu_utilization_percent": average_cpu,
        "average_ram_utilization_percent": average_ram
    }
