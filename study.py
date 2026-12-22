"""Robust comfort constraints with explicit interval propagation and soft bounds."""

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from figure import OUT, TEAL, RUST, INK, GRAY, plt, save

A, B = 0.91, 0.32
LOW, HIGH = 22.0, 25.0
HORIZON = 12
P_MAX = 6.0


def profiles():
    t = np.arange(7 * 24)
    hour = t % 24
    outside = 28 + 5 * np.sin(2 * np.pi * (hour - 9) / 24)
    gains = 0.12 + 0.28 * ((hour >= 9) & (hour < 18))
    return (1 - A) * outside + gains, np.where((hour >= 15) & (hour < 21), 0.33, 0.12)


def plan(temp, load, price, bound, sensor_bound=0.0):
    if min(bound, sensor_bound) < 0:
        raise ValueError("Negative disturbance radius")
    n = len(load)
    if not n or len(price) != n:
        raise ValueError("Inconsistent horizon")
    # Row i contains the influence of every earlier disturbance on state i+1.
    power = np.arange(n)[:, None] - np.arange(n)
    G = np.where(power >= 0, A**power, 0)
    drift = A ** np.arange(1, n + 1) * temp + G @ load
    # An error in the current measurement decays geometrically.
    margin = bound * G.sum(axis=1) + sensor_bound * A ** np.arange(1, n + 1)
    # Temperature lies in drift - B G u +/- margin. Penalise comfort slack.
    upper = np.c_[-B * G, -np.eye(n)]
    lower = np.c_[B * G, -np.eye(n)]
    res = linprog(
        np.r_[price, np.full(n, 50.0)],
        A_ub=np.vstack([upper, lower]),
        b_ub=np.r_[HIGH - drift - margin, drift - margin - LOW],
        bounds=[(0, P_MAX)] * n + [(0, None)] * n,
        method="highs",
    )
    if not res.success:
        raise RuntimeError(res.message)
    u = res.x[:n]
    return u, drift - B * G @ u, margin, res.x[n:]


def simulate(errors, bound):
    load, price = profiles()
    if len(errors) != len(load):
        raise ValueError("Supply exactly seven days")
    t = 23.5
    records = []
    for i, w in enumerate(errors):
        window = slice(i, i + HORIZON)
        u, center, margin, slack = plan(t, load[window], price[window], bound)
        t = A * t + load[i] - B * u[0] + w
        records.append(
            (i, t, u[0], price[i] * u[0], max(0, t - HIGH, LOW - t), slack[0])
        )
    return pd.DataFrame(
        records, columns=["hour", "temp_C", "kW", "EUR", "degree_hours", "slack_C"]
    )


def main():
    results = []
    cases = {}
    for seed in range(12):
        w = np.random.default_rng(seed).uniform(-0.14, 0.14, 168)
        for bound in [0, 0.07, 0.14]:
            df = simulate(w, bound)
            results.append(
                [
                    seed,
                    bound,
                    df.EUR.sum(),
                    df.degree_hours.sum(),
                    df.kW.sum(),
                    df.slack_C.max(),
                ]
            )
            if seed == 0:
                cases[bound] = df
                df.to_csv(
                    OUT / f"sample_{bound:.2f}.csv", index=False, float_format="%.6f"
                )
    scores = pd.DataFrame(
        results,
        columns=["seed", "radius_C", "EUR", "degree_hours", "kWh", "max_first_slack"],
    )
    scores.to_csv(OUT / "runs.csv", index=False)
    print(scores.groupby("radius_C").mean().round(4))
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(8.6, 3.2), gridspec_kw={"width_ratios": [1.5, 1]}
    )
    fig.subplots_adjust(wspace=0.32)
    a.axhline(HIGH, ls="--", c=GRAY, lw=1)
    for radius, color in [(0, RUST), (0.07, GRAY), (0.14, TEAL)]:
        group = scores[scores.radius_C == radius]
        a.plot(
            np.arange(48) + 1,
            cases[radius].temp_C[:48],
            c=color,
            lw=1.3,
            label=f"±{radius:.2f} °C",
        )
        b.scatter(group.EUR, group.degree_hours, s=19, color=color, alpha=0.8)
    a.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3, columnspacing=1)
    a.set(
        xlabel="Hour of first weather trace",
        ylabel="Room temperature (°C)",
        xlim=(0, 48),
    )
    b.set(xlabel="Weekly electricity cost (€)", ylabel="Comfort violation (°C h)")
    save(fig)


if __name__ == "__main__":
    main()
