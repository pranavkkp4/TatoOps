from __future__ import annotations
import streamlit as st
import plotly.express as px
from tatoops.ingest.generate import generate_synthetic
from tatoops.ingest.load import load_instance
from tatoops.models.gate_assignment_ortools import solve_gate_assignment_cp_sat
from tatoops.schemas import SolveConfig
from tatoops.models.report import build_assignment_table

st.set_page_config(page_title="TatoOps Gate Assignment", layout="wide")
st.title("TatoOps — Gate Assignment Optimizer")
st.caption("Generate scenarios, optimize assignments, and inspect operational KPIs.")

with st.sidebar:
    st.header("Scenario")
    mode = st.radio("Input mode", ["Generate synthetic", "Use existing instance folder"])
    if mode == "Generate synthetic":
        n_flights = st.slider("Flights", 15, 120, 40, 5)
        n_gates = st.slider("Gates", 5, 40, 10, 1)
        seed = st.number_input("Seed", 0, 10_000, 7, 1)
        include_remote = st.checkbox("Include remote gate (RAMP)", value=True)
        instance_dir = st.text_input("Output folder", "data/raw/sample_instance")
        if st.button("Generate"):
            generate_synthetic(instance_dir, n_flights=n_flights, n_gates=n_gates, seed=int(seed), include_remote_gate=include_remote)
            st.success(f"Generated in {instance_dir}")
    else:
        instance_dir = st.text_input("Instance folder", "data/raw/sample_instance")

    st.header("Solver")
    time_limit = st.slider("Time limit (s)", 2, 60, 20, 1)
    distance_weight = st.slider("Distance weight", 0.1, 5.0, 1.0, 0.1)
    remote_penalty = st.slider("Remote gate penalty", 0.0, 10000.0, 2500.0, 250.0)

if st.button("Optimize"):
    inst = load_instance(instance_dir)
    cfg = SolveConfig(time_limit_s=int(time_limit), distance_weight=float(distance_weight), remote_gate_penalty=float(remote_penalty))
    res = solve_gate_assignment_cp_sat(inst, cfg)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Status", res.status)
    c2.metric("Objective", f"{res.objective:.2f}")
    c3.metric("Solve time (s)", f"{res.solve_time_s:.2f}")
    c4.metric("Remote assigns", res.metrics.get("remote_assignments", 0))

    df = build_assignment_table(instance_dir, res.assignments)

    st.subheader("Assignments (sorted by arrival)")
    st.dataframe(df, use_container_width=True, height=420)

    st.subheader("Gate Utilization (minutes occupied)")
    util = df.groupby("gate_id").apply(lambda x: (x["dep_min"]-x["arr_min"]).sum()).reset_index(name="occupied_min")
    st.plotly_chart(px.bar(util.sort_values("occupied_min", ascending=False), x="gate_id", y="occupied_min"), use_container_width=True)

    st.subheader("Terminal Mix")
    mix = df["terminal"].fillna("UNK").value_counts().reset_index()
    mix.columns = ["terminal","count"]
    st.plotly_chart(px.pie(mix, names="terminal", values="count"), use_container_width=True)
else:
    st.info("Generate or point to an instance folder, then click Optimize.")
