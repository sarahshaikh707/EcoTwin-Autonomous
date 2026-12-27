# EcoTwin Autonomous 🌱

### A Hybrid Digital Twin Framework for Predictive, Energy-Aware and Self-Adaptive Data Center Resource Optimization

EcoTwin Autonomous is a software-based research prototype that simulates a virtual data center to evaluate intelligent resource scheduling, energy consumption, and workload optimization.

## 🚀 Key Features

- Virtual data center simulation using SimPy.
- CPU and RAM resource allocation.
- Dynamic workload generation.
- First Fit, Best Fit and EESA scheduling algorithms.
- Energy and power consumption estimation.
- SLA compliance and performance evaluation.
- Multi-seed algorithm benchmarking.

## 🛠️ Tech Stack

**Python | SimPy | NumPy | Pandas | Flask | Plotly | Pytest**

## 📁 Project Structure

```text
EcoTwin-Autonomous/
├── app/
│   ├── simulation/
│   ├── models/
│   ├── evaluation/
│   ├── intelligence/
│   ├── controllers/
│   ├── telemetry/
│   └── routes/
├── config/
├── frontend/
├── datasets/
├── experiments/
├── trained_models/
├── reports/
├── tests/
├── run.py
├── run_benchmark.py
└── requirements.txt
```

## ⚙️ Getting Started

**1. Clone the repository**

```bash
git clone https://github.com/sarahshaikh707/EcoTwin-Autonomous.git
cd EcoTwin-Autonomous
```

**2. Create and activate virtual environment**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run simulation**

```bash
python run.py
```

**5. Run scheduler benchmark**

```bash
python run_benchmark.py
```

**6. Run tests**

```bash
python -m pytest -v
```

## 📊 Development Progress

| Milestone | Status |
|---|---|
| Simulation Reliability | ✅ Completed |
| Performance Analytics | ✅ Completed |
| Intelligent Scheduling | ✅ Completed |
| Experiment & Dataset Engine | 🔄 Upcoming |
| Web Dashboard | 🔄 Upcoming |
| Autonomous Intelligence (PPO) | 🔄 Upcoming |

## 🔬 Research Direction

The project aims to explore predictive resource allocation, energy-aware scheduling, and reinforcement learning-based optimization for sustainable data centers.

*Note: Energy consumption is currently estimated using a simulated mathematical model, not physical power measurements.*

## 👩‍💻 Repository

[GitHub – EcoTwin Autonomous](https://github.com/sarahshaikh707/EcoTwin-Autonomous)

**EcoTwin Autonomous — Building Smarter and Greener Data Centers.**