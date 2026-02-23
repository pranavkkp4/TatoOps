from __future__ import annotations
from typing import Dict
import pandas as pd

def build_assignment_table(instance_dir: str, assignments: Dict[str, str]) -> pd.DataFrame:
    flights = pd.read_csv(f"{instance_dir}/flights.csv")
    gates = pd.read_csv(f"{instance_dir}/gates.csv")
    df = flights.copy()
    df["gate_id"] = df["flight_id"].map(assignments)
    df = df.merge(gates[["gate_id","terminal","remote"]], on="gate_id", how="left")
    return df.sort_values(["arr_min","dep_min"]).reset_index(drop=True)
