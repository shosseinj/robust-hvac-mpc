# Robust HVAC control with biased sensors

Allowing for a temperature disturbance of ±0.14 °C per hour removed comfort violations in all 12 simulated weeks at an average cost of €2.30 extra per week. A separate experiment shows why that margin alone fails when the sensor reads low.

![First 48 hours of one run and weekly outcomes for three disturbance bounds. Each point represents one simulated week.](results/figure.svg)

*First 48 hours of one run and weekly outcomes for three disturbance bounds. Each point represents one simulated week.*

## Closed-loop simulation  ·  12 paired weeks

Every hour a linear program schedules up to 12 hours of cooling, applies the first action and measures the zone again. It minimizes electricity cost plus €50 per degree-hour of comfort slack. Cooling is limited to 6 kW. Every policy sees the same disturbance sequences and a 22–25 °C comfort band.

| Disturbance bound | Cost / week | Energy / week | Outside band |
|:---|---:|---:|---:|
| Nominal | €45.49 | 278.84 kWh | 3.475 °C·h |
| ±0.07 °C | €46.54 | 278.64 kWh | 0.850 °C·h |
| ±0.14 °C | €47.78 | 278.40 kWh | 0.000 °C·h |

## The cost of a low reading

With a sinusoidal disturbance of amplitude 0.14 °C and a sensor bias of −0.30 °C, weekly violations reached 12.04 °C·h. Accounting for the sensor error brought this to zero and raised cost from €49.38 to €52.38. Doubling the disturbance amplitude left 2.11 °C·h even with both margins.

The state update is T[k+1] = 0.91 T[k] + d[k] − 0.32 u[k] + w[k]. At lead j the interval radius is

```math
m_j = 0.91^j b + r \sum_{i=0}^{j-1}0.91^i
```

Here b bounds measurement error and r bounds each process disturbance. The nominal path must stay inside [22 + m, 25 − m] up to the penalized slack. Soft bounds preserve feasibility under actuator saturation. Comfort therefore depends on the uncertainty model and available power.

[Paired runs](results/runs.csv) use uniform disturbances. The separate [18-case stress test](results/stress.csv) crosses three sensor biases, two disturbance amplitudes and three controller designs. Tests enumerate all 32 disturbance corners of a five-step example.

## Reproduce the results

Run from the repository root in a fresh Python 3.12 environment. The bundled inputs and fixed random seeds allow offline execution after installation.

```bash
python -m pip install -r requirements.txt
python study.py
python stress.py
python -m unittest -v
```

The scripts overwrite the generated files in [results](results/). Set `PRINT_FIGURES` to an existing directory to export additional PDF and PNG copies.
