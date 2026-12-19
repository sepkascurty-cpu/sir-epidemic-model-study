#!/usr/bin/env python3
"""SIR epidemic model — a small, runnable research simulation.

Plain-words version: imagine a town of 100,000 people. Everyone is in one
of three buckets:

    S = Susceptible  (healthy, can still catch it)
    I = Infected     (sick right now, can spread it)
    R = Recovered    (had it, now immune — for this study, permanently)

Every day some people flow S -> I (new infections) and some flow I -> R
(recoveries). Two numbers control everything:

    beta  — how effectively the disease spreads on contact
    gamma — how fast people recover (1 / infectious period in days)

Their ratio is the famous R0 = beta / gamma: the average number of people
one infected person infects while nobody is immune yet. R0 > 1 means the
outbreak grows; R0 < 1 means it fizzles out.

Run it:  python3 sir_model.py
"""

from dataclasses import dataclass


@dataclass
class Result:
    r0: float
    peak_infected: float
    peak_day: float
    total_infected: float
    days_over_capacity: int


def simulate(
    population: int = 100_000,
    initial_infected: int = 10,
    r0: float = 2.5,
    infectious_days: float = 7.0,
    days: int = 300,
    intervention_day: float | None = None,
    beta_cut: float = 0.0,
    hospital_rate: float = 0.05,
    hospital_beds: int = 500,
) -> Result:
    """Integrate the SIR equations with small Euler steps (dt = 0.1 day).

    intervention_day / beta_cut model a public-health measure (masks,
    distancing, closures) that reduces transmission by `beta_cut`
    (0.5 = halved) starting on that day.
    """
    gamma = 1.0 / infectious_days
    beta = r0 * gamma

    s = float(population - initial_infected)
    i = float(initial_infected)
    r = 0.0

    dt = 0.1
    peak_infected, peak_day = i, 0.0
    days_over_capacity = 0
    counted_days: set[int] = set()

    for step in range(int(days / dt) + 1):
        t = step * dt
        if i > peak_infected:
            peak_infected, peak_day = i, t

        # Hospital load: a fixed share of currently-infected people
        # needs a bed. Count whole days where demand exceeds supply.
        whole_day = int(t)
        if whole_day not in counted_days:
            counted_days.add(whole_day)
            if i * hospital_rate > hospital_beds:
                days_over_capacity += 1

        active_beta = beta
        if intervention_day is not None and t >= intervention_day:
            active_beta = beta * (1.0 - beta_cut)

        new_infections = active_beta * s * i / population
        recoveries = gamma * i
        s -= new_infections * dt
        i += (new_infections - recoveries) * dt
        r += recoveries * dt

    return Result(
        r0=r0,
        peak_infected=peak_infected,
        peak_day=peak_day,
        total_infected=r,
        days_over_capacity=days_over_capacity,
    )


def herd_immunity_threshold(r0: float) -> float:
    """Share of the population that must be immune for growth to stop.

    Derivation in one line: spread stops when each case replaces itself
    with less than one new case, i.e. R0 * (S/N) < 1, so S/N < 1/R0 and
    the immune share must exceed 1 - 1/R0.
    """
    return 1.0 - 1.0 / r0


def report(title: str, res: Result, population: int = 100_000) -> None:
    print(
        f"{title:<42} peak {res.peak_infected:>8,.0f} infected "
        f"({res.peak_infected / population:5.1%} of pop) on day {res.peak_day:>5.0f} | "
        f"total infected {res.total_infected:>8,.0f} "
        f"({res.total_infected / population:5.1%}) | "
        f"days over hospital capacity: {res.days_over_capacity}"
    )


if __name__ == "__main__":
    print("=== How R0 alone changes the outbreak (no intervention) ===")
    for r0 in (1.2, 1.5, 2.5, 4.0):
        report(f"R0 = {r0}", simulate(r0=r0))
        print(f"{'':<42} herd-immunity threshold: {herd_immunity_threshold(r0):.1%}")

    print("\n=== Same disease (R0 = 2.5), different intervention timing ===")
    report("no intervention", simulate(r0=2.5))
    report("transmission -30% from day 30", simulate(r0=2.5, intervention_day=30, beta_cut=0.3))
    report("transmission -50% from day 30", simulate(r0=2.5, intervention_day=30, beta_cut=0.5))
    report("transmission -50% from day 60 (late)", simulate(r0=2.5, intervention_day=60, beta_cut=0.5))
