import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="F1 Lap-Time & Regenerative Braking Simulator", layout="wide")


def simulate_lap(mass_kg: float, cl_area: float, cd_area: float, grip_mu: float, mgu_k_kw: float, track_len_m: float = 5278.0):
    n = 200
    ds = track_len_m / n
    s = np.linspace(0, track_len_m, n)
    # Track curvature profile (corners at 20%, 50%, 80% of lap)
    curvature = 0.008 * np.exp(-((s - 0.2 * track_len_m) / 140) ** 2) + 0.011 * np.exp(-((s - 0.5 * track_len_m) / 160) ** 2) + 0.009 * np.exp(-((s - 0.8 * track_len_m) / 150) ** 2)
    rho = 1.225
    g = 9.81
    v_corner = np.sqrt((grip_mu * g) / np.maximum(curvature - 0.5 * rho * cl_area * grip_mu / mass_kg, 1e-4))
    v_corner = np.clip(v_corner, 22.0, 95.0)

    v = np.copy(v_corner)
    p_ice = 560e3
    for i in range(1, n):
        df_down = 0.5 * rho * cl_area * v[i - 1] ** 2
        f_drag = 0.5 * rho * cd_area * v[i - 1] ** 2
        f_drive = min((p_ice + mgu_k_kw * 1e3) / max(v[i - 1], 10.0), grip_mu * (mass_kg * g + df_down))
        a_net = (f_drive - f_drag) / mass_kg
        v[i] = min(v[i], np.sqrt(max(v[i - 1] ** 2 + 2 * a_net * ds, 1.0)))

    for i in range(n - 2, -1, -1):
        df_down = 0.5 * rho * cl_area * v[i + 1] ** 2
        f_brake = grip_mu * (mass_kg * g + df_down)
        a_brake = f_brake / mass_kg
        v[i] = min(v[i], np.sqrt(max(v[i + 1] ** 2 + 2 * a_brake * ds, 1.0)))

    dt = ds / np.maximum(v, 5.0)
    lap_time_s = float(np.sum(dt))
    dv = np.diff(v, prepend=v[0])
    regen_kw = np.where(dv < 0, np.minimum(mgu_k_kw, np.abs(mass_kg * v * dv / np.maximum(dt, 1e-3)) / 1000.0), 0.0)
    soc = 1.0 - np.cumsum(np.where(dv > 0, mgu_k_kw * dt / 4000.0, -regen_kw * dt / 4000.0))
    soc = np.clip(soc, 0.05, 1.0)
    return lap_time_s, pd.DataFrame({"Distance (m)": s, "Speed (km/h)": v * 3.6, "Regen Power (kW)": regen_kw, "Battery SoC": soc})


st.title("F1 Lap-Time & Regenerative Braking Simulator")

with st.sidebar:
    st.header("Vehicle & ERS Parameters")
    mass_kg = st.slider("Vehicle Mass (kg)", 760, 840, 798)
    cl_area = st.slider("Downforce Cl*A", 2.5, 5.5, 3.8, 0.1)
    cd_area = st.slider("Drag Cd*A", 0.7, 1.4, 1.05, 0.05)
    grip_mu = st.slider("Tyre Grip (mu)", 1.3, 2.0, 1.65, 0.05)
    mgu_k_kw = st.slider("MGU-K Power (kW)", 0, 350, 120, 10)

lap_time_s, sim_df = simulate_lap(mass_kg, cl_area, cd_area, grip_mu, mgu_k_kw)

with st.container(border=True):
    m1, m2, m3 = st.columns(3)
    m1.metric("Simulated Lap Time", f"{lap_time_s:.2f} s")
    m2.metric("Peak Speed", f"{sim_df['Speed (km/h)'].max():.1f} km/h")
    m3.metric("Min Battery SoC", f"{sim_df['Battery SoC'].min():.1%}")

with st.container(border=True):
    st.subheader("Speed Trace & MGU-K Regeneration")
    st.line_chart(sim_df.set_index("Distance (m)")[["Speed (km/h)", "Regen Power (kW)"]])
