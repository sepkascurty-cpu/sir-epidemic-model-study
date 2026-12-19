# SIR Epidemic Model — A Mini Research Study

![Domain](https://img.shields.io/badge/domain-biology%20%2B%20applied%20maths-2e7d32)
![Model](https://img.shields.io/badge/model-SIR%20compartmental-blue)
![Code](https://img.shields.io/badge/code-Python%203%2C%20no%20dependencies-yellow)
![Type](https://img.shields.io/badge/type-mini--research-purple)

## TL;DR

A disease spreading through a town behaves a lot like a rumour spreading
through a school: it starts with a few people, grows faster and faster,
then slows down — not because the rumour got boring, but because almost
everyone has already heard it. The **SIR model** turns that intuition into
three equations. Simulating a town of 100,000 people, this study finds:

- **R0 is destiny.** At R0 = 1.5 the outbreak peaks at 6,321 simultaneous
  infections; at R0 = 2.5 it peaks at **23,458 (23.5% of the whole town
  sick at once)**; at R0 = 4.0, 40,629 people (40.6%) are sick at the peak.
- **"Flattening the curve" works — if it is early and strong enough.**
  Cutting transmission by 50% from day 30 drops the peak from 23,458 to
  **5,744** and keeps hospitals under capacity every single day.
- **The same intervention 30 days later is nearly useless.** Starting the
  identical 50% cut on day 60 changes the peak by exactly **zero** (the
  peak already happened on day 45) and only trims total infections from
  89.4% to 86.7% of the population.
- **Overshoot is real.** Herd immunity for R0 = 2.5 starts at 60% immune,
  yet the uncontrolled outbreak still infects **89.4%** of the town before
  it burns out — momentum carries it far past the threshold.

![SIR model diagram](architecture.svg)

---

## 1. Research question

> Given a fixed population and a disease with a known infectious period,
> how do (a) the basic reproduction number R0 and (b) the timing and
> strength of a transmission-reducing intervention determine the peak
> number of simultaneous infections, the total share of the population
> eventually infected, and the number of days hospital demand exceeds
> capacity?

## 2. Background — the idea in plain words first

Imagine everyone in town carries one of three labels:

| Label | Meaning | Everyday analogy |
|-------|---------|------------------|
| **S** — Susceptible | Healthy, can still catch it | Hasn't heard the rumour yet |
| **I** — Infected | Sick right now, can spread it | Actively telling people the rumour |
| **R** — Recovered | Had it, now immune | Heard it, bored of it, won't spread it |

People only move in one direction: **S → I → R**. Two rates control the
flow:

- **β (beta), the transmission rate** — how effectively contacts turn
  into new infections. Masks, distancing, and closures all act by
  shrinking β.
- **γ (gamma), the recovery rate** — the reciprocal of the infectious
  period. Sick for 7 days on average ⇒ γ = 1/7 per day.

Their ratio is the number you saw in every news broadcast during the
pandemic:

$$R_0 = \frac{\beta}{\gamma}$$

**R0 is simply "how many people does one infected person infect, on
average, while everyone is still susceptible?"** If R0 > 1, each
generation of cases is bigger than the last and the outbreak grows. If
R0 < 1, it fizzles out on its own.

## 3. Method

### 3.1 The equations

The Kermack–McKendrick SIR model (1927) describes the flows as
differential equations — "how fast is each bucket changing right now?":

$$
\frac{dS}{dt} = -\beta \frac{S I}{N}, \qquad
\frac{dI}{dt} = \beta \frac{S I}{N} - \gamma I, \qquad
\frac{dR}{dt} = \gamma I
$$

The term β·S·I/N is the heart of the model: new infections need a meeting
between a susceptible and an infected person, so the rate is proportional
to **both** populations, divided by the total N. That single product is
what creates the famous epidemic curve — growth is explosive while S is
large, then starves itself as S runs out.

### 3.2 Simulation setup

| Parameter | Value | Notes |
|-----------|-------|-------|
| Population N | 100,000 | A medium-sized town |
| Initial infected | 10 | Day 0 seed |
| Infectious period | 7 days | γ = 1/7 ≈ 0.143 /day |
| R0 scenarios | 1.2, 1.5, 2.5, 4.0 | β derived as R0 · γ |
| Intervention | β cut by 30% or 50% | Starting day 30 or day 60 |
| Hospital demand | 5% of currently infected | Capacity: 500 beds |
| Integration | Euler, dt = 0.1 day | 300 simulated days |

The full simulation is [`sir_model.py`](sir_model.py) — pure Python 3,
no dependencies. Run it and every number in this README reproduces
exactly:

```bash
python3 sir_model.py
```

## 4. Results

### 4.1 R0 alone decides the shape of the disaster

| R0 | Peak infected | Peak day | Total infected | Herd-immunity threshold | Days over hospital capacity |
|----|--------------:|---------:|---------------:|------------------------:|----------------------------:|
| 1.2 | 1,483 (1.5%) | 226 | 27,270 (27.3%) | 16.7% | 0 |
| 1.5 | 6,321 (6.3%) | 113 | 58,334 (58.3%) | 33.3% | 0 |
| 2.5 | 23,458 (23.5%) | 45 | 89,356 (89.4%) | 60.0% | **26** |
| 4.0 | 40,629 (40.6%) | 25 | 98,080 (98.1%) | 75.0% | **23** |

Three findings stand out:

1. **Peak height is brutally nonlinear.** Going from R0 = 1.5 to 2.5
   (a 67% increase) multiplies the peak by 3.7×. Small changes in
   transmissibility are not small changes in outcome — this is why a
   slightly-more-contagious variant can overwhelm a system that coped
   with the previous one.
2. **Faster diseases peak sooner.** R0 = 4.0 peaks on day 25; R0 = 1.2
   smoulders for 226 days. Speed steals reaction time.
3. **Overshoot:** the outbreak does not stop at the herd-immunity
   threshold. At R0 = 2.5, growth *starts* slowing at 60% immune, but
   with 23% of the town simultaneously infectious at that moment,
   momentum carries the final total to 89.4%. The threshold is where the
   curve bends, not where it ends.

### 4.2 Interventions: strength matters, timing matters more

Same disease (R0 = 2.5), four policies:

| Policy | Peak infected | Peak day | Total infected | Days over capacity |
|--------|--------------:|---------:|---------------:|-------------------:|
| No intervention | 23,458 | 45 | 89,356 (89.4%) | 26 |
| Transmission −30% from day 30 | 12,455 | 50 | 72,819 (72.8%) | 20 |
| Transmission −50% from day 30 | **5,744** | 44 | **46,634 (46.6%)** | **0** |
| Transmission −50% from day 60 | 23,458 | 45 | 86,693 (86.7%) | 26 |

- A **50% cut on day 30** reduces the peak by 75% and is the only policy
  that keeps hospital demand (5% of infected) under the 500-bed capacity
  for the entire outbreak. Note the peak barely moves in *time* (day 44
  vs 45) — the intervention mainly makes the wave smaller, not later,
  because it starts close to the peak already.
- A **30% cut** halves the peak but still leaves 20 days over capacity:
  half-measures buy relief, not safety.
- **The identical 50% cut on day 60 does nothing to the peak** — it
  arrives 15 days after the peak has passed. In epidemic control, a
  strong measure applied late is worth less than a moderate measure
  applied early. Exponential growth punishes waiting: every week of
  delay is not a week of extra cases, it is a *multiplier* on all
  future cases.

## 5. Code sample

The core of [`sir_model.py`](sir_model.py) — the whole model is
essentially five lines:

```python
gamma = 1.0 / infectious_days      # recovery rate
beta = r0 * gamma                  # transmission rate

new_infections = beta * s * i / population   # S -> I flow
recoveries = gamma * i                       # I -> R flow
s -= new_infections * dt
i += (new_infections - recoveries) * dt
r += recoveries * dt
```

Everything else in the file is bookkeeping: tracking the peak, counting
days over hospital capacity, and applying the intervention switch.

## 6. Best practices when using compartmental models

- **Report the peak, not just the total.** Hospitals fail on the worst
  day, not on the average day. Two outbreaks with identical totals can
  differ 4× in peak load.
- **Treat R0 as a property of disease *and* behaviour.** β contains
  contact patterns, so R0 in a dense city differs from R0 in a village
  for the same virus.
- **Intervene on the exponential, not on the headline.** By the time
  case counts look alarming, the infections that will fill hospitals in
  two weeks have already happened.
- **Sanity-check against the final-size relation.** For SIR, the final
  attack rate z solves z = 1 − e^(−R0·z). For R0 = 2.5 this gives
  z ≈ 89.3%, matching the simulated 89.4% — a good sign the integrator
  is behaving.

## 7. Limitations

- **Homogeneous mixing:** the model assumes everyone meets everyone else
  equally. Real contact networks have hubs (schools, transit, workplaces)
  that accelerate spread, and clusters that shield.
- **No exposed/latent stage:** real diseases have an incubation period
  (the SEIR extension adds an E compartment), which delays and smooths
  the curve.
- **Permanent immunity, no births/deaths/migration:** fine for one wave,
  wrong for multi-year endemic dynamics (use SIRS/SIS variants there).
- **Deterministic:** with only 10 initial cases, real outbreaks can die
  out by chance; this model always takes off when R0 > 1.
- **One-size hospital rate:** the flat 5% ignores age structure, the lag
  between infection and admission, and length of stay.
- Euler integration with dt = 0.1 day is adequate here (verified against
  the analytic final-size relation) but RK4 is preferable for stiffer
  parameter regimes.

## 8. References

- Kermack, W. O. & McKendrick, A. G. (1927). *A contribution to the
  mathematical theory of epidemics.* Proceedings of the Royal Society A.
- Anderson, R. M. & May, R. M. (1991). *Infectious Diseases of Humans:
  Dynamics and Control.* Oxford University Press.
- Keeling, M. J. & Rohani, P. (2008). *Modeling Infectious Diseases in
  Humans and Animals.* Princeton University Press.
- Bjørnstad, O. N. (2018). *Epidemics: Models and Data using R.* Springer.
