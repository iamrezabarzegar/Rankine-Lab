import streamlit as st
import pandas as pd
import plotly.express as px
from thermo_engine import RankineCycle
from plot_engine import ThermoPlotter

st.set_page_config(page_title="Rankine", layout="wide", page_icon="⚙️")



st.sidebar.header("Control Panel")

P_boiler = st.sidebar.slider("Boiler Pressure (bar)", 10, 200, 80, help="Pressure at State 2 & 3")
T_boiler = st.sidebar.slider("Turbine Inlet Temp (°C)", 200, 700, 500, help="Temperature at State 3")
P_cond = st.sidebar.slider("Condenser Pressure (bar)", 0.05, 5.0, 0.10, help="Pressure at State 1 & 4")

st.sidebar.markdown("---")
st.sidebar.subheader("Component Efficiencies")
eta_turb = st.sidebar.slider("Turbine Isentropic Eff. (%)", 60, 100, 85) / 100.0
eta_pump = st.sidebar.slider("Pump Isentropic Eff. (%)", 60, 100, 85) / 100.0

exergy_mode = st.sidebar.checkbox("Exergy Vision", value=False)

model = RankineCycle()
plotter = ThermoPlotter()

try:
    results = model.simulate(P_boiler, P_cond, T_boiler, eta_turb, eta_pump)
except Exception as e:
    st.error(f"Simulation Error: {e}. Please adjust parameters to stay within physical limits.")
    st.stop()

col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("Temperature-Entropy (T-s) Diagram")
    fig_ts = plotter.plot_ts_diagram(results['states'], exergy_mode)
    st.plotly_chart(fig_ts, use_container_width=True)

with col2:
    st.subheader("Cycle Performance")

    eff = results['performance']['eta_th'] * 100

    m1, m2, m3 = st.columns(3)
    m1.metric("Thermal Efficiency", f"{eff:.2f}%", help="First Law Efficiency")
    m2.metric("Net Work Output", f"{results['performance']['w_net'] / 1000:.1f} kJ/kg")
    m3.metric("Heat Input", f"{results['performance']['q_in'] / 1000:.1f} kJ/kg")

    st.markdown("---")

    st.markdown("#### Real time Properties (IAPWS-95)")
    df_states = pd.DataFrame(results['states']).T
    df_states = df_states[['T', 'P', 'h', 's', 'x']]
    df_states['T'] = df_states['T'] - 273.15
    df_states['P'] = df_states['P'] / 1e5
    df_states['h'] = df_states['h'] / 1000
    df_states['s'] = df_states['s'] / 1000

    st.dataframe(df_states.style.format("{:.2f}"), use_container_width=True)

if exergy_mode:
    st.markdown("---")
    st.subheader("Exergy Analysis (2nd Law)")

    e_col1, e_col2 = st.columns([1, 2])

    with e_col1:
        st.info("""
        Exergy Destruction ($\dot{I}$). 
        """)

    with e_col2:
        exergy_data = results['exergy']
        df_ex = pd.DataFrame(list(exergy_data.items()), columns=['Component', 'Destruction (W/kg)'])

        fig_ex = px.bar(df_ex, x='Component', y='Destruction (W/kg)',
                        color='Destruction (W/kg)',
                        color_continuous_scale='Reds',
                        title="useful work being lost ( the most )")
        st.plotly_chart(fig_ex, use_container_width=True)

st.markdown("---")
