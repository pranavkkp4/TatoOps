from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional
from ortools.sat.python import cp_model
from tatoops.schemas import Instance, SolveConfig

@dataclass
class SolveResult:
    status: str
    objective: float
    assignments: Dict[str, str]
    metrics: Dict[str, Any]
    solve_time_s: float

def solve_gate_assignment_cp_sat(
    inst: Instance,
    cfg: SolveConfig,
    prev_assignments: Optional[Dict[str, str]] = None,
) -> SolveResult:
    flight_ids = inst.meta.get("flight_ids") or [f.flight_id for f in inst.flights]
    gate_ids = inst.meta.get("gate_ids") or [g.gate_id for g in inst.gates]
    F, G = len(flight_ids), len(gate_ids)

    is_remote = {gate_ids[j]: bool(inst.gates[j].is_remote) for j in range(G)}

    # cost matrix (remote gate gets extra penalty)
    cost = [[float(inst.base_cost[i][j]) for j in range(G)] for i in range(F)]
    for i in range(F):
        for j in range(G):
            if is_remote[gate_ids[j]]:
                cost[i][j] += float(cfg.remote_gate_penalty)

    model = cp_model.CpModel()

    # Variables only for compatible pairs
    x = {}
    for i in range(F):
        for j in range(G):
            if inst.compat[i][j] == 1:
                x[(i,j)] = model.NewBoolVar(f"x_{i}_{j}")

    # Each flight exactly one gate
    for i in range(F):
        vars_i = [x[(i,j)] for j in range(G) if (i,j) in x]
        if not vars_i:
            raise ValueError(f"Flight {flight_ids[i]} has no compatible gates. Enable the remote gate (RAMP).")
        model.Add(sum(vars_i) == 1)

    # No overlap conflicts at same gate
    for i in range(F):
        for k in range(i+1, F):
            if inst.overlap[i][k] == 1:
                for j in range(G):
                    if (i,j) in x and (k,j) in x:
                        model.Add(x[(i,j)] + x[(k,j)] <= 1)

    # Objective: minimize scaled cost (CP-SAT uses integer objective)
    SCALE = 10
    model.Minimize(
        sum(int(round(cost[i][j] * cfg.distance_weight * SCALE)) * x[(i,j)] for (i,j) in x)
    )

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(cfg.time_limit_s)
    solver.parameters.num_search_workers = 8

    # Warm start (hints)
    if cfg.use_warm_start and prev_assignments:
        gate_index = {gid: j for j, gid in enumerate(gate_ids)}
        for i, fid in enumerate(flight_ids):
            gid = prev_assignments.get(fid)
            j = gate_index.get(gid) if gid else None
            if j is not None and (i,j) in x:
                model.AddHint(x[(i,j)], 1)

    status = solver.Solve(model)
    status_name = solver.StatusName(status)

    assignments: Dict[str, str] = {}
    for i, fid in enumerate(flight_ids):
        chosen = None
        for j, gid in enumerate(gate_ids):
            var = x.get((i,j))
            if var is not None and solver.Value(var) == 1:
                chosen = gid
                break
        assignments[fid] = chosen or "UNASSIGNED"

    remote_count = sum(1 for _, gid in assignments.items() if is_remote.get(gid, False))
    metrics = {"remote_assignments": int(remote_count), "n_flights": int(F), "n_gates": int(G)}

    return SolveResult(
        status=status_name,
        objective=float(solver.ObjectiveValue()) / SCALE,
        assignments=assignments,
        metrics=metrics,
        solve_time_s=float(solver.WallTime()),
    )
