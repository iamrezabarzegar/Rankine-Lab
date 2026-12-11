import plotly.graph_objects as go
import numpy as np
import CoolProp.CoolProp as CP
import streamlit as st


class ThermoPlotter:
    def __init__(self, fluid="Water"):
        self.fluid = fluid

    @st.cache_data
    def get_saturation_dome(_self):
        T_crit = CP.PropsSI('Tcrit', _self.fluid)
        T_trip = CP.PropsSI('Tmin', _self.fluid)

        T_vals = np.linspace(T_trip, T_crit - 0.1, 100)

        s_f = [CP.PropsSI('S', 'T', t, 'Q', 0, _self.fluid) for t in T_vals]
        h_f = [CP.PropsSI('H', 'T', t, 'Q', 0, _self.fluid) for t in T_vals]

        s_g = [CP.PropsSI('S', 'T', t, 'Q', 1, _self.fluid) for t in T_vals]
        h_g = [CP.PropsSI('H', 'T', t, 'Q', 1, _self.fluid) for t in T_vals]

        return T_vals, s_f, s_g, h_f, h_g

    def plot_ts_diagram(self, states, exergy_mode=False):
        T_dome, s_f, s_g, _, _ = self.get_saturation_dome()

        fig = go.Figure()

        fig.add_trace(go.Scatter(x=s_f + s_g[::-1], y=np.concatenate([T_dome, T_dome[::-1]]),
                                 mode='lines', name='Saturation Line',
                                 line=dict(color='gray', dash='dash')))


        s_cycle = []
        T_cycle = []

        s_cycle.extend([states[1]['s'], states[2]['s']])
        T_cycle.extend([states[1]['T'], states[2]['T']])

        P_high = states[2]['P']
        T_range_boiler = np.linspace(states[2]['T'], states[3]['T'], 20)
        for t in T_range_boiler:
            try:
                s_val = CP.PropsSI('S', 'T', t, 'P', P_high, self.fluid)
                s_cycle.append(s_val)
                T_cycle.append(t)
            except:
                pass

        s_cycle.append(states[4]['s'])
        T_cycle.append(states[4]['T'])

        s_cycle.append(states[1]['s'])
        T_cycle.append(states[1]['T'])

        line_color = '#FF4B4B' if not exergy_mode else '#FFA500'
        fill_color = 'rgba(255, 75, 75, 0.2)' if not exergy_mode else 'rgba(255, 165, 0, 0.1)'

        fig.add_trace(go.Scatter(x=s_cycle, y=T_cycle,
                                 mode='lines+markers', name='Rankine Cycle',
                                 fill='toself', fillcolor=fill_color,
                                 line=dict(color=line_color, width=3)))

        for i in range(1, 5):
            fig.add_annotation(x=states[i]['s'], y=states[i]['T'],
                               text=f"St{i}", showarrow=True, arrowhead=1)

        fig.update_layout(
            title="T-s Diagram (Temperature vs Entropy)",
            xaxis_title="Entropy [J/kg·K]",
            yaxis_title="Temperature [K]",
            template="plotly_dark",
            height=500
        )
        return fig