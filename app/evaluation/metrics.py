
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

    arrived = [
        record for record in records
        if record["status"] != "pending"
    ]

    waiting_times = [
        record["waiting_time"]
        for record in completed
        if record["waiting_time"] is not None
    ]

    turnaround_times = [
        record["turnaround_time"]
        for record in completed
        if record["turnaround_time"] is not None
    ]

    # --------------------------------------------------
    # SLA EVALUATION
    # --------------------------------------------------

    sla_violations = 0
    sla_pending_tasks = 0
    sla_evaluated_tasks = 0

    for record in arrived:

        status = record["status"]
        deadline = record["sla_deadline"]

        if status == "rejected":

            sla_violations += 1
            sla_evaluated_tasks += 1

        elif status == "completed":

            sla_evaluated_tasks += 1

            if record["completion"] > deadline:
                sla_violations += 1

        elif simulation_time >= deadline:

            # Task remained unfinished after its deadline.
            sla_violations += 1
            sla_evaluated_tasks += 1

        else:

            # Deadline has not passed yet.
            sla_pending_tasks += 1

    sla_eligible = sla_evaluated_tasks

    sla_compliant = sla_eligible - sla_violations

    sla_compliance_percent = (
        sla_compliant / sla_eligible * 100
        if sla_eligible else 0.0
    )

    # --------------------------------------------------
    # ENERGY AND POWER ANALYSIS
    # --------------------------------------------------

    total_idle_energy = sum(
        server.idle_energy_kwh
        for server in servers
    )

    total_dynamic_energy = sum(
        server.dynamic_energy_kwh
        for server in servers
    )

    total_energy = (
        total_idle_energy + total_dynamic_energy
    )

    average_power = (
        total_energy * 3_600_000 / simulation_time
        if simulation_time > 0 else 0.0
    )

    idle_energy_percentage = (
        total_idle_energy / total_energy * 100
        if total_energy > 0 else 0.0
    )

    dynamic_energy_percentage = (
        total_dynamic_energy / total_energy * 100
        if total_energy > 0 else 0.0
    )

    # --------------------------------------------------
    # CPU AND RAM UTILIZATION
    # --------------------------------------------------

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

    # Average unused CPU and RAM capacity.
    average_unutilized_capacity = (
        ((100 - average_cpu) + (100 - average_ram)) / 2
    )

    # --------------------------------------------------
    # INDIVIDUAL SERVER PERFORMANCE
    # --------------------------------------------------

    server_performance = []

    for server in servers:

        cpu_util = (
            server.average_cpu_utilization(simulation_time) * 100
            if simulation_time > 0 else 0.0
        )

        ram_util = (
            server.average_ram_utilization(simulation_time) * 100
            if simulation_time > 0 else 0.0
        )

        server_performance.append({

            "server_id": server.server_id,

            "average_cpu_utilization_percent": cpu_util,

            "average_ram_utilization_percent": ram_util,

            "unutilized_capacity_percent": (
                (100 - cpu_util + 100 - ram_util) / 2
            ),

            "completed_tasks": server.completed_tasks,

            "idle_energy_kwh": server.idle_energy_kwh,

            "dynamic_energy_kwh": server.dynamic_energy_kwh,

            "total_energy_kwh": server.energy_kwh,

            "average_power_w": server.average_power(
                simulation_time
            )
        })

    # --------------------------------------------------
    # FINAL METRICS REPORT
    # --------------------------------------------------

    return {

        # Task lifecycle
        "total_tasks": total_tasks,

        "arrived_tasks": len(arrived),

        "pending_tasks": status_counts["pending"],

        "waiting_tasks": status_counts["waiting"],

        "running_tasks": status_counts["running"],

        "completed_tasks": status_counts["completed"],

        "rejected_tasks": status_counts["rejected"],

        # Task performance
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

        # SLA metrics
        "sla_eligible_tasks": sla_eligible,

        "sla_pending_tasks": sla_pending_tasks,

        "sla_violations": sla_violations,

        "sla_compliant_tasks": sla_compliant,

        "sla_compliance_percent": sla_compliance_percent,

        # Energy metrics
        "total_idle_energy_kwh": total_idle_energy,

        "total_dynamic_energy_kwh": total_dynamic_energy,

        "estimated_energy_kwh": total_energy,

        "average_power_w": average_power,

        "idle_energy_percentage": idle_energy_percentage,

        "dynamic_energy_percentage": dynamic_energy_percentage,

        # Resource metrics
        "average_cpu_utilization_percent": average_cpu,

        "average_ram_utilization_percent": average_ram,

        "average_unutilized_capacity_percent": (
            average_unutilized_capacity
        ),

        # Server metrics
        "server_performance": server_performance
    }
