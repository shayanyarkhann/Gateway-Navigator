# Data

Where every number comes from, what kind of number it is, and what the columns mean.

## Sources

| Source | What it gives | Where it is here |
| --- | --- | --- |
| [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/), target −1176 | CAPSTONE's position and velocity, one state per hour | `data/raw/` |
| Operators' papers and updates | Twelve burn sizes, six running burn counts, and charts of 137 planned burns | `data/published_burns.csv`, `data/published_extra.csv`, `data/published_counts.csv`, `data/published_charts.csv` |
| JPL's DE421, through the [`de421`](https://pypi.org/project/de421/) package | The Earth, the Sun and the Moon's orientation | Installed with the requirements |
| GRAIL field GL0660B | The Moon's uneven gravity, degrees 2 to 12 | `gn/data/moon_gravity.csv`, copied from [NASA's JEOD](https://github.com/nasa/jeod) |

## What JPL's record is, and isn't

The record is **not tracking data**. It is the navigation team's estimate of the path.

JPL's page for this target says it joins 140 navigation files, numbered od007 to od332, and that the data run through 15 July 2026 with a forecast after that. It also says there will be no further updates, because the mission is complete.

A navigation file usually holds two kinds of path: a reconstruction of the days already tracked, and a forecast of the days ahead. The merged record doesn't say which is which.

| Stretch | What it is | Used here? |
| --- | --- | --- |
| Before 5 July 2022 | Launch, and the first hours after separation | No |
| 5 July 2022 to 15 July 2026 | Navigation estimates, reconstructed and forecast parts mixed | Yes |
| After 15 July 2026 | Pure forecast | No |

This matters for burns. If a file was finished before a burn happened, the burn in it is the **plan**, not what the engine did. The four known burns show both cases:

| Burn | Found here | Operators' plan | Operators' reconstruction | The record holds |
| --- | ---: | ---: | ---: | --- |
| OMM-5 | 63.34 cm/s | 61.92 | 63.37 | the reconstruction |
| OMM-10 | 31.43 cm/s | 31.43 | 32.03 | the plan |
| OMM-13 | 18.68 cm/s | 18.70 | 18.52 | the plan |
| OMM-22 | 6.36 cm/s | 6.36 | 7.19 | the plan |

So the size in the record can differ from what the engine really delivered. For OMM-22 the difference is 11%.

**Some planned burns never happened at all.** Eight maintenance burns in the record are missing from the file that follows, and the spacecraft carries on as if the engine had stayed off. Until that file starts, two to three days later, the public path is wrong by up to 25 to 186 km. If you use CAPSTONE's trajectory for anything precise, avoid these stretches:

| Burn | Planned time (UTC) | The path is wrong until about | Error by then |
| --- | --- | --- | ---: |
| OMM-19 | 2023-03-23 09:55 | 2023-03-26 00:00 | 25 km |
| OMM-25 | 2023-05-01 14:40 | 2023-05-04 15:00 | 47 km |
| OMM-69 | 2024-02-14 19:05 | 2024-02-17 00:00 | 51 km |
| OMM-70 | 2024-02-20 21:31 | 2024-02-24 00:00 | 186 km |
| OMM-80 | 2024-04-26 11:30 | 2024-04-29 00:00 | 67 km |
| OMM-85 | 2024-05-29 14:30 | 2024-05-31 16:00 | 56 km |
| OMM-138 | 2025-05-12 01:00 | 2025-05-15 00:00 | 86 km |
| OMM-156 | 2025-09-06 11:40 | 2025-09-09 09:00 | 38 km |

The same goes for OMM-81 and OMM-82 in May 2024, which were cut short, and for 1 to 5 August 2024. A real burn, OMM-95, is missing from the record there. The list has it on 1 August at 14:43 UTC, where the two navigation files cross. The operators' chart puts it on 2 August at about 16:10 UTC, and they should know. In July 2022 it happened with a planned correction burn on the way to the Moon.

## Raw files

`data/raw/hourly_YYYYMMDD.txt.gz` is one 30-day reply from Horizons, exactly as received. `data/raw/about.txt.gz` is JPL's description of the target. `data/raw/manifest.json` lists the request, size, date and SHA-256 checksum of each. The code refuses to read a file that no longer matches its checksum.

Request settings: centre `500@301` (the Moon's centre), ICRF axes, kilometres and km/s, no light-time corrections, times in TDB.

`python -m gn verify` asks JPL for everything again and reports any difference.

## Times

JPL's record uses TDB. The catalogue uses UTC. TDB was 69.184 seconds ahead of UTC during the whole mission, give or take 2 milliseconds.

## The catalogue: `data/capstone_burns.csv`

One row for each transfer, insertion and maintenance burn, including those that never happened. Blank cells mean "doesn't apply". Directions are along ICRF axes.

**For most uses, take the rows where `status` isn't `never flown`, and use `flown_cms` with the `flown_dv` columns.**

| Column | Unit | Meaning |
| --- | --- | --- |
| `name` | | Operators' name. They number burns by orbit and count the skipped ones, so names have gaps. Worked out from the date |
| `kind` | | `transfer`, `insertion` or `maintenance` |
| `status` | | `flown`, `cut short` or `never flown`, judged from the next navigation file |
| `in_record` | | `no` for a burn that JPL's record leaves out |
| `time_utc` | | Middle of the burn |
| `size_cms` | cm/s | Size in JPL's record. May be only a plan |
| `flown_cms` | cm/s | Best estimate of what the engine did |
| `flown_from` | | Where that estimate comes from: `record`, `next file` or `between files` |
| `dvx_cms`, `dvy_cms`, `dvz_cms` | cm/s | Change in velocity in JPL's record |
| `flown_dvx_cms`, `flown_dvy_cms`, `flown_dvz_cms` | cm/s | Best estimate of the real change |
| `size_spread_cms` | cm/s | How much the size changes when it is fitted from states further away |
| `direction_spread_deg` | degrees | The same for the direction |
| `paths_miss_m` | m | How closely the two paths cross |
| `join_before_h`, `join_after_h` | hours | Distance to the nearest file join on each side. Negative means before |
| `next_file_cms`, `next_file_turn_deg` | cm/s, degrees | The burn according to the next navigation file, and how far its direction differs |
| `next_file_blur_cms` | cm/s | Uncertainty of that, from the two files disagreeing about the position |
| `next_file_after_h` | hours | How long after the burn that file starts |
| `miss_with_burn_km`, `miss_without_burn_km` | km | How far the path with and without the burn ends up from the start of that file |
| `hours_to_perilune` | hours | Until the next closest approach |
| `true_anomaly_deg` | degrees | Position around the orbit. 0 is closest to the Moon, 180 is farthest |
| `rotating_anomaly_deg` | degrees | The same just before the burn, seen in the frame that turns with the Earth and Moon. This is the angle the operators use |
| `side_deg` | degrees | Angle from the orbit's plane of symmetry |
| `hold_cms`, `timing_cms`, `neither_cms` | cm/s | The split of the recorded burn. They add up to `size_cms` |
| `timing_alone_cms` | cm/s | What correcting the arrival time alone would have cost |
| `flown_hold_cms`, `flown_timing_cms`, `flown_neither_cms`, `flown_timing_alone_cms` | cm/s | The same for what was really flown |
| `stability_angle_deg` | degrees | Angle from the cheapest direction for holding the orbit |
| `arrival_shift_min` | min | How far the timing part moved the arrival at the 7th closest approach |
| `speed_change_ms` | m/s | How far the burn moved the speed there, as a straight-line estimate |
| `miss_1_deg` to `miss_10_deg` | degrees | Angle from the predicted plane, for each look-ahead |
| `found_by` | | `rule`, `second look` (three burns the frozen rule called unclear) or `between files` |
| `note` | | Anything unusual |

## Every event: `data/capstone_events.csv`

Everything the finder flagged, including small events and file joins.

| `kind` | Meaning |
| --- | --- |
| `transfer`, `insertion`, `maintenance` | Also in the catalogue |
| `small` | A clean burn below the limit for its period. Many are probably wheel-unloading firings |
| `join` | Two navigation files meet here |
| `unclear` | A join that may hide a burn |
| `left out` | A burn that the record doesn't show, found where two files disagree |

## The burns that never happened: `data/cancelled_burns.csv`

One row for each cancelled maintenance burn, next to the burn one orbit later. `hold_cms` and `hold_one_lap_later_cms` are what holding the orbit alone would have cost at each time, for the same target. `grew` is their ratio, and `expected` is what the steering calculation predicts. `grew` is blank when the first number is below 5 cm/s.

## Results

| File | What it holds |
| --- | --- |
| `results/summary.json` | The protocol exactly as frozen |
| `results/flight_record.json` | The picture after taking out burns that never happened |
| `results/other_ways.json` | The share, added up with other choices |
| `results/exploratory.json` | The protocol's open questions |
| `results/simulation.json` | The planted-burn check |
| `results/split_check.json` | The flown check of the split |
| `results/operators_charts.json` | This list against the operators' charts, burn by burn |

## Published values used as checks

The `#` lines at the top of each file name the source. `published_extra.csv` holds three sizes that were added after the record was opened. The sizes come from Tables 2 and 5 of the operators' [2024 paper](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5873&context=smallsat). The counts come from company updates and from status reports quoted in Proc. SPIE 13546, [doi:10.1117/12.3060896](https://doi.org/10.1117/12.3060896).

`published_charts.csv` holds what we measured in Figures 9 and 11 to 14 of the operators' [2025 paper](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat). [VALIDATION.md](VALIDATION.md#10-the-operators-own-charts) says how, and how accurate that is.

## Reuse

The code and the catalogue are under the [MIT licence](../LICENSE). JPL's trajectory is the work of the CAPSTONE navigation team and JPL's Solar System Dynamics group. Please credit them as well.
