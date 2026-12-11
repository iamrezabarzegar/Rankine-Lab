# Rankine Lab

Rankine Lab is a small web application I built for Thermodynamics I. It solves the simple Rankine cycle with water as the working fluid and updates the result while you move five sliders: boiler pressure, condenser pressure, turbine inlet temperature, and the isentropic efficiencies of the turbine and the pump. It shows the thermal efficiency, net work, heat input and the four states, draws the cycle on a T-s diagram and, with **Exergy Vision** switched on, a bar chart of the exergy destroyed in each component.

All water properties come from [CoolProp](http://www.coolprop.org/), which uses the IAPWS-95 formulation. The interface is written with [Streamlit](https://streamlit.io/) and [Plotly](https://plotly.com/python/).

![Rankine Lab at the default settings: control panel on the left, T-s diagram, efficiency, net work, heat input and the property table on the right](docs/images/app-default-settings.png)

*The control panel and the results panel at the default settings (80 bar, 500 °C, 0.10 bar, both efficiencies 85%).*

## The cycle model

The model follows the four states of the simple cycle: saturated liquid leaves the condenser (1), the pump raises it to boiler pressure (2), the boiler heats it to the turbine inlet temperature (3), and the turbine expands it back to condenser pressure (4).

![Layout of the simple Rankine cycle with pump, boiler, turbine and condenser and the state numbers used in the code](docs/images/cycle-layout.png)

The pump and the turbine are described by their isentropic efficiencies, so the code first finds the isentropic exit states $h_{2s}$ and $h_{4s}$ at the same entropy as the inlet:

$$w_p = \frac{h_{2s} - h_1}{\eta_p}, \qquad w_t = \eta_t \left(h_3 - h_{4s}\right)$$

$$q_{in} = h_3 - h_2, \qquad \eta_{th} = \frac{w_t - w_p}{q_{in}}$$

For the exergy chart, the dead state is 25 °C and 1 atm ($T_0$ = 298.15 K), heat is taken from a source at 1200 K and rejected to a sink at 290 K. The exergy destroyed in each component is $T_0$ times its entropy generation, for example $T_0 \left(s_3 - s_2 - q_{in}/1200\right)$ in the boiler.

## Verification

With both efficiencies set to 100%, the engine reproduces the ideal cycles of Examples 10-1 and 10-3 of Çengel and Boles (seventh edition). Every enthalpy agrees within 0.11 kJ/kg and every efficiency to the last printed digit:

| Example | Boiler pressure, turbine inlet, condenser pressure | Book efficiency | Rankine Lab |
|:--|:--|--:|--:|
| 10-1 | 30 bar, 350 °C, 0.75 bar | 26.0% | 26.02% |
| 10-3(a) | 30 bar, 350 °C, 0.10 bar | 33.4% | 33.44% |
| 10-3(b) | 30 bar, 600 °C, 0.10 bar | 37.3% | 37.26% |
| 10-3(c) | 150 bar, 600 °C, 0.10 bar | 43.0% | 43.03% |

An independent calculation with the IAPWS-IF97 formulation agrees within 0.002 percentage points of efficiency.

## Results at the default point

At 80 bar, 500 °C and 0.10 bar with both efficiencies at 85%, the pump takes 9.48 kJ/kg, less than 1% of the turbine work of 1078.87 kJ/kg. The net work is 1069.39 kJ/kg, the heat input 3198.21 kJ/kg and the thermal efficiency 33.44%. The steam leaves the turbine with a quality of 0.890.

![Thermal efficiency computed by the engine against boiler pressure, condenser pressure, turbine inlet temperature and turbine efficiency](docs/images/efficiency-parameter-study.png)

*Thermal efficiency against each slider, with the other inputs at their default values.*

![The default cycle redrawn on a T-s diagram from the app's state data, with the process path for comparison](docs/images/default-cycle-ts-diagram.png)

*The default cycle redrawn from the app's data (red) and the process path (blue). The app closes the cycle with straight lines between the states.*

## Running it

You need Python 3.10 or newer.

```bash
git clone https://github.com/iamrezabarzegar/Rankine-Lab.git
cd Rankine-Lab
python -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit opens the app at `http://localhost:8501`. On Windows, `run_lab.bat` and `run_lab.ps1` create the virtual environment, install the requirements and start the app in one step.

On 11 December 2026 I ran the app on Linux with Python 3.11, Streamlit 1.68.0, CoolProp 8.1.0, Plotly 7.2.0 and pandas 3.1.2. At the default settings it showed 33.44%, 1069.4 kJ/kg and 3198.2 kJ/kg, the same values as in the report. I have not tested the two Windows launchers.

## Repository layout

| Path | Contents |
|:--|:--|
| `app.py` | Streamlit page: sliders, metrics, property table and charts |
| `thermo_engine.py` | `RankineCycle`: states, work, heat, efficiency and exergy destruction |
| `plot_engine.py` | `ThermoPlotter`: saturation dome and T-s diagram |
| `requirements.txt` | Python dependencies |
| `run_lab.bat`, `run_lab.ps1` | Windows launchers |
| `docs/` | Project report (PDF and Word) and the figures used here |

## Limitations

- The model is the simple cycle only: no reheat, no regeneration, no pressure losses, and no mass flow or power output.
- The exergy chart uses a fixed 1200 K source and a 290 K sink, which lies below the 298.15 K dead state, and the page states neither temperature. Its axis says W/kg, but the values are in J/kg.
- The T-s diagram draws evaporation as a sloped line and the turbine expansion as a straight line, and a superheated exhaust shows a quality of -1.00 in the property table.
- A turbine inlet temperature below saturation is silently replaced by the saturation temperature plus 5 K.
- `requirements.txt` pins no versions.

## Report

The full write-up, with the verification against the textbook, an independent property calculation, a parameter study and the behavior at the limits of the sliders, is in [docs/Rankine Lab - Project Report.pdf](docs/Rankine%20Lab%20-%20Project%20Report.pdf) ([Word version](docs/Rankine%20Lab%20-%20Project%20Report.docx)).

Course project for Thermodynamics I (instructor: Dr. Hossein Pakzad), Sharif University of Technology.

## License

MIT License. See [LICENSE](LICENSE).

---

Reza Barzegar, B.Sc. student in Mechanical Engineering, Sharif University of Technology · [github.com/iamrezabarzegar](https://github.com/iamrezabarzegar)
