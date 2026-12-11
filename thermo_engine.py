import CoolProp.CoolProp as CP
import numpy as np


class RankineCycle:
    def __init__(self):
        self.fluid = "Water"
        self.T0 = 298.15
        self.P0 = 101325

    def to_kelvin(self, t_c):
        return t_c + 273.15

    def simulate(self, P_boiler_bar, P_cond_bar, T_turbine_in_c, eta_turb, eta_pump):

        P_high = P_boiler_bar * 1e5
        P_low = P_cond_bar * 1e5
        T_3 = self.to_kelvin(T_turbine_in_c)

        T_sat_high = CP.PropsSI('T', 'P', P_high, 'Q', 1, self.fluid)
        if T_3 < T_sat_high:
            T_3 = T_sat_high + 5

        h1 = CP.PropsSI('H', 'P', P_low, 'Q', 0, self.fluid)
        s1 = CP.PropsSI('S', 'P', P_low, 'Q', 0, self.fluid)
        T1 = CP.PropsSI('T', 'P', P_low, 'Q', 0, self.fluid)
        v1 = 1 / CP.PropsSI('D', 'P', P_low, 'Q', 0, self.fluid)

        s2s = s1
        h2s = CP.PropsSI('H', 'P', P_high, 'S', s2s, self.fluid)
        w_pump_ideal = h2s - h1
        w_pump_actual = w_pump_ideal / eta_pump
        h2 = h1 + w_pump_actual
        s2 = CP.PropsSI('S', 'H', h2, 'P', P_high, self.fluid)
        T2 = CP.PropsSI('T', 'H', h2, 'P', P_high, self.fluid)


        h3 = CP.PropsSI('H', 'P', P_high, 'T', T_3, self.fluid)
        s3 = CP.PropsSI('S', 'P', P_high, 'T', T_3, self.fluid)
        v3 = 1 / CP.PropsSI('D', 'P', P_high, 'T', T_3, self.fluid)

        s4s = s3
        h4s = CP.PropsSI('H', 'P', P_low, 'S', s4s, self.fluid)
        w_turb_ideal = h3 - h4s
        w_turb_actual = w_turb_ideal * eta_turb
        h4 = h3 - w_turb_actual
        s4 = CP.PropsSI('S', 'H', h4, 'P', P_low, self.fluid)
        T4 = CP.PropsSI('T', 'H', h4, 'P', P_low, self.fluid)
        x4 = CP.PropsSI('Q', 'H', h4, 'P', P_low, self.fluid)

        q_in = h3 - h2
        q_out = h4 - h1
        w_net = w_turb_actual - w_pump_actual
        eta_th = w_net / q_in



        i_pump = self.T0 * (s2 - s1)


        psi_1 = self._get_flow_exergy(h1, s1)
        psi_2 = self._get_flow_exergy(h2, s2)
        psi_3 = self._get_flow_exergy(h3, s3)
        psi_4 = self._get_flow_exergy(h4, s4)

        exergy_destructions = {
            "Pump": max(0, i_pump),
            "Boiler": max(0, self.T0 * (s3 - s2 - (q_in / 1200))),
            "Turbine": max(0, self.T0 * (s4 - s3)),
            "Condenser": max(0, self.T0 * (s1 - s4 - (-q_out / 290)))
        }

        results = {
            "states": {
                1: {'T': T1, 'P': P_low, 's': s1, 'h': h1},
                2: {'T': T2, 'P': P_high, 's': s2, 'h': h2},
                3: {'T': T_3, 'P': P_high, 's': s3, 'h': h3},
                4: {'T': T4, 'P': P_low, 's': s4, 'h': h4, 'x': x4}
            },
            "performance": {
                "eta_th": eta_th,
                "w_net": w_net,
                "q_in": q_in,
                "back_work_ratio": w_pump_actual / w_turb_actual
            },
            "exergy": exergy_destructions
        }
        return results

    def _get_flow_exergy(self, h, s):
        # Calculate Dead State Properties
        h0 = CP.PropsSI('H', 'P', self.P0, 'T', self.T0, self.fluid)
        s0 = CP.PropsSI('S', 'P', self.P0, 'T', self.T0, self.fluid)
        return (h - h0) - self.T0 * (s - s0)