# TatoOps — Gate Assignment Optimizer (OR / Optimization / Decision Support)

TatoOps is a portfolio-grade **Operations Research / Decision Science** project that mirrors airline-style optimization work:
- building structured datasets,
- formulating and solving **assignment optimization** models,
- validating robustness with **disruption simulation**, and
- presenting results in a lightweight **decision-support app**.

---

## Features
- **Synthetic instance generator**: realistic flight banks, turnaround windows, gate compatibility, and cost matrices
- **Gate assignment optimizer**: binary decision variables + time-overlap conflict constraints (MILP structure)
- **Disruption simulation**: random delays + optional gate closures, then re-optimize and report KPIs
- **Streamlit app**: generate scenarios, optimize, visualize utilization and terminal mix

---

## Quickstart

### 1) Install
```bash
python -m venv .venv
# mac/linux:
source .venv/bin/activate
# windows:
# .venv\Scripts\activate

pip install -r requirements.txt
pip install -e .
```

### 2) Generate a sample instance
```bash
tatoops gen --out data/raw/sample_instance --flights 40 --gates 10 --seed 7 --remote
```

### 3) Solve it
```bash
tatoops solve --instance-dir data/raw/sample_instance --time-limit 20 --out-csv data/processed/assignment.csv
```

### 4) Run a disruption simulation (delays + optional gate closure)
```bash
tatoops simulate --instance-dir data/raw/sample_instance --scenario-out data/processed/scenario_delays --delay-frac 0.25 --max-delay 45 --close-one-gate
```

### 5) Run the app
```bash
streamlit run src/tatoops/app/streamlit_app.py
```

---

## Data format (instance folder)

- `flights.csv` — arrival/departure windows, aircraft class, passengers
- `gates.csv` — gate metadata (terminal, capacity class, intl ok, remote gate flag)
- `compat.csv` — binary matrix: flight × gate compatibility
- `base_cost.csv` — base assignment costs (walk-distance proxy + preference penalties)
- `overlap.csv` — binary matrix: flight × flight time overlap conflicts

---

## Resume-ready bullets

**TatoOps — Airline-Style Gate Assignment Optimization (Python, OR-Tools, MILP structure, Simulation)**
- Formulated and solved a gate assignment optimization model with compatibility and time-conflict constraints (binary decision variables)
- Built “airline-like” operational datasets and cost matrices to support optimization-ready modeling
- Validated robustness via disruption simulation (random delays, gate closures) and KPI reporting
- Delivered decision-support app (Streamlit) to generate scenarios, run optimization, and visualize utilization / terminal mix

---

## License
MIT.
