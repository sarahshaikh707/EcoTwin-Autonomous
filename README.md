# 🌱 EcoTwin Autonomous
### Intelligent Digital Infrastructure Platform

**A simulation-driven digital twin for virtual data center monitoring, workload scheduling and energy estimation.**

## 📌 Overview

EcoTwin Autonomous is a virtual data center platform that simulates server operations, workload execution, resource allocation and energy consumption.

It combines discrete-event simulation with interactive 3D visualization to provide insights into infrastructure performance and resource utilization.

## ✨ Key Features

- **3D Data Center Visualization** – Interactive virtual infrastructure.
- **Virtual Server Simulation** – Simulation of 10 independent servers.
- **Workload Scheduling** – Resource-aware task allocation.
- **Rack Simulation Center** – Individual server monitoring.
- **Server Inspector** – CPU, RAM, task and energy details.
- **Task Lifecycle Tracking** – Monitor task arrival, execution and completion.
- **Live Simulation Lab** – Start, pause, resume and reset simulation.
- **Performance Analytics** – CPU, RAM, SLA and energy metrics.

## 🏗️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend logic |
| Flask | Web framework and REST APIs |
| SimPy | Discrete-event simulation |
| HTML, CSS, JavaScript | Frontend |
| Three.js | 3D visualization |
| Plotly | Interactive charts |
| Pytest | Testing |

## ⚙️ How It Works

1. Workloads are generated in the simulation.
2. The scheduler evaluates available server resources.
3. Tasks are allocated to suitable virtual servers.
4. SimPy models task execution and resource release.
5. Server performance and energy metrics are calculated.
6. The dashboard displays simulation updates.

## 🚀 Installation

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd EcoTwin-Autonomous

python -m venv .venv
```

**Windows:**
```powershell
.venv\Scripts\Activate.ps1
```

**Install dependencies and run:**
```bash
pip install -r requirements.txt
python run_web.py
```

Open `http://127.0.0.1:5000` in your browser.

## 🧪 Testing

```bash
pytest -v
```

## 🔮 Future Scope

- PPO-based reinforcement learning for adaptive scheduling.
- Predictive workload analysis using machine learning.
- Advanced energy optimization.
- Physical server telemetry integration.
- Intelligent infrastructure automation.

## ⚠️ Current Scope

The current platform uses virtual servers and simulated workloads. Energy values are model-based estimates, not physical electricity measurements. Reinforcement learning and physical telemetry are planned extensions.

## 🌍 Vision

To explore how digital twins, simulation and intelligent optimization can make digital infrastructure more efficient, observable and sustainable.

**Simulate. Monitor. Optimize. Build Smarter Infrastructure.**

**Domain:** Computer Engineering | Digital Twin | Green Computing | Simulation