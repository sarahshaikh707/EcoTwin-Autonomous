(() => {
    "use strict";

    const $ = (id) => document.getElementById(id);

    const elements = {
        status: $("labStatusText"),
        statusDot: $("labStatusDot"),
        scheduler: $("labScheduler"),
        start: $("labStart"),
        pause: $("labPause"),
        resume: $("labResume"),
        reset: $("labReset"),
        clock: $("labClock"),
        progress: $("labProgressBar"),
        message: $("labMessage"),

        cpu: $("metricCpu"),
        ram: $("metricRam"),
        completed: $("metricCompleted"),
        active: $("metricActive"),
        energy: $("metricEnergy"),
        sla: $("metricSla"),
        slaDetail: $("metricSlaDetail"),

        pending: $("taskPending"),
        waiting: $("taskWaiting"),
        running: $("taskRunning"),
        rejected: $("taskRejected"),
        total: $("taskTotal"),

        serverCount: $("serverCountLabel"),
        serverRows: $("labServerRows"),
        taskRows: $("labTaskRows"),
        chart: $("labTelemetryChart"),
    };

    let latestSnapshot = null;
    let polling = false;

    async function api(path, options = {}) {
        const response = await fetch(path, {
            headers: { "Content-Type": "application/json" },
            ...options,
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || `Request failed: ${response.status}`);
        }

        return data;
    }

    function number(value, digits = 2) {
        const parsed = Number(value);
        return Number.isFinite(parsed) ? parsed.toFixed(digits) : "0.00";
    }

    function setCell(row, value, className = "") {
        const cell = document.createElement("td");
        cell.textContent = value ?? "—";
        if (className) cell.className = className;
        row.appendChild(cell);
    }

    function renderServers(servers) {
        elements.serverRows.replaceChildren();
        elements.serverCount.textContent = `${servers.length} SERVERS`;

        if (!servers.length) {
            const row = document.createElement("tr");
            setCell(row, "Start a simulation to view server telemetry.");
            const cell = row.firstChild;
            cell.colSpan = 7;
            elements.serverRows.appendChild(row);
            return;
        }

        for (const server of servers) {
            const row = document.createElement("tr");

            setCell(row, `SERVER ${server.server_id}`);
            setCell(row, `${number(server.cpu_utilization_percent)}%`);
            setCell(row, `${number(server.ram_utilization_percent)}%`);
            setCell(row, server.active_tasks);
            setCell(row, server.completed_tasks);
            setCell(row, `${number(server.power_w)} W`);
            setCell(row, number(server.energy_kwh, 8));

            elements.serverRows.appendChild(row);
        }
    }

    function renderTasks(tasks) {
        elements.taskRows.replaceChildren();

        if (!tasks.length) {
            const row = document.createElement("tr");
            setCell(row, "Task records will appear when the simulation starts.");
            row.firstChild.colSpan = 7;
            elements.taskRows.appendChild(row);
            return;
        }

        for (const task of tasks) {
            const row = document.createElement("tr");

            setCell(row, `TASK ${task.task_id}`);
            setCell(row, number(task.arrival, 2));
            setCell(row, task.server_id ? `SERVER ${task.server_id}` : "—");
            setCell(row, task.start === null ? "—" : number(task.start, 2));
            setCell(row, task.completion === null ? "—" : number(task.completion, 2));
            setCell(row, task.waiting_time === null ? "—" : number(task.waiting_time, 2));

            const statusCell = document.createElement("td");
            const badge = document.createElement("span");
            badge.className = `lab-task-status ${task.status}`;
            badge.textContent = task.status;
            statusCell.appendChild(badge);
            row.appendChild(statusCell);

            elements.taskRows.appendChild(row);
        }
    }

    function renderChart(snapshots) {
        const canvas = elements.chart;
        if (!canvas) return;

        const width = Math.max(canvas.clientWidth, 300);
        const height = 220;
        const ratio = window.devicePixelRatio || 1;

        canvas.width = width * ratio;
        canvas.height = height * ratio;

        const ctx = canvas.getContext("2d");
        ctx.scale(ratio, ratio);
        ctx.clearRect(0, 0, width, height);

        const left = 38;
        const right = 12;
        const top = 12;
        const bottom = 28;
        const plotWidth = width - left - right;
        const plotHeight = height - top - bottom;

        ctx.font = '10px "DM Mono", monospace';
        ctx.lineWidth = 1;

        for (let value = 0; value <= 100; value += 25) {
            const y = top + plotHeight * (1 - value / 100);

            ctx.strokeStyle = "rgba(135, 165, 190, 0.13)";
            ctx.beginPath();
            ctx.moveTo(left, y);
            ctx.lineTo(width - right, y);
            ctx.stroke();

            ctx.fillStyle = "#71869b";
            ctx.fillText(`${value}%`, 2, y + 3);
        }

        if (!snapshots || snapshots.length === 0) {
            ctx.fillStyle = "#71869b";
            ctx.fillText("Waiting for telemetry samples...", left + 8, top + 25);
            return;
        }

        const drawLine = (key, color) => {
            ctx.strokeStyle = color;
            ctx.lineWidth = 2;
            ctx.beginPath();

            snapshots.forEach((sample, index) => {
                const x = left + (
                    snapshots.length === 1
                        ? plotWidth / 2
                        : (index / (snapshots.length - 1)) * plotWidth
                );

                const value = Math.max(
                    0,
                    Math.min(100, Number(sample[key]) || 0)
                );

                const y = top + plotHeight * (1 - value / 100);

                if (index === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            });

            ctx.stroke();
        };

        drawLine("avg_cpu_utilization_percent", "#51c9e7");
        drawLine("avg_ram_utilization_percent", "#a88af2");

        ctx.fillStyle = "#71869b";
        ctx.fillText("SIMULATION TIME →", left, height - 7);
    }

    function updateControls(status) {
        const idleLike = ["idle", "completed", "failed"].includes(status);

        elements.start.disabled = !idleLike;
        elements.pause.disabled = status !== "running";
        elements.resume.disabled = status !== "paused";
        elements.reset.disabled = status === "idle";
        elements.scheduler.disabled = !idleLike;

        elements.status.textContent = status.toUpperCase();
        elements.statusDot.className =
            `lab-status-dot ${status}`;
    }

    function render(snapshot) {
        latestSnapshot = snapshot;

        const metrics = snapshot.metrics || {};
        const status = snapshot.status || "idle";

        updateControls(status);

        elements.clock.textContent =
            `${number(snapshot.simulation_time, 1)} / ` +
            `${number(snapshot.simulation_limit, 1)} s`;

        elements.progress.style.width =
            `${number(snapshot.progress_percent, 2)}%`;

        elements.cpu.textContent =
            `${number(metrics.avg_cpu_utilization_percent)}%`;

        elements.ram.textContent =
            `${number(metrics.avg_ram_utilization_percent)}%`;

        elements.completed.textContent =
            `${metrics.completed_tasks || 0} / ${metrics.total_tasks || 0}`;

        elements.active.textContent = metrics.active_tasks || 0;

        elements.energy.textContent =
            `${number(metrics.total_energy_kwh, 8)} kWh`;

        elements.sla.textContent =
            `${number(metrics.sla_compliance_percent)}%`;

        elements.slaDetail.textContent =
            `${metrics.sla_met || 0} met · ${metrics.sla_violated || 0} violated`;

        elements.pending.textContent = metrics.pending_tasks || 0;
        elements.waiting.textContent = metrics.waiting_tasks || 0;
        elements.running.textContent = metrics.running_tasks || 0;
        elements.rejected.textContent = metrics.rejected_tasks || 0;
        elements.total.textContent = metrics.total_tasks || 0;

        renderServers(snapshot.servers || []);
        renderTasks(snapshot.tasks || []);
        renderChart(snapshot.telemetry || []);

        if (snapshot.error) {
            elements.message.textContent =
                `Simulation error: ${snapshot.error}`;
        } else if (status === "idle") {
            elements.message.textContent =
                "Simulation is idle. Select a scheduler and press Start.";
        } else if (status === "completed") {
            elements.message.textContent =
                "Simulation completed. All displayed values are actual simulation outputs.";
        } else if (status === "paused") {
            elements.message.textContent =
                "Simulation paused. Simulation time is not advancing.";
        } else if (status === "failed") {
            elements.message.textContent =
                "Simulation failed. Check the server logs for details.";
        } else {
            elements.message.textContent =
                `Running ${snapshot.scheduler || ""} scheduler · ` +
                `${metrics.completed_tasks || 0} tasks completed so far.`;
        }

        // Forward actual per-server telemetry to the 3D scene.
       window.dispatchEvent(new CustomEvent("ecotwin:telemetry", {
        detail: {
        status,
        simulation_time: snapshot.simulation_time,
        servers: snapshot.servers || [],
        tasks: snapshot.tasks || [],
        metrics: snapshot.metrics || {},
        },
        }));
    }

    async function refresh() {
        if (polling) return;
        polling = true;

        try {
            const snapshot = await api("/api/simulation/status");
            render(snapshot);
        } catch (error) {
            elements.message.textContent =
                `Unable to retrieve simulation status: ${error.message}`;
        } finally {
            polling = false;
        }
    }

    async function perform(path, body = undefined) {
        const buttons = [
            elements.start,
            elements.pause,
            elements.resume,
            elements.reset,
        ];

        buttons.forEach((button) => button.disabled = true);

        try {
            const options = {
                method: "POST",
            };

            if (body !== undefined) {
                options.body = JSON.stringify(body);
            }

            const snapshot = await api(path, options);
            render(snapshot);
            await refresh();
        } catch (error) {
            elements.message.textContent = error.message;
            await refresh();
        }
    }

    elements.start.addEventListener("click", () => {
        perform("/api/simulation/start", {
            scheduler: elements.scheduler.value,
        });
    });

    elements.pause.addEventListener("click", () => {
        perform("/api/simulation/pause");
    });

    elements.resume.addEventListener("click", () => {
        perform("/api/simulation/resume");
    });

    elements.reset.addEventListener("click", () => {
        perform("/api/simulation/reset");
    });

    window.addEventListener("resize", () => {
        if (latestSnapshot) {
            renderChart(latestSnapshot.telemetry || []);
        }
    });

    refresh();
    window.setInterval(refresh, 800);
})();
