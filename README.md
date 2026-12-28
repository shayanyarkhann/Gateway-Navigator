# Gateway Navigator

**The open flight record of the Gateway orbit.** *In development. The method works, and the full catalogue is next.*

[![tests](https://github.com/shayanyarkhann/Gateway-Navigator/actions/workflows/tests.yml/badge.svg)](https://github.com/shayanyarkhann/Gateway-Navigator/actions/workflows/tests.yml)

NASA chose an unusual orbit around the Moon for its Gateway station: a 9:2 near-rectilinear halo orbit, or NRHO. The station was [paused in March 2026](https://www.planetary.org/articles/ignition-new-nasa-initiatives), but one spacecraft has flown its orbit since November 2022. CAPSTONE's path is public. When its engine fired, and why, is not listed anywhere we could find.

This project recovers the burns from the path and asks one question:

> **Where did the Δv go: staying on the orbit, or staying on schedule?**

## A burn you can find by hand

This is how CAPSTONE's velocity changed in five hours of 21 December 2022, straight from JPL's public record, in m/s:

| Hour (TDB) | Change in vx | Change in vy | Change in vz |
| --- | ---: | ---: | ---: |
| 08:00 to 09:00 | +1.201 | −3.337 | +4.703 |
| 09:00 to 10:00 | +1.265 | −3.357 | +4.748 |
| **10:00 to 11:00** | **+1.442** | **−2.757** | **+4.833** |
| 11:00 to 12:00 | +1.400 | −3.402 | +4.848 |
| 12:00 to 13:00 | +1.472 | −3.426 | +4.902 |

Gravity changes smoothly, so one hour stands out. Subtract the average of the hours before and after it, and 0.63 m/s is left over. The operators' own figure for that burn is 0.634 m/s.

The code does the same for every hour of the mission, with a proper model of gravity and sunlight. There is a [classroom version](docs/WORKSHEET.md) too.

## Status, 29 December 2026

| Part | State |
| --- | --- |
| Method | Works on four real burns. Each comes back within 0.1% of a size the operators published. |
| Rules and predictions | Frozen in [PROTOCOL.md](PROTOCOL.md) before the full record was opened. |
| Full trajectory, burn catalogue and answer | Not here yet. |
| Earlier PID versus LQR comparison | Closed. Both scripts followed a path that was not the true orbit, so please do not quote their results. The code is kept on [`archive-2026`](https://github.com/shayanyarkhann/Gateway-Navigator/tree/archive-2026). |

## Read more

- [The project, step by step](docs/EXPLAINED.md), in plain language
- [Method](docs/METHOD.md), [data](docs/DATA.md) and [validation](docs/VALIDATION.md)
- [Project state](docs/STATE.md) and [how to work on it](docs/HANDOVER.md)

## Run the tests

```bash
git clone https://github.com/shayanyarkhann/Gateway-Navigator
cd Gateway-Navigator
pip install -r requirements.txt
python -m pytest
```

They take about three minutes and need no network. Python 3.11 or newer.

## Who did what

Shayan started this project and directs it. The question above came out of a review of the first version, and he approved it. The code and documents are written by Claude, an AI assistant made by Anthropic, working for him.

The theory and the steering rule belong to the researchers and operators cited in the [method](docs/METHOD.md). The trajectory comes from the CAPSTONE navigation team, through [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/). This project isn't affiliated with NASA, JPL or Advanced Space.

## Licence

[MIT](LICENSE)
