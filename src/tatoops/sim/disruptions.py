from __future__ import annotations
from dataclasses import dataclass
from typing import Dict
from pathlib import Path
import pandas as pd

@dataclass
class Disruption:
    name: str
    flight_delays: Dict[str, int]
    closed_gates: set[str]

def apply_disruption(instance_dir: str | Path, out_dir: str | Path, disruption: Disruption) -> str:
    instance_dir = Path(instance_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    flights = pd.read_csv(instance_dir / "flights.csv")
    gates = pd.read_csv(instance_dir / "gates.csv")
    compat = pd.read_csv(instance_dir / "compat.csv", index_col=0)
    base_cost = pd.read_csv(instance_dir / "base_cost.csv", index_col=0)

    delay_map = disruption.flight_delays or {}
    flights["delay_min"] = flights["flight_id"].map(delay_map).fillna(0).astype(int)
    flights["arr_min"] = flights["arr_min"] + flights["delay_min"]
    flights["dep_min"] = flights["dep_min"] + flights["delay_min"]

    # recompute overlap after delays
    flights2 = flights[["flight_id","arr_min","dep_min"]].set_index("flight_id")
    ids = flights2.index.tolist()
    buffer_min = 15
    overlap = pd.DataFrame(0, index=ids, columns=ids, dtype=int)
    for i in range(len(ids)):
        for j in range(i+1, len(ids)):
            ri = flights2.loc[ids[i]]
            rj = flights2.loc[ids[j]]
            ok = not (ri.dep_min + buffer_min <= rj.arr_min - buffer_min or rj.dep_min + buffer_min <= ri.arr_min - buffer_min)
            if ok:
                overlap.iloc[i,j] = overlap.iloc[j,i] = 1

    for gid in disruption.closed_gates:
        if gid in compat.columns:
            compat[gid] = 0

    flights.to_csv(out_dir / "flights.csv", index=False)
    gates.to_csv(out_dir / "gates.csv", index=False)
    compat.to_csv(out_dir / "compat.csv")
    base_cost.to_csv(out_dir / "base_cost.csv")
    overlap.to_csv(out_dir / "overlap.csv")
    (out_dir / "meta.json").write_text(f'{{"disruption":"{disruption.name}"}}', encoding="utf-8")
    return str(out_dir)
