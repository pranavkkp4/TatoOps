from __future__ import annotations
from typing import Dict, Any
import pandas as pd

def compute_kpis(instance_dir: str, assignments: Dict[str,str]) -> Dict[str, Any]:
    flights = pd.read_csv(f"{instance_dir}/flights.csv")
    gates = pd.read_csv(f"{instance_dir}/gates.csv")
    df = flights.copy()
    df["gate_id"] = df["flight_id"].map(assignments)
    df = df.merge(gates[["gate_id","terminal","remote"]], on="gate_id", how="left")

    util = df.groupby("gate_id").apply(lambda x: (x["dep_min"]-x["arr_min"]).sum()).to_dict()
    return {
        "n_flights": int(len(df)),
        "remote_assignments": int(df["remote"].fillna(0).sum()),
        "gate_util_minutes": {str(k): int(v) for k,v in util.items()},
    }
