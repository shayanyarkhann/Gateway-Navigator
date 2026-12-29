# Gateway Navigator

**The open flight record of the Gateway orbit.**

[![tests](https://github.com/shayanyarkhann/Gateway-Navigator/actions/workflows/tests.yml/badge.svg)](https://github.com/shayanyarkhann/Gateway-Navigator/actions/workflows/tests.yml)

NASA chose an unusual orbit around the Moon for its Gateway station: a 9:2 near-rectilinear halo orbit, or NRHO. The station was [paused in March 2026](https://www.planetary.org/articles/ignition-new-nasa-initiatives), but one spacecraft, CAPSTONE, has flown its orbit since November 2022. JPL publishes CAPSTONE's path, but not when its engine fired. The operators' papers have charts and averages. A search found no public list with dates, sizes and directions.

This project recovers the burns from the path and asks one question:

> **Where did the Δv go: staying on the orbit, or staying on schedule?**

## What it found

**Holding the orbit alone would have taken 13.0 of the 17.9 m/s that CAPSTONE spent on maintenance, or 72%.** Nearly all the rest went into arriving on time. The two goals need almost the same push, though. If the schedule is charged first, only 21% is left for the orbit. The [report](docs/REPORT.md#7-the-bill) explains why the orbit comes first.

![Every flown burn, split into the cost of holding the orbit and the cost of arriving on time](docs/figures/fuel_split.png)

**Eight burns in the public record never happened.** They are plans that stayed in the file, and they make the public path wrong by 25 to 186 km for days at a time. One real burn, in early August 2024, is missing from the record. After this list was public, we checked it against a chart in the operators' own [2025 paper](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat). The two agree on all 135 planned burns that the chart shows. Two of the eight came after it ends.

![One column per planned burn. The public record differs from the operators' chart in seven places, this list in none](docs/figures/operators_marks.png)

**The burns follow the operators' published steering rule to 0.4°.** That is the median for 43 burns the method had never seen. In mid-2025 the target moves from 6.5 orbits ahead to 2.5, and in 2026 it moves back.

![Median angle between the burns and the plane each look-ahead predicts](docs/figures/look_ahead.png)

## The list

[`data/capstone_burns.csv`](data/capstone_burns.csv) has every transfer, insertion and maintenance burn from July 2022 to July 2026: 71 flown maintenance burns, the eight that never happened, and nine burns from before that phase. Each row has a time, a direction, a size, an uncertainty and what the burn was for. [DATA.md](docs/DATA.md) explains the columns.

```python
import csv
burns=[b for b in csv.DictReader(open('data/capstone_burns.csv')) if b['status']!='never flown']
for b in burns[-5:]: print(b['name'],b['time_utc'],b['flown_cms'],'cm/s')
```

## How far to trust it

- The rules and two predictions were [frozen in public](PROTOCOL.md) before the full record was opened. Both predictions passed.
- Three of the other checks failed. The [report](docs/REPORT.md#4-what-was-fixed-in-advance-and-how-it-came-out) says why. One of those failures led to the burns that never happened.
- The operators' charts mark 41 burns as executed, and this list has the same 41. The times agree to a few minutes, except for one: OMM-95, the burn missing from the record, is a day too early here.
- For 42 burns, the sizes differ from the operators' by 2.3% in the median. Five are more than 10% off, and the worst is 28% off.
- The charts end in mid-2025. After that, the list rests on its own checks.

It can't tell you how much fuel was used, and the operators haven't reviewed it. Corrections are very welcome: [how to send one](CONTRIBUTING.md).

## Find a burn by hand

This is how CAPSTONE's velocity changed in five hours of 21 December 2022, straight from JPL's record, in m/s:

| Hour (TDB) | Change in vx | Change in vy | Change in vz |
| --- | ---: | ---: | ---: |
| 08:00 to 09:00 | +1.201 | −3.337 | +4.703 |
| 09:00 to 10:00 | +1.265 | −3.357 | +4.748 |
| **10:00 to 11:00** | **+1.442** | **−2.757** | **+4.833** |
| 11:00 to 12:00 | +1.400 | −3.402 | +4.848 |
| 12:00 to 13:00 | +1.472 | −3.426 | +4.902 |

Gravity changes smoothly, so one hour stands out. Subtract the average of the hours before and after it, and 0.63 m/s is left over. The operators' own figure for that burn is 0.634 m/s. There is a [classroom version](docs/WORKSHEET.md) with the full table.

## Run it

Python 3.11 or newer. No network needed, because the raw record is included.

```bash
git clone https://github.com/shayanyarkhann/Gateway-Navigator
cd Gateway-Navigator
pip install -r requirements.txt
python examples/did_it_happen.py   # a second or two: did these burns happen? Add "all" to check every one
python -m gn rebuild               # about eight minutes: everything from the raw record
python -m pytest                   # about three minutes
```

## Read more

| | |
| --- | --- |
| [Report](docs/REPORT.md) | The question, the results, the failed checks and the limits |
| [Step by step](docs/EXPLAINED.md) | The same story in plain language, with hard questions answered |
| [Method](docs/METHOD.md), [data](docs/DATA.md), [validation](docs/VALIDATION.md) | The details |
| [Protocol](PROTOCOL.md) | What was fixed before the record was opened, and what changed after |
| [Project state](docs/STATE.md), [handover](docs/HANDOVER.md) | Where things stand and how to work on them |

## Who did what

Shayan started this project and directs it. The question above came out of a review of the first version, and he decided and approved it.
Project lead and research: Shayan yar khan.
Software development: Shayan yar khan,with AI-assisted implementation and debugging using claude.

The theory and the steering rule belong to the researchers and operators cited in the [report](docs/REPORT.md#references). The trajectory comes from the CAPSTONE navigation team, through [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/). This project isn't affiliated with NASA, JPL or Advanced Space.

An earlier version compared two controllers, PID and LQR. Both followed a path that was not the true orbit, so please don't quote those results. The code is kept on the branch [`archive-2026`](https://github.com/shayanyarkhann/Gateway-Navigator/tree/archive-2026).

Code and catalogue: [MIT](LICENSE). To cite, see [CITATION.cff](CITATION.cff).
