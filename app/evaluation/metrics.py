
def calculate_metrics(records, servers, simulation_time):

    statuses = [
        "pending",
        "waiting",
        "running",
        "completed",
        "rejected"
    ]

    status_counts = {
        status: sum(
            1 for record in records
            if record["status"] == status
        )
        for status in statuses
    }

    total_tasks = len(records)

    completed = [
        record for record in records
        if record["status"] == "completed"
    ]

    waiting_times = [
        record["waiting_time"]
        for record in completed
    ]

    turnaround_times = [
        record["turnaround_time"]
        for record in completed
    ]

    total_energy = sum(
        server.energy_kwh for server in servers
    )

    average_cpu = (
        sum(
            server.average_cpu_utilization(simulation_time)
            for server in servers
        ) / len(servers) * 100
        if servers and simulation_time > 0 else 0.0
    )

    average_ram = (
        sum(
            server.average_ram_utilization(simulation_time)
            for server in servers
        ) / len(servers) * 100
        if servers and simulation_time > 0 else 0.0
    )

    arrived_tasks = total_tasks - status_counts["pending"]

    return {
        "total_tasks": total_tasks,
        "arrived_tasks": arrived_tasks,

        "pending_tasks": status_counts["pending"],
        "waiting_tasks": status_counts["waiting"],
        "running_tasks": status_counts["running"],
        "completed_tasks": status_counts["completed"],
        "rejected_tasks": status_counts["rejected"],

        "completion_rate_percent": (
            len(completed) / total_tasks * 100
            if total_tasks else 0.0
        ),

        "throughput_tasks_per_second": (
            len(completed) / simulation_time
            if simulation_time > 0 else 0.0
        ),

        "average_waiting_time_seconds": (
            sum(waiting_times) / len(waiting_times)
            if waiting_times else 0.0
        ),

        "average_turnaround_time_seconds": (
            sum(turnaround_times) / len(turnaround_times)
            if turnaround_times else 0.0
        ),

        "estimated_energy_kwh": total_energy,
        "average_cpu_utilization_percent": average_cpu,
        "average_ram_utilization_percent": average_ram
    }
