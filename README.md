# Gateway Navigator

**The open flight record of the Gateway orbit.** *In development.*

NASA chose an unusual orbit around the Moon for its planned Gateway station: a 9:2 near-rectilinear halo orbit, or NRHO. One spacecraft, CAPSTONE, has flown that orbit since November 2022. JPL publishes CAPSTONE's path, but not a list of its engine burns.

This project recovers the burns from the public path and asks one question:

> **Where did the Δv go: staying on the orbit, or staying on schedule?**

## Status, 29 December 2026

| Part | State |
| --- | --- |
| Model of the ideal orbit | Works. The orbit closes to 0.18 mm after 6.56 days, and its growth factors match published values to four figures. |
| Recovering burns from flight data | A feasibility test recovered the four burns whose sizes the operators have published. The real code is being written. |
| Full burn catalogue and answer | Not here yet. |
| Earlier PID versus LQR comparison | Closed. Both scripts followed a path that was not the true orbit, so please do not quote their results. |

## Run the tests

```bash
git clone https://github.com/shayanyarkhann/Gateway-Navigator
cd Gateway-Navigator
pip install -r requirements.txt
pytest
```

Tested on Python 3.13.

## Where the earlier work is

The controllers, Kalman filter and simulation campaign from June and July 2026 are kept, unchanged, on the [`archive-2026`](https://github.com/shayanyarkhann/Gateway-Navigator/tree/archive-2026) branch and at the tag `v1.0-core`.

## Who did what

Shayan directs the project. The code is written with substantial help from Claude, an AI assistant made by Anthropic. The flight-record code is being written by Claude under his direction.

## Licence

[MIT](LICENSE)
