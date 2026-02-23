from __future__ import annotations
from pathlib import Path
import random
import pandas as pd
import typer
from rich import print

from tatoops.ingest.generate import generate_synthetic
from tatoops.ingest.load import load_instance
from tatoops.schemas import SolveConfig
from tatoops.models.gate_assignment_ortools import solve_gate_assignment_cp_sat
from tatoops.models.report import build_assignment_table
from tatoops.sim.disruptions import Disruption, apply_disruption
from tatoops.sim.kpi import compute_kpis

app = typer.Typer(help="TatoOps: gate assignment optimization + simulation validation.")

@app.command()
def gen(out: str = "data/raw/sample_instance", flights: int = 40, gates: int = 10, seed: int = 7, remote: bool = True):
    paths = generate_synthetic(out, n_flights=flights, n_gates=gates, seed=seed, include_remote_gate=remote)
    print("[green]Generated instance:[/green]")
    for k,v in paths.items():
        print(f"  {k}: {v}")

@app.command()
def solve(instance_dir: str = "data/raw/sample_instance", time_limit: int = 20, out_csv: str = "data/processed/assignment.csv"):
    inst = load_instance(instance_dir)
    cfg = SolveConfig(time_limit_s=time_limit)
    res = solve_gate_assignment_cp_sat(inst, cfg)
    print(f"[cyan]Status:[/cyan] {res.status}  [cyan]Objective:[/cyan] {res.objective:.2f}  [cyan]Time:[/cyan] {res.solve_time_s:.2f}s")
    df = build_assignment_table(instance_dir, res.assignments)
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_csv, index=False)
    print(f"[green]Wrote:[/green] {out_csv}")

@app.command()
def simulate(
    instance_dir: str = "data/raw/sample_instance",
    scenario_out: str = "data/processed/scenario_delays",
    delay_frac: float = 0.25,
    max_delay: int = 45,
    close_one_gate: bool = True,
    seed: int = 7,
    time_limit: int = 20,
):
    rng = random.Random(seed)
    flights_df = pd.read_csv(Path(instance_dir)/"flights.csv")
    gates_df = pd.read_csv(Path(instance_dir)/"gates.csv")

    delay_map = {fid: rng.randint(5, max_delay) for fid in flights_df["flight_id"].tolist() if rng.random() < delay_frac}

    closed = set()
    if close_one_gate:
        candidate = [g for g in gates_df["gate_id"].tolist() if g != "RAMP"]
        if candidate:
            closed.add(rng.choice(candidate))

    dis = Disruption(name="random_delay_gate_closure", flight_delays=delay_map, closed_gates=closed)
    mod_dir = apply_disruption(instance_dir, scenario_out, dis)

    inst = load_instance(mod_dir)
    cfg = SolveConfig(time_limit_s=time_limit)
    res = solve_gate_assignment_cp_sat(inst, cfg)
    kpis = compute_kpis(mod_dir, res.assignments)

    print(f"[cyan]Scenario:[/cyan] {dis.name}")
    print(f"[cyan]Closed gates:[/cyan] {sorted(list(closed))}")
    print(f"[cyan]Delayed flights:[/cyan] {len(delay_map)}")
    print(f"[cyan]Solve:[/cyan] {res.status} obj={res.objective:.2f} time={res.solve_time_s:.2f}s")
    print("[green]KPIs:[/green]")
    print(kpis)

if __name__ == "__main__":
    app()
