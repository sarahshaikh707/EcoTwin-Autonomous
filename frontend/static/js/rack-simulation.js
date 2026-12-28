
(() => {
    "use strict";

    const elements = {
        status: document.getElementById("rackSimulationStatus"),
        flow: document.getElementById("rackTaskFlow"),
        flowNote: document.getElementById("rackFlowNote"),
        grid: document.getElementById("rackGrid"),
        fleetCount: document.getElementById("rackFleetCount"),
        detail: document.getElementById("rackDetailPanel"),
    };

    if (Object.values(elements).some(element => !element)) {
        console.error("Rack Simulation Center: required HTML elements missing.");
        return;
    }

    let latestData = {
        status: "idle",
        simulation_time: 0,
        servers: [],
        tasks: [],
        metrics: {},
    };

    let selectedServerId = null;
    let requestInProgress = false;

    const number = (value, digits = 2) => {
        const parsed = Number(value);
        return Number.isFinite(parsed) ? parsed.toFixed(digits) : "0.00";
    };

    const safeText = value =>
        value === null || value === undefined ? "—" : String(value);

    function createElement(tag, className, content) {
        const element = document.createElement(tag);

        if (className) {
            element.className = className;
        }

        if (content !== undefined) {
            element.textContent = content;
        }

        return element;
    }

    function getLoadClass(value) {
        if (value >= 90) return "critical";
        if (value >= 70) return "high";
        if (value >= 40) return "moderate";
        return "normal";
    }

    function createMetric(label, value, unit = "") {
        const wrapper = createElement("div", "rack-metric");

        wrapper.append(
            createElement("span", "rack-metric-label", label),
            createElement("strong", "rack-metric-value", `${value}${unit}`)
        );

        return wrapper;
    }

    function createProgress(label, value) {
        const wrapper = createElement("div", "rack-resource");

        const heading = createElement("div", "rack-resource-heading");

        heading.append(
            createElement("span", "", label),
            createElement("strong", "", `${number(value)}%`)
        );

        const track = createElement("div", "rack-resource-track");
        const bar = createElement("div", "rack-resource-fill");

        bar.style.width =
            `${Math.max(0, Math.min(100, Number(value) || 0))}%`;

        bar.classList.add(getLoadClass(Number(value) || 0));

        track.append(bar);
        wrapper.append(heading, track);

        return wrapper;
    }

    // TASK LIFECYCLE
    function renderFlow(tasks) {
        const arrived = tasks.length;

        const scheduled = tasks.filter(task =>
            ["waiting", "running", "completed"].includes(task.status)
        ).length;

        const allocated = tasks.filter(task =>
            task.server_id !== null &&
            task.server_id !== undefined
        ).length;

        const executing = tasks.filter(task =>
            task.status === "running"
        ).length;

        const completed = tasks.filter(task =>
            task.status === "completed"
        ).length;

        const rejected = tasks.filter(task =>
            task.status === "rejected"
        ).length;

        const stages = [
            { label: "Arrived", value: arrived },
            { label: "Scheduled", value: scheduled },
            { label: "Allocated", value: allocated },
            { label: "Executing", value: executing },
            { label: "Completed", value: completed },
        ];

        elements.flow.replaceChildren();

        stages.forEach((stage, index) => {
            const item = createElement("div", "rack-flow-stage");

            item.append(
                createElement("span", "rack-flow-number", stage.value),
                createElement("span", "rack-flow-label", stage.label)
            );

            if (index < stages.length - 1) {
                item.append(
                    createElement("span", "rack-flow-arrow", "→")
                );
            }

            elements.flow.append(item);
        });

        elements.flowNote.textContent =
            `${tasks.length} recorded tasks · ${completed} completed · ` +
            `${executing} executing · ${rejected} rejected. ` +
            "Counts are calculated from actual task records.";
    }

    // INDIVIDUAL SERVER CARD
    function renderRackCard(server) {
        const id = String(server.server_id);
        const selected = id === String(selectedServerId);

        const card = createElement(
            "button",
            `rack-card${selected ? " selected" : ""}`
        );

        card.type = "button";
        card.setAttribute("aria-label", `Inspect server ${id}`);
        card.setAttribute("aria-pressed", selected ? "true" : "false");

        const heading = createElement("div", "rack-card-heading");
        const name = createElement("div", "rack-card-name");

        name.append(
            createElement("span", "rack-card-kicker", "VIRTUAL SERVER"),
            createElement("strong", "", `SERVER ${id}`)
        );

        const indicator = createElement("span", "rack-card-indicator");
        indicator.title = "Live server data";

        heading.append(name, indicator);

        const cpu = Number(server.cpu_utilization_percent) || 0;
        const ram = Number(server.ram_utilization_percent) || 0;

        const assignedTasks = latestData.tasks.filter(task =>
            String(task.server_id) === id
        );

        const active = Number(server.active_tasks) || 0;
        const completed = Number(server.completed_tasks) || 0;

        const resourceArea = createElement(
            "div",
            "rack-card-resources"
        );

        resourceArea.append(
            createProgress("CPU", cpu),
            createProgress("RAM", ram)
        );

        const footer = createElement("div", "rack-card-footer");

        footer.append(
            createElement("span", "", `${active} active`),
            createElement("span", "", `${completed} completed`)
        );

        const taskInfo = createElement(
            "div",
            "rack-card-task-info",
            `${assignedTasks.length} assigned task records`
        );

        card.append(heading, resourceArea, footer, taskInfo);

        card.addEventListener("click", () => {
            selectedServerId = id;
            renderServers(latestData.servers);
            renderSelectedServer();
        });

        return card;
    }

    // SERVER FLEET
    function renderServers(servers) {
        elements.grid.replaceChildren();

        if (!servers.length) {
            elements.fleetCount.textContent = "0 / 10 SERVERS ACTIVE";

            elements.grid.append(
                createElement(
                    "div",
                    "rack-empty-state",
                    "No server snapshot available. Start the simulation to populate the virtual fleet."
                )
            );

            selectedServerId = null;
            renderSelectedServer();
            return;
        }

        const exists = servers.some(server =>
            String(server.server_id) === String(selectedServerId)
        );

        if (!exists) {
            selectedServerId = String(servers[0].server_id);
        }

        elements.fleetCount.textContent =
            `${servers.length} / 10 SERVERS INITIALIZED`;

        servers.forEach(server => {
            elements.grid.append(renderRackCard(server));
        });

        renderSelectedServer();
    }

    // SERVER TASK RECORDS
    function renderTaskTable(tasks) {
        const wrapper = createElement("div", "rack-task-list");

        const heading = createElement("div", "rack-subheading");

        heading.append(
            createElement("h4", "", "Assigned workload"),
            createElement(
                "span",
                "rack-panel-caption",
                `${tasks.length} RECORDS`
            )
        );

        wrapper.append(heading);

        if (!tasks.length) {
            wrapper.append(
                createElement(
                    "p",
                    "rack-no-tasks",
                    "No task records are assigned to this server yet."
                )
            );

            return wrapper;
        }

        const tableWrap = createElement(
            "div",
            "rack-task-table-wrap"
        );

        const table = createElement("table", "rack-task-table");
        const thead = createElement("thead");
        const headerRow = createElement("tr");

        ["Task ID", "Arrival", "Start", "Completion", "Status"]
            .forEach(label => {
                headerRow.append(createElement("th", "", label));
            });

        thead.append(headerRow);

        const tbody = createElement("tbody");

        tasks.forEach(task => {
            const row = createElement("tr");

            const values = [
                safeText(task.task_id),
                number(task.arrival),
                task.start === null || task.start === undefined
                    ? "—" : number(task.start),
                task.completion === null || task.completion === undefined
                    ? "—" : number(task.completion),
                safeText(task.status),
            ];

            values.forEach((value, index) => {
                const cell = createElement("td");

                if (index === 4) {
                    const badge = createElement(
                        "span",
                        `rack-task-status ${String(task.status || "unknown")}`,
                        value
                    );

                    cell.append(badge);
                } else {
                    cell.textContent = value;
                }

                row.append(cell);
            });

            tbody.append(row);
        });

        table.append(thead, tbody);
        tableWrap.append(table);
        wrapper.append(tableWrap);

        return wrapper;
    }

    // SELECTED SERVER INSPECTOR
    function renderSelectedServer() {
        const server = latestData.servers.find(item =>
            String(item.server_id) === String(selectedServerId)
        );

        if (!server) {
            elements.detail.replaceChildren();

            const empty = createElement("div", "rack-detail-empty");

            empty.append(
                createElement("span", "rack-panel-kicker", "SERVER INSPECTOR"),
                createElement("h3", "", "Select a server rack"),
                createElement(
                    "p",
                    "",
                    "Server-level metrics will appear here when simulation data is available."
                )
            );

            elements.detail.append(empty);
            return;
        }

        const id = String(server.server_id);

        const tasks = latestData.tasks.filter(task =>
            String(task.server_id) === id
        );

        const heading = createElement("div", "rack-detail-heading");
        const title = createElement("div", "");

        title.append(
            createElement("span", "rack-panel-kicker", "SERVER INSPECTOR"),
            createElement("h3", "", `Server ${id} — Detailed telemetry`),
            createElement(
                "p",
                "",
                "Metrics below are read from the current simulation snapshot."
            )
        );

        const time = createElement(
            "span",
            "rack-detail-time",
            `SIM TIME ${number(latestData.simulation_time)}s`
        );

        heading.append(title, time);

        const resources = createElement(
            "div",
            "rack-detail-resources"
        );

        resources.append(
            createProgress(
                "CPU utilization",
                server.cpu_utilization_percent
            ),
            createProgress(
                "RAM utilization",
                server.ram_utilization_percent
            )
        );

        const metrics = createElement(
            "div",
            "rack-detail-metrics"
        );

        metrics.append(
            createMetric("Available CPU", number(server.available_cpu)),
            createMetric("Available RAM", number(server.available_ram_gb), " GB"),
            createMetric("Active tasks", safeText(server.active_tasks)),
            createMetric("Completed tasks", safeText(server.completed_tasks)),
            createMetric("Current power", number(server.power_w), " W"),
            createMetric("Energy consumed", number(server.energy_kwh, 6), " kWh")
        );

        const note = createElement(
            "p",
            "rack-detail-note",
            `${tasks.length} task records currently reference this server. ` +
            "The workload table shows their recorded lifecycle status."
        );

        elements.detail.replaceChildren(
            heading,
            resources,
            metrics,
            note,
            renderTaskTable(tasks)
        );
    }

    // UPDATE ALL UI FROM ONE SNAPSHOT
    function render(data) {
        latestData = {
            status: data.status || "idle",
            simulation_time: data.simulation_time || 0,
            servers: Array.isArray(data.servers) ? data.servers : [],
            tasks: Array.isArray(data.tasks) ? data.tasks : [],
            metrics: data.metrics || {},
        };

        elements.status.textContent =
            String(latestData.status).toUpperCase();

        elements.status.classList.toggle(
            "running",
            latestData.status === "running"
        );

        const liveDot = elements.status.previousElementSibling;

        if (liveDot) {
            liveDot.style.background =
                latestData.status === "running"
                    ? "#34d399"
                    : "#64748b";
        }

        renderFlow(latestData.tasks);
        renderServers(latestData.servers);
    }

    // EXISTING DASHBOARD EVENT CONNECTION
    window.addEventListener("ecotwin:telemetry", event => {
        render(event.detail || {});
    });

    // DIRECT BACKEND CONNECTION
    // This prevents the rack dashboard from depending only on events.
    async function refreshRackData() {
        if (requestInProgress) return;

        requestInProgress = true;

        try {
            const response = await fetch("/api/simulation/status");

            if (!response.ok) {
                throw new Error(`API returned ${response.status}`);
            }

            const data = await response.json();
            render(data);

        } catch (error) {
            console.error("Rack dashboard update failed:", error);
            elements.status.textContent = "API CONNECTION ERROR";

        } finally {
            requestInProgress = false;
        }
    }

    // Initial load
    refreshRackData();

    // Automatic refresh every 800 milliseconds
    window.setInterval(refreshRackData, 800);

    console.log(
        "EcoTwin Interactive Rack Simulation Center initialized."
    );

})();
