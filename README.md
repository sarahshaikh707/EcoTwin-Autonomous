# EcoTwin Autonomous

### A Hybrid Digital Twin Framework for Predictive, Energy-Aware and Self-Adaptive Data Center Resource Optimization

EcoTwin Autonomous is a software-based digital twin research prototype that simulates a virtual data center and evaluates intelligent resource scheduling strategies under different workload conditions.

The project focuses on workload simulation, resource allocation, performance evaluation, and energy-aware scheduling using reproducible experiments.

## Key Features

- **Virtual Data Center:** Simulates 10 virtual servers with CPU and RAM resource constraints.
- **Workload Simulation:** Generates Light, Moderate, and Bursty workloads using SimPy.
- **Intelligent Scheduling:** Implements First Fit, Best Fit, and Energy-Efficient Scheduling Algorithm (EESA).
- **Performance Analytics:** Evaluates CPU utilization, RAM utilization, SLA compliance, waiting time, turnaround time, throughput, and estimated energy consumption.
- **Experiment Engine:** Executes reproducible multi-seed benchmarks across multiple workload patterns.
- **Data Analysis:** Exports experiment results in CSV and JSON formats, with aggregated statistics.
- **Visualization:** Generates interactive Plotly comparison graphs.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Simulation | SimPy |
| Data Analysis | Pandas, NumPy |
| Backend | Flask |
| Visualization | Plotly |
| Frontend | HTML, CSS, JavaScript |
| Testing | Pytest |

## Project Structure

```text
EcoTwin-Autonomous/
│
├── app/
│   ├── simulation/
│   ├── models/
│   ├── evaluation/
│   ├── intelligence/
│   ├── controllers/
│   ├── telemetry/
│   └── routes/
│
├── config/
├── frontend/
│   ├── templates/
│   └── static/
│
├── datasets/
├── experiments/
├── trained_models/
├── reports/
├── tests/
│
├── run.py
├── run_benchmark.py
├── run_experiments.py
├── requirements.txt
└── README.md
```

## Installation and Setup

**1. Clone the repository**

```bash
git clone https://github.com/sarahshaikh707/EcoTwin-Autonomous.git
cd EcoTwin-Autonomous
```

**2. Create a virtual environment**

```bash
python -m venv .venv
```

**3. Activate the environment (Windows PowerShell)**

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

## Running the Project

Run the basic data center simulation:

```bash
python run.py
```

Run the scheduling benchmark:

```bash
python run_benchmark.py
```

Run the complete experiment engine:

```bash
python run_experiments.py
```

Generated experiment outputs are stored in:

```text
reports/experiments/
```

The experiment engine generates:
- Individual experiment results (CSV and JSON)
- Aggregated performance statistics
- Five interactive comparison graphs

## Experimental Evaluation

The experiment engine evaluates three scheduling algorithms across three workload patterns and ten random seeds.

| Parameter | Configuration |
|---|---:|
| Virtual Servers | 10 |
| Tasks per Simulation | 150 |
| Workload Patterns | 3 |
| Random Seeds | 10 |
| Scheduling Algorithms | 3 |
| Total Simulation Runs | 90 |

### Observed Results

Mean SLA compliance across ten random seeds:

| Workload | First Fit | Best Fit | EESA |
|---|---:|---:|---:|
| Light | 100% | 100% | 100% |
| Moderate | 100% | 100% | 100% |
| Bursty | 52.53% | **54.20%** | 50.27% |

**Key observations:**
- All three algorithms achieved 100% SLA compliance under Light and Moderate workloads.
- Best Fit achieved the highest average SLA compliance under Bursty workloads.
- EESA did not outperform the other algorithms in SLA compliance or waiting time in the current experiments.
- Estimated energy consumption remained nearly identical across scheduling algorithms.

These findings are specific to the current simulation configuration and energy model.

## Testing

Run the complete test suite:

```bash
python -m pytest -v
```

**Current verification:**
- 31 automated tests passed.
- 90 experiment runs completed successfully.
- CSV, JSON, aggregate datasets, and five Plotly graphs generated successfully.

## Research Limitations

- Energy consumption is estimated using a simplified simulation model, not measured from physical servers.
- Scheduling algorithms are evaluated within a virtual environment.
- EESA is currently a heuristic-based scheduler, not a trained reinforcement learning model.
- Energy optimization and real-world deployment require further validation.

## Future Scope

- Reinforcement learning-based autonomous scheduling.
- Predictive workload forecasting.
- Dynamic server activation and deactivation in simulation.
- Advanced energy optimization strategies.
- Optional read-only physical telemetry integration.
- Interactive Flask-based digital twin dashboard.

## Project Status

**Development in progress — Milestones 1–4 implemented and tested.**

EcoTwin Autonomous is an academic research prototype exploring intelligent, adaptive, and energy-conscious data center resource management.