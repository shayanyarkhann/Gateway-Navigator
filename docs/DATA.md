# Data

Where every number comes from, what kind of number it is, and what the columns mean.

## Sources

| Source | What it gives | Where it is here |
| --- | --- | --- |
| [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/), target −1176 | CAPSTONE's position and velocity, one state per hour | `data/raw/` |
| Operators' papers and updates | Nine burn sizes and six running burn counts | `data/published_burns.csv`, `data/published_counts.csv` |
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

So a size in this catalogue can differ from what the engine really delivered. For OMM-22 the difference is 11%.

## Raw files

`data/raw/hourly_YYYYMMDD.txt.gz` is one 30-day reply from Horizons, exactly as received. `data/raw/about.txt.gz` is JPL's description of the target. `data/raw/manifest.json` lists the request, size, date and SHA-256 checksum of each. The code refuses to read a file that no longer matches its checksum.

Request settings: centre `500@301` (the Moon's centre), ICRF axes, kilometres and km/s, no light-time corrections, times in TDB.

`python -m gn verify` asks JPL for everything again and reports any difference.

## Times

JPL's record uses TDB. The catalogue uses UTC. TDB was 69.184 seconds ahead of UTC during the whole mission, give or take 2 milliseconds.

## The catalogue: `data/capstone_burns.csv`

One row for each transfer, insertion and maintenance burn. Blank cells mean "doesn't apply". Directions are along ICRF axes.

| Column | Unit | Meaning |
| --- | --- | --- |
| `name` | | Operators' name. They number burns by orbit and count the skipped ones, so names have gaps. Worked out from the date |
| `kind` | | `transfer`, `insertion` or `maintenance` |
| `time_utc` | | Middle of the burn |
| `dvx_cms`, `dvy_cms`, `dvz_cms` | cm/s | Change in velocity |
| `size_cms` | cm/s | Its size |
| `size_spread_cms` | cm/s | How much the size changes when it is fitted from states further away |
| `direction_spread_deg` | degrees | The same for the direction |
| `paths_miss_m` | m | How closely the two paths cross |
| `join_before_h`, `join_after_h` | hours | Distance to the nearest file join on each side. Negative means before |
| `hours_to_perilune` | hours | Until the next closest approach |
| `true_anomaly_deg` | degrees | Position around the orbit. 0 is closest to the Moon, 180 is farthest |
| `side_deg` | degrees | Angle from the orbit's plane of symmetry |
| `hold_cms`, `timing_cms`, `neither_cms` | cm/s | The split. They add up to `size_cms` |
| `timing_alone_cms` | cm/s | What correcting the arrival time alone would have cost |
| `stability_angle_deg` | degrees | Angle from the cheapest direction for holding the orbit |
| `arrival_shift_min` | min | How far the timing part moved the arrival at the 7th closest approach |
| `speed_change_ms` | m/s | How far the burn moved the speed there, as a straight-line estimate |
| `miss_1_deg` to `miss_10_deg` | degrees | Angle from the predicted plane, for each look-ahead |

## Every event: `data/capstone_events.csv`

Everything the finder flagged, including small events and file joins.

| `kind` | Meaning |
| --- | --- |
| `transfer`, `insertion`, `maintenance` | Also in the catalogue |
| `small` | A clean burn below the limit for its period. Many are probably wheel-unloading firings |
| `join` | Two navigation files meet here |
| `unclear` | A join that may hide a burn |

## Published values used as checks

The `#` lines at the top of each file name the source. The sizes come from Tables 2 and 5 of the operators' [2024 paper](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5873&context=smallsat). The counts come from company updates and from status reports quoted in Proc. SPIE 13546, [doi:10.1117/12.3060896](https://doi.org/10.1117/12.3060896).

## Reuse

The code and the catalogue are under the [MIT licence](../LICENSE). JPL's trajectory is the work of the CAPSTONE navigation team and JPL's Solar System Dynamics group. Please credit them as well.
