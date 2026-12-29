# Method

How a public trajectory becomes a list of engine burns, and how each burn is split into a cost for the orbit and a cost for the schedule. The limits in sections 1 to 6 were fixed in [PROTOCOL.md](../PROTOCOL.md) before the full record was opened. Section 7 was added afterwards. The results are in [REPORT.md](REPORT.md). [EXPLAINED.md](EXPLAINED.md) tells the same story without equations.

## 1. The path with the engine off

Positions **r** and velocities **v** are measured from the Moon's centre along ICRF axes. With the engine off, the acceleration is

```math
\ddot{\mathbf r}=-\frac{\mu_M}{r^3}\,\mathbf r+\sum_{b\in\{E,S\}}\mu_b\left(\frac{\mathbf r_b-\mathbf r}{|\mathbf r_b-\mathbf r|^3}-\frac{\mathbf r_b}{|\mathbf r_b|^3}\right)+\mathbf R^{T}\mathbf a_{\rm field}(\mathbf R\,\mathbf r)+p\left(\frac{1\ {\rm AU}}{|\mathbf r-\mathbf r_S|}\right)^{2}\frac{\mathbf r-\mathbf r_S}{|\mathbf r-\mathbf r_S|}
```

| Term | Meaning | Source |
| --- | --- | --- |
| First | The Moon as a point | μ from DE440 |
| Second | The Earth and the Sun. The Moon falls towards them too, so only the difference counts | Positions from DE421, μ from DE440 |
| Third | The Moon's uneven gravity, in axes that turn with its surface | GRAIL field GL0660B, turning angles from DE421 |
| Fourth | Sunlight pushing the spacecraft away from the Sun | *p* is fitted to the record |

The gravity field is used to degree 12 within 6,000 km of the Moon's centre, 6 within 14,000 km and 3 beyond that. Other planets, the Earth's bulge, tides in the Moon and relativity are left out. In quiet hours the whole model leaves about 0.0015 cm/s and 0.03 m unexplained, so nothing that was left out matters at the level of a burn.

## 2. What the model can't explain

Each hourly state is coasted for one hour and compared with the next one. The difference has a position part and a velocity part.

The strength of sunlight, *p*, is found first. Each hour gives one estimate, and a running 7-day median of those estimates is used. A median ignores the few hours that contain burns.

An hour is flagged when more than 0.10 cm/s or 5 m is left over.

## 3. Measuring a burn

Take the last quiet state before a flagged hour and fly it forward. Take the first quiet state after it and fly it backward. The two paths cross at the burn:

```math
t_b=\arg\min_t|\mathbf r_{\rm after}(t)-\mathbf r_{\rm before}(t)|,\qquad \Delta\mathbf v=\mathbf v_{\rm after}(t_b)-\mathbf v_{\rm before}(t_b)
```

A steady burn that lasts several minutes still gives a clean crossing, at its midpoint. That is why the times in the catalogue are midpoints, not ignition times.

## 4. Burn or file join

JPL's record is 140 navigation files placed end to end, and neighbouring files disagree slightly. At a join the position itself jumps, which no engine can do.

- If the two paths pass within 2 m, or within 0.2% of the distance the burn could have moved the spacecraft, the event is a **burn**.
- Otherwise it is a **join**.
- A join with at least 4 cm/s of velocity change, and more than 5 times what its position jump explains, is **unclear**. Three of these turned out to be burns, see section 7. When two orbit estimates disagree by a distance *d* at radius *r*, their speeds usually disagree by about $d\sqrt{\mu_M/r^3}$. Much more than that suggests a hidden burn.

Neighbouring flagged hours are first tried as one event. If that doesn't give a clean crossing, each hour is examined alone.

## 5. What each burn was aiming at

