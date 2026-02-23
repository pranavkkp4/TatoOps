from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Optional

class Gate(BaseModel):
    gate_id: str
    terminal: str = "T"
    is_remote: bool = False

class Flight(BaseModel):
    flight_id: str
    arr_min: int = Field(ge=0, le=24*60+12*60)
    dep_min: int = Field(ge=0, le=24*60+12*60)
    aircraft_class: str
    passengers: int = Field(ge=1, le=500)
    is_international: bool = False

class Instance(BaseModel):
    flights: List[Flight]
    gates: List[Gate]
    compat: List[List[int]]  # shape [|F|, |G|]
    base_cost: List[List[float]]  # shape [|F|, |G|]
    overlap: List[List[int]]  # shape [|F|, |F|] symmetric, 1 if overlap
    meta: dict = {}

class SolveConfig(BaseModel):
    time_limit_s: int = 20
    distance_weight: float = 1.0
    remote_gate_penalty: float = 2500.0
    reassignment_penalty: float = 250.0
    use_warm_start: bool = True
