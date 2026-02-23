from __future__ import annotations
from pathlib import Path
import pandas as pd
from tatoops.schemas import Flight, Gate, Instance

def load_instance(instance_dir: str | Path) -> Instance:
    d = Path(instance_dir)
    flights_df = pd.read_csv(d / "flights.csv")
    gates_df = pd.read_csv(d / "gates.csv")
    compat_df = pd.read_csv(d / "compat.csv", index_col=0)
    cost_df = pd.read_csv(d / "base_cost.csv", index_col=0)
    overlap_df = pd.read_csv(d / "overlap.csv", index_col=0)

    flights = [
        Flight(
            flight_id=r["flight_id"],
            arr_min=int(r["arr_min"]),
            dep_min=int(r["dep_min"]),
            aircraft_class=str(r["aircraft_class"]),
            passengers=int(r["passengers"]),
            is_international=bool(int(r["is_international"])) if "is_international" in flights_df.columns else False,
        )
        for _, r in flights_df.iterrows()
    ]
    gates = [
        Gate(
            gate_id=r["gate_id"],
            terminal=str(r.get("terminal","T")),
            is_remote=bool(int(r.get("remote",0))),
        )
        for _, r in gates_df.iterrows()
    ]

    meta = {}
    meta_path = d / "meta.json"
    if meta_path.exists():
        try:
            meta = pd.read_json(meta_path, typ="series").to_dict()
        except Exception:
            meta = {}

    meta["flight_ids"] = flights_df["flight_id"].tolist()
    meta["gate_ids"] = gates_df["gate_id"].tolist()

    return Instance(
        flights=flights, gates=gates,
        compat=compat_df.values.astype(int).tolist(),
        base_cost=cost_df.values.astype(float).tolist(),
        overlap=overlap_df.values.astype(int).tolist(),
        meta=meta
    )