The operators [describe their rule](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat): find the smallest burn that corrects two numbers at a closest approach 6.5 orbits later. The first is the speed along the Earth–Moon line, $s$. The second is the time of arrival, $\tau$. Counted from the burn, that is the 7th closest approach. NASA's autoNGC experiment used [the same two targets and the same distance](https://ntrs.nasa.gov/api/citations/20260007794/downloads/AutoOnbrdNavAndMssnPlanNRHO_grphc_artst.pdf) when it planned burns aboard CAPSTONE in March 2026.

For each burn, the path after it is flown ahead seven times: once as it is, and six times with a nudge of 2×10⁻⁸ km/s along and against each axis. The differences give two gradients,

```math
\mathbf g_s=\frac{\partial s}{\partial\mathbf v},\qquad \mathbf g_\tau=\frac{\partial\tau}{\partial\mathbf v}
```

The smallest burn that reaches given values of $s$ and $\tau$ satisfies

```math
\Delta\mathbf v=\lambda_1\,\mathbf g_s+\lambda_2\,\mathbf g_\tau
```

so it lies in the plane of the two gradients. This holds even when effects don't grow in a straight line, because the gradients are taken on the path that actually results. It also holds when the operators only steer to within a tolerance. A target that is already met simply drops out.

The angle between a burn and this plane is the test of the rule. It is worked out for each of the next 10 closest approaches, so the data can say which one fits best. Random directions would miss a plane by 30° in the median.

## 6. Splitting the cost

Let $\hat{\mathbf g}$ be a gradient scaled to length one, and $\Delta\mathbf v_\parallel$ the part of the burn inside the plane.

| Number | Formula | Meaning |
| --- | --- | --- |
| hold | $\lvert\Delta\mathbf v\cdot\hat{\mathbf g}_s\rvert$ | What correcting the speed alone would have cost |
| timing | $\lvert\Delta\mathbf v_\parallel\rvert-{\rm hold}$ | What steering the arrival time added |
| neither | $\lvert\Delta\mathbf v\rvert-\lvert\Delta\mathbf v_\parallel\rvert$ | What helped with neither |
| timing alone | $\lvert\Delta\mathbf v\cdot\hat{\mathbf g}_\tau\rvert$ | What correcting the arrival time alone would have cost |

The first three add up to the size of the burn. The fourth is a separate view of the same burn.

**Read this before quoting the split.** The two gradients are only about 10° apart, because the same growing error drives both. One push often serves both goals, so the two *alone* costs can add up to more than the burn itself. The split charges the orbit first for a reason. As the look-ahead grows, $\mathbf g_s$ settles on the direction that controls the orbit's own instability, and that has to be cancelled whether or not there is a schedule. The report gives the sum both ways round.

*hold* is a straight-line estimate. `python -m gn alone` checks it by finding the smallest speed-only burn on the real, curved problem. For the five largest burns the two agree within 0.7%.

## 7. Planned or flown?

The last part of every navigation file is a forecast, so a burn in it may be only a plan. The next file was made with later tracking. Three comparisons use that.

**What did the engine really do?** Take the first state of the next file, fly it backward to the burn, and undo any small events on the way. The velocity there, minus the velocity of the path before the burn, is what the engine did. The two paths are a distance *g* apart at that moment, because the files disagree about the position. A gap like that usually comes with a velocity error of about $g\sqrt{\mu_M/r^3}$, which the catalogue calls the *blur*.

**Did it happen at all?** Fly forward to the start of the next file twice, once with the burn as recorded and once without it, and see which one arrives closer.

**Is a burn missing?** Fly each new file backward over the old path. If the two cross far from any listed burn, with a clear change of speed, the engine fired there and the record doesn't show it.

The limits for calling a burn *never flown*, *cut short* or *left out* are in section 11 of the protocol. `examples/did_it_happen.py` repeats the second comparison with nothing but SciPy and point-mass gravity.

The third comparison gives the size of a missing burn well, but not its time. If the older file's forecast is off by a distance $d$, the crossing moves by about $d/\Delta v$. For OMM-95, 15 km and 16 cm/s make 26 hours, about as far as our time is from the operators'.

## 8. Uncertainty

