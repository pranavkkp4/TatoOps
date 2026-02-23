from __future__ import annotations
import random
import numpy as np
import pandas as pd
from pathlib import Path
from tatoops.timeutils import min_to_hhmm

AIRCRAFT_CLASSES = ["S", "M", "L"]  # small/medium/large

def _overlap(a1, d1, a2, d2, buffer_min: int = 15) -> bool:
    return not (d1 + buffer_min <= a2 - buffer_min or d2 + buffer_min <= a1 - buffer_min)

def generate_synthetic(
    out_dir: str | Path,
    n_flights: int = 40,
    n_gates: int = 10,
    seed: int = 7,
    day_start_min: int = 5*60,
    day_end_min: int = 23*60,
    include_remote_gate: bool = True,
) -> dict:
    rng = random.Random(seed)
    np.random.seed(seed)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    gates = []
    for g in range(n_gates):
        gates.append({
            "gate_id": f"G{g+1:02d}",
            "terminal": rng.choice(["A","B","C"]),
            "max_class": rng.choice(AIRCRAFT_CLASSES),
            "intl_ok": int(rng.random() < 0.6),
            "remote": 0
        })
    if include_remote_gate:
        gates.append({"gate_id": "RAMP", "terminal": "R", "max_class":"L", "intl_ok": 1, "remote": 1})

    gates_df = pd.DataFrame(gates)

    terminal_distance = {"A": 8, "B": 12, "C": 18, "R": 45}

    flights = []
    bank_centers = np.linspace(day_start_min+60, day_end_min-60, num=4).astype(int).tolist()
    for i in range(n_flights):
        bank = int(rng.choice(bank_centers))
        arr = int(np.clip(rng.gauss(bank, 40), day_start_min, day_end_min-90))
        turn = int(np.clip(rng.gauss(55, 20), 30, 120))
        dep = arr + turn
        ac = rng.choices(AIRCRAFT_CLASSES, weights=[0.45,0.4,0.15])[0]
        pax = int(np.clip(rng.gauss(140 if ac=="M" else (90 if ac=="S" else 220), 30), 40, 330))
        intl = int(rng.random() < 0.18)
        preferred_terminal = rng.choice(["A","B","C"])
        flights.append({
            "flight_id": f"F{i+1:03d}",
            "arr_min": arr,
            "dep_min": dep,
            "arr_time": min_to_hhmm(arr),
            "dep_time": min_to_hhmm(dep),
            "aircraft_class": ac,
            "passengers": pax,
            "is_international": intl,
            "preferred_terminal": preferred_terminal
        })
    flights_df = pd.DataFrame(flights)

    order = {"S":0, "M":1, "L":2}
    compat = np.zeros((len(flights_df), len(gates_df)), dtype=int)
    base_cost = np.zeros((len(flights_df), len(gates_df)), dtype=float)

    for fi, f in flights_df.iterrows():
        for gi, g in gates_df.iterrows():
            ok_class = order[g["max_class"]] >= order[f["aircraft_class"]]
            ok_intl = (g["intl_ok"] == 1) if f["is_international"]==1 else True
            compat[fi, gi] = int(ok_class and ok_intl)
            dist = terminal_distance.get(g["terminal"], 15)
            pref_pen = 0 if g["terminal"] == f["preferred_terminal"] else 6
            noise = rng.uniform(-2, 2)
            base_cost[fi, gi] = (dist + pref_pen + noise) * max(10, f["passengers"]/10.0)

    compat_df = pd.DataFrame(compat, index=flights_df["flight_id"], columns=gates_df["gate_id"])
    cost_df = pd.DataFrame(base_cost, index=flights_df["flight_id"], columns=gates_df["gate_id"])

    overlap = np.zeros((len(flights_df), len(flights_df)), dtype=int)
    for i in range(len(flights_df)):
        for j in range(i+1, len(flights_df)):
            if _overlap(flights_df.loc[i,"arr_min"], flights_df.loc[i,"dep_min"],
                        flights_df.loc[j,"arr_min"], flights_df.loc[j,"dep_min"]):
                overlap[i,j] = overlap[j,i] = 1
    overlap_df = pd.DataFrame(overlap, index=flights_df["flight_id"], columns=flights_df["flight_id"])

    flights_path = out_dir / "flights.csv"
    gates_path = out_dir / "gates.csv"
    compat_path = out_dir / "compat.csv"
    cost_path = out_dir / "base_cost.csv"
    overlap_path = out_dir / "overlap.csv"
    meta_path = out_dir / "meta.json"

    flights_df.to_csv(flights_path, index=False)
    gates_df.to_csv(gates_path, index=False)
    compat_df.to_csv(compat_path)
    cost_df.to_csv(cost_path)
    overlap_df.to_csv(overlap_path)

    meta = {
        "seed": seed,
        "n_flights": int(n_flights),
        "n_gates": int(n_gates) + (1 if include_remote_gate else 0),
        "notes": "Synthetic instance for TatoOps gate assignment optimization."
    }
    meta_path.write_text(pd.Series(meta).to_json(), encoding="utf-8")

    return { "flights": str(flights_path), "gates": str(gates_path), "compat": str(compat_path),
             "base_cost": str(cost_path), "overlap": str(overlap_path), "meta": str(meta_path) }
