"""Cross disturbance amplitude and sensing bias without retuning the controller."""

from study import OUT, A, B, LOW, HIGH, HORIZON, profiles, plan
import numpy as np
import pandas as pd


def check_case(sensor_bias, amplitude, radius, sensor_bound=0.0):
    d, price = profiles()
    actual = 23.5
    total = cost = worst = 0.0
    for k in range(len(d)):
        w = slice(k, k + HORIZON)
        power = plan(actual + sensor_bias, d[w], price[w], radius, sensor_bound)[0][0]
        error = amplitude * np.sin(2 * np.pi * (k - 8) / 24)
        actual = A * actual + d[k] - B * power + error
        breach = max(0, LOW - actual, actual - HIGH)
        worst = max(breach, worst)
        total += breach
        cost += price[k] * power
    return cost, total, worst


if __name__ == "__main__":
    rows = []
    for bias in [-0.3, 0, 0.3]:
        for size in [0.14, 0.28]:
            for radius, sensor in [(0.0, 0.0), (0.14, 0.0), (0.14, 0.30)]:
                rows.append(
                    (
                        bias,
                        size,
                        radius,
                        sensor,
                        *check_case(bias, size, radius, sensor),
                    )
                )
    results = pd.DataFrame(
        rows,
        columns=[
            "bias",
            "amplitude",
            "radius",
            "sensor_bound",
            "EUR",
            "degree_hours",
            "worst_C",
        ],
    )
    print(results.round(3).to_string(index=False))
    results.to_csv(OUT / "stress.csv", index=False)