- **Fit.** Each burn is measured again from states 2, 5 and 9 hours further out. Half the range of the sizes is `size_spread_cms`, and the largest change in direction is `direction_spread_deg`.
- **Plan or outcome.** This is the larger part. The next file corrects it for 51 of the 71 flown burns, with a blur of less than 10% of the burn. One comes from between two files. For the other 19 the recorded size is kept, and the operators' own average difference between plan and outcome is 13%.
- **The share.** The 95% range comes from drawing the burns again 10,000 times with repeats. It shows how much the answer depends on which burns happened to occur. It doesn't cover a different way of splitting them, which matters more.

## 9. Numerical accuracy

| Part | How | Agreement |
| --- | --- | --- |
| Single flights | SciPy's DOP853, relative tolerance 10⁻¹¹ | Reference |
| Many flights at once | The same formula with 30, 10, 4 or 2 fixed steps per hour, by distance | Within 3 mm and 0.0002 cm/s per hour |
| Moon's gravity field | Montenbruck and Gill's recursion | Within 5 parts in 10¹⁰ of a separate formula |
| Steering gradients | Nudged flights side by side | Within 1% of a separate nudged flight |

All seven nudged versions take identical steps. Otherwise step-size noise would hide the tiny differences between them.

## 10. Why burns point where they do

`gn/ideal.py` holds the textbook version of this orbit, with the Earth and Moon on circles and nothing else pulling. There, one kind of error grows by a factor of 2.19 every orbit and another shrinks by the same factor.

The cheapest direction for cancelling the growing error at any point is the direction in which the shrinking error displaces position at that point. This follows from the symplectic structure of the equations, and the tests confirm it numerically. It also explains a pattern in the real burns. The operators burn near the same point of every orbit, so the *hold* direction hardly moves: in the frame that turns with the Moon, it stays within about 6° across the four known burns. The burns themselves point up to 80° apart.

## 11. Choices that could have gone another way

| Choice | Alternative | Effect on the orbit's share |
| --- | --- | --- |
| Charge the orbit first | Charge the schedule first | Large: 72% becomes 21% |
| Count only burns that were flown | Every burn in the record | 72% becomes 70% |
| Use the best estimate of each size | Use the recorded sizes | Under half a point |
| Judge every burn at the 7th closest approach | Judge each at the look-ahead it fits | About a tenth of a point |
| Count burns of 4 cm/s or more | A lower limit | Would mix in wheel-unloading firings of about 1 cm/s |
| One state per hour | Every six hours | Hardly any: OMM-5 changes from 63.37 to 63.34 cm/s |

## References

1. JPL Horizons, target −1176. [ssd.jpl.nasa.gov/horizons](https://ssd.jpl.nasa.gov/horizons/)
2. Folkner, Williams and Boggs (2009). *The Planetary and Lunar Ephemeris DE 421.* IPN Progress Report 42-178.
3. Park, Folkner, Williams and Boggs (2021). *The JPL Planetary and Lunar Ephemerides DE440 and DE441.* [doi:10.3847/1538-3881/abd414](https://doi.org/10.3847/1538-3881/abd414)
4. Konopliv and others (2013). *The JPL lunar gravity field to spherical harmonic degree 660 from the GRAIL Primary Mission.* [doi:10.1002/jgre.20097](https://doi.org/10.1002/jgre.20097)
5. Montenbruck and Gill (2000). *Satellite Orbits*, section 3.2. Springer.
6. Forsman and others (2025). The operators' account of their rule and results. [SmallSat 2025](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat)
7. *Operating in a Unique Three Body Orbit With a Stuck Thruster.* [SmallSat 2024](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5873&context=smallsat)
8. *CAPSTONE: A Summary of a Highly Successful Mission.* [SmallSat 2023](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5595&context=smallsat)
9. Davis and others (2022). Station-keeping and phase control for this kind of orbit. [NASA NTRS 20220010495](https://ntrs.nasa.gov/api/citations/20220010495/downloads/AAS_Charlotte_DavSchWilSprMigHow.pdf)
