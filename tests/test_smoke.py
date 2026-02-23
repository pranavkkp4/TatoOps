from pathlib import Path
from tatoops.ingest.generate import generate_synthetic
from tatoops.ingest.load import load_instance
from tatoops.models.gate_assignment_ortools import solve_gate_assignment_cp_sat
from tatoops.schemas import SolveConfig

def test_smoke(tmp_path: Path):
    inst_dir = tmp_path / "inst"
    generate_synthetic(inst_dir, n_flights=15, n_gates=6, seed=1, include_remote_gate=True)
    inst = load_instance(inst_dir)
    res = solve_gate_assignment_cp_sat(inst, SolveConfig(time_limit_s=2))
    assert len(res.assignments) == 15
