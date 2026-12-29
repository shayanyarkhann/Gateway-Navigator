# What CAPSTONE's burns were for

*The open flight record of the Gateway orbit. Report for release candidate 2.0.0, 29 December 2026.*

## In short

CAPSTONE is the only spacecraft that has flown the orbit NASA chose for its Gateway station. JPL publishes its path, but not when its engine fired. The operators' papers have charts and averages, and a search found no public list with dates, sizes and directions. This project recovered the burns from the path and asked: where did the Δv go, staying on the orbit or staying on schedule?

1. **The bill.** Holding the orbit alone would have taken 12.97 of the 17.91 m/s that CAPSTONE spent on maintenance, or 72% (95% range 64% to 80%). Nearly all the rest went into arriving on time. The two goals need almost the same push, though, so the split depends on which is charged first. Charge the schedule first, and only 21% is left for the orbit.
2. **Eight burns never happened.** They are plans that stayed in the public record. Until the next navigation file takes over, the public path is wrong by 25 to 186 km. The operators' own chart covers six of the eight, and marks all six as cancelled.
3. **One burn is missing.** The spacecraft fired its engine in early August 2024, and the record doesn't show it. The operators' chart does.
4. **The operators' steering rule holds.** For 43 burns the method had never seen, the direction agrees with the published rule to 0.42° in the median. Random directions would miss by 30°.
5. **The plan changed in mid-2025.** From late June to December, the burns aim 2.5 orbits ahead instead of 6.5. The operators had announced such a test.
6. **Waiting is expensive.** When a burn didn't happen, holding the orbit cost 2.0 times as much one orbit later. The steering calculation expects 2.1.

Point 4 was predicted before the record was opened. The way to measure point 1 and the search for a change of plan in point 5 were fixed then too. The rest came out of the data, partly because a check failed. Section 4 lists every check, including the failures.

## 1. The question

Gateway's orbit, a 9:2 near-rectilinear halo orbit, is slightly unstable. Small errors roughly double on every lap of six and a half days, so a spacecraft has to correct them. It also has to keep a timetable, because arriving at the right moments is what keeps it out of the Earth's shadow.

CAPSTONE's operators have [described](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat) a rule that serves both goals at once: find the smallest burn that corrects the speed and the arrival time at a closest approach 6.5 orbits later. How much of the effort each goal takes hasn't been published. It matters for any later mission in this orbit, because the timetable is partly a choice.

## 2. The data

The input is JPL's record of CAPSTONE's position and velocity, one state per hour from 5 July 2022 to 15 July 2026: 35,305 states with no gaps. It is the navigation team's estimate, joined from 140 files, and each file mixes reconstruction and forecast. [DATA.md](DATA.md) has the details.

## 3. The method

The code coasts every state forward for one hour under gravity and sunlight. Where the next state doesn't fit, something else pushed. Flying the path before that moment forward and the path after it backward shows where the two cross, which gives the time and size of the burn. For each burn, small nudges show which push best corrects the speed and which best corrects the arrival time at a later closest approach. The operators' rule says the burn must lie in the plane of those two directions. [METHOD.md](METHOD.md) has the equations.

## 4. What was fixed in advance, and how it came out

The rules, limits and predictions were [frozen in public](../PROTOCOL.md) before the full record was downloaded. Four burns had already been used to build the method, so they don't count in the tests.

| Fixed in advance | Result | |
| --- | --- | --- |
| The rule: median miss below 5°, and smaller than the angle from the orbit's plane of symmetry | 0.42°, against 12.1° | Passed |
| The distance: the 7th or 8th closest approach fits better than any of the first five | 0.42° at the 7th. The best of the first five has 3.6° | Passed |
| The share, over every burn in the record | 70%, range 62% to 78%. With the schedule first, 24% | Measured |
| Nine published burn sizes within 3% | Eight of nine | **Failed** |
| Six published burn counts within one burn | Two of six | **Failed** |
| Planted burns found and measured | 121 of 124, sizes within 0.5% | Passed |
| No false burns in 100 quiet days | None | Passed |
| The split, checked by flying the five largest burns | Within 0.7% | Passed |
| Burn 184 within 12 hours of 10 March 2026, 02:00 UTC | 23 hours early | **Failed** |
| The next file agrees with three known reconstructions | All three | Passed |
| A change of plan after July 2025 | Found | |

**Why three checks failed.**

- *Size.* The lunar insertion burn is 17.37 m/s in the record. The operators planned 17.94 and reconstructed 18.07. The record seems to hold an early version: the next file, which starts 12 hours later, points to 17.85 m/s, though with an uncertainty of 1.6.
- *Counts.* The record contains burns that were never flown. Section 5 deals with them. Without them, five of the six counts match exactly.
- *Burn 184.* The limit was too tight. Over 179 orbits, the time of a burn drifts by many hours. Counting orbits still gives the right name.

## 5. The burns

The record contains 78 maintenance burns. Eight were never flown and one real burn is missing from it, so **71 were flown**. The last of them, on 12 July 2026, takes the spacecraft out of the orbit. The other 70 kept it there.

### The operators' own charts agree

The operators' [2025 paper](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat) has a chart that marks each planned burn as executed or cancelled, and more charts with the planned size, the error and the uncertainty of each executed burn. We had read the text of that paper early on, but not the charts. We measured them on 29 December 2026, after this list was public, and changed nothing in it to fit them. So this is the fairest test the list has had.

![One column per planned burn. The public record differs from the operators' chart in seven places, this list in none](figures/operators_marks.png)

- **Which burns happened.** The chart shows 135 planned burns, up to OMM-137. It marks 41 as executed, and this list has the same 41. Six of the eight cancelled burns are on it, all marked as cancelled. OMM-95, the burn that the record lacks, is marked as executed. OMM-138 and OMM-156 came after the chart ends.
- **When they happened.** The chart shows where on the orbit each burn was. For 46 burns that fits our times to 3 minutes in the median and 24 at worst. The exception is OMM-95, which is discussed below.
- **How big they were.** Sizes can be compared for 42 burns. They differ by 2.3% in the median, and 37 are within 10%. The totals are 10.39 m/s here and 10.31 m/s in the operators' numbers. Over the same stretch, JPL's record as it stands adds up to 13.10 m/s.
- **How honest the uncertainties are.** Of 31 sizes that were corrected from the next file, 26 are within twice their stated uncertainty.

![The size of each burn in JPL's record and in this list, against the operators' own value](figures/operators_sizes.png)

The charts also show where the list is weak. OMM-81, which was cut short, is 28% too small here. OMM-62 is 24% too large, because the next file was too blurred to correct it and the plan was kept. Directions agree less well than sizes. For 19 burns, the angle between plan and outcome can be compared. It differs by 2.2° in the median, but for OMM-49, OMM-114 and OMM-130 the chart shows 12° to 14° more than the next file does. We don't know why.

They confirm one more thing: the record often holds plans. Of the 41 burns in it that can be checked, 22 have the planned size, 15 the size worked out afterwards, and four neither.

### Twelve sizes the operators printed

![Twelve recovered burn sizes against the values the operators published](figures/published_sizes.png)

Eleven of twelve published sizes are matched to within 1% by either the plan or the reconstruction. Three of the twelve were added after the record was opened: TCM-1a, TCM-1c and TCM-2 come within 0.05% of the reconstruction.

### Eight burns never happened

![How far the path with and without each burn ends up from the start of the next navigation file](figures/never_flown.png)

A burn in a navigation file can be a plan. The next file, made with later tracking, shows whether it happened. For eight burns, the path *without* the burn reaches the start of the next file to within 0.5 to 7.5 km, and the path *with* it misses by 25 to 186 km. The engine stayed off.

The operators' chart is the strongest support for this. Several other things agree:

- **NASA said so, for a burn on the way to the Moon.** The record also shows a burn on 9 July 2022 that fails the same test. NASA's [blog](https://blogs.nasa.gov/artemis/tag/capstone/page/2) from that week says the team was standing down from the maneuver scheduled for that day.
- **The operators' counts.** With the cancelled burns taken out, the list agrees exactly with five of six published counts: 3, 6, 7, 11 and 21. By 17 April 2023 it holds 6 burns and 1.78 m/s. The operators [reported](https://advancedspace.com/?p=1933) six burns and about 1.8 m/s.
- **The first-year total.** A [news report](https://www.exterrajsc.com/p/capstone-spacecraft-marks-one-year) based on company releases gives 25 maneuvers and over 98 m/s by November 2023. The operators' sizes for the nine planned burns before maintenance began, with TCM-2 counted as two, add up to 94.3 m/s. The first year in this list has 16 flown burns and 4.15 m/s. Together that is 25 burns and 98.5 m/s.
- **The burns that were cut short.** The same test marks exactly two burns as cut short: OMM-81 at 12% of its plan and OMM-82 at 58%. The operators name both as cut off by the spacecraft's fault detection.
- **The next orbit.** For every cancelled burn, the record has a new one planned one orbit later.
- **Independent code.** A [short script](../examples/did_it_happen.py) that shares no code with this project, and knows only simple gravity, ran the first test on the 80 burns that have a later file. It gives a clear answer for 73 of them, and agrees with this list every time, including all the cancelled burns. The two burns that were cut short fit neither answer, and five were too close for such a rough model.

The sixth count doesn't fit. In May 2024 the operators [wrote](https://advancedspace.com/?p=2669) of 83 orbits and 25 maneuvers. Eighty-three orbits points to the middle of that month, when this list has 26 or 27. Two of those had just been cut short, so they may not have been counted. The text doesn't say. The operators' later chart marks 26 burns as executed up to OMM-82 and 27 up to OMM-83, the same as this list.

![Number of flown burns over time against the operators' counts](figures/burn_counts.png)

This isn't a mistake by JPL. Its page says that the record contains predictions. But anyone who uses this trajectory should know where it is wrong. [DATA.md](DATA.md) lists the dates.

### One burn is missing

Searching every pair of neighbouring files for disagreements that a single push would explain gives one clear case: burn 95 by the operators' numbering, with a speed change of 16.0 cm/s. It points within 6° of the direction that holds the orbit most cheaply. A random push would do that about once in 200 tries. The operators' chart marks this burn as executed, at 15.4 cm/s.

**We got its time wrong, though.** The two paths cross on 1 August 2024 at about 14:40 UTC, and that's the time in the list. The chart puts the burn 25 hours later, on 2 August at about 16:10 UTC, and the operators know best when they fired their engine. A crossing is only as good as the older file's forecast. That forecast was ten days old, and must have been about 15 km off by then. The list keeps the time that follows from the record, with a note.

### Plan and outcome

For 33 well-measured burns up to mid-2025, the outcome differs from the record by 4.0 cm/s, 8% and 3.0° on average. The operators give 4.6 cm/s, 13% and 6.1° for their own set, which includes small burns that can't be measured well here. Four burns between October 2023 and February 2024 came out 15% to 22% too weak. The operators say that burns in this period were often ended by a time limit.

### Odd entries

Five burns between November 2025 and June 2026 fit no look-ahead well: OMM-165, OMM-167, a second burn on lap 193, and two burns 69 minutes apart on lap 199. They may be tests. The burn of 12 July 2026 is the largest since the spacecraft settled into this orbit, at 5.0 m/s. With no further burns it would leave the Moon's neighbourhood by early September 2026. NASA's part of the mission had [ended in June](https://www.theregister.com/science/2026/07/07/nasa-calls-time-on-capstone-after-four-years-of-lunar-orbit-lessons/5267820), and the owner, Advanced Space, went on flying it. What this burn was for isn't known here.

## 6. What the burns were aiming at

![Median angle between the burns and the plane each look-ahead predicts, before and after July 2025](figures/look_ahead.png)

Up to June 2025, the 7th closest approach fits best, 6.5 orbits ahead, just as the operators describe. Nothing was adjusted to get this result.

Then the pattern changes. Between 26 June and 14 December 2025, 12 of 14 burns fit the **3rd** closest approach to within 1.5°, and 10 of those miss the 7th by 10° to 21°. In their 2025 paper the operators announced tests of exactly this, aiming 2.5 orbits ahead. In early 2026 both targets appear, and from 22 March 2026 the burns fit the 7th again.

The same paper also planned tests at other places on the orbit, at true anomalies of 160° and 210°. They don't show up. In the frame the operators use, every maintenance burn lies between 183° and 205°.

## 7. The bill

![Every flown burn split into the cost of holding the orbit and the cost of arriving on time](figures/fuel_split.png)

| | Orbit first | Schedule first |
| --- | ---: | ---: |
| Holding the orbit | 12.97 m/s, **72%** | 3.84 m/s, **21%** |
| Arriving on time | 4.65 m/s, 26% | 13.78 m/s, 77% |
| Neither | 0.29 m/s, 2% | 0.29 m/s, 2% |

Both columns describe the same 70 burns. The best pushes for the two goals are only about 10° apart, because one growing error spoils both the speed and the arrival time. A burn that fixes one usually fixes most of the other.

This report charges the orbit first. The growing error has to be cancelled with or without a timetable, and without the orbit there is no timetable to keep. In that sense, **the schedule added about 4.6 m/s to a bill of 13.0 m/s** over three and a half years.

The answer hardly depends on the other choices:

| Counting | Burns | Total | Orbit's share |
| --- | ---: | ---: | ---: |
| Every burn in the record, flown or not | 77 | 20.57 m/s | 70.5% |
| Flown burns, sizes as recorded | 70 | 18.86 m/s | 72.8% |
| **Flown burns, best sizes** | **70** | **17.91 m/s** | **72.4%** |
| The same, each judged at the look-ahead it fits | 70 | 17.91 m/s | 72.3% |
| Only burns that fit the 3rd or 7th closest approach | 52 | 14.05 m/s | 71.8% |
| Flown burns, with the operators' size for the 42 that have one | 70 | 17.83 m/s | 72.1% |

Bigger burns aren't clearly more about holding the orbit than small ones. The rank correlation is −0.22, and shuffled data would look at least as strong 6% of the time.

## 8. What a cancelled burn costs

The cancelled burns are an accidental experiment. Each one is a plan for a certain error. One orbit later there is a second plan, for the same error after it has grown.

| Cancelled | Planned size | One orbit later | Planned size | Cost of holding the orbit grew | Expected |
| --- | ---: | --- | ---: | ---: | ---: |
| OMM-19 | 7.7 cm/s | OMM-20 | 15.5 cm/s | ×1.98 | ×1.91 |
| OMM-25 | 13.4 | OMM-26 | 17.7 | ×2.17 | ×2.42 |
| OMM-69 | 21.0 | OMM-70 | 51.2 | ×1.85 | ×2.00 |
| OMM-70 | 51.2 | OMM-71 | 46.9 | ×1.33 | ×1.65 |
| OMM-80 | 31.2 | OMM-81 | 74.1 | ×2.08 | ×2.15 |
| OMM-85 | 22.2 | OMM-86 | 30.5 | ×2.75 | ×2.48 |

Two more pairs, OMM-138 and OMM-156, were almost entirely about timing, so the ratio means little for them. The median of the six is 2.0, against an expected 2.1. This is the instability of the Gateway orbit, seen in flight.

## 9. What this doesn't show

- **Fuel.** Δv isn't propellant. The conversion needs the mass and efficiency at each burn, and one thruster valve has been stuck since 2022.
- **What the engine did, to better than a few percent.** The record is an estimate. For 52 of the 71 flown burns the neighbouring files give a better size. For the other 19 the recorded one is kept, and that can be a plan.
- **What a mission without a schedule would have spent.** The split looks at one burn at a time. Without a timetable, earlier burns and the errors they leave behind would have been different too.
- **Every burn after mid-2025.** Up to OMM-137, the operators' chart shows that none is missing. After that, one could be. Files disagree strongly around 23 November 2025, but not in a way that points to one clear burn. They do the same around 24 June 2024, where the operators marked no burn.
- **An independent check of the last year.** The operators' charts end in mid-2025. The burns after that, including the cancelled OMM-156, rest on this project's own checks. The operators haven't reviewed this work.

## 10. What is new here, and what isn't

The orbit, the steering rule, and the idea that some burns are mainly about stability and others about timing belong to [Davis and others](https://ntrs.nasa.gov/api/citations/20220010495/downloads/AAS_Charlotte_DavSchWilSprMigHow.pdf) and to the CAPSTONE operators, who write that they have seen this grouping in flight. The operators have also published averages, a few single burns, and charts of which burns were executed, where on the orbit, how large and how accurate, up to mid-2025. The charts have no dates, and the directions appear only in a picture without labels.

This project adds:

- an open, checkable list of the burns with dates, sizes and directions, up to July 2026,
- where the public trajectory goes wrong: eight burns that never happened are in it, and one real burn isn't,
- a test of the published rule on burns it was never tuned to,
- dates for the 2.5-orbit tests,
- a measured split of the Δv, with its main weakness stated.

A search on 29 December 2026 found none of these in public. That doesn't prove they are the first.

## 11. Check it yourself

```bash
pip install -r requirements.txt
python examples/did_it_happen.py   # a second or two: did these burns happen? Add "all" to check every one
python -m gn rebuild               # about eight minutes: everything from the raw record
python -m gn check
```

## References

1. JPL Horizons, target −1176. [ssd.jpl.nasa.gov/horizons](https://ssd.jpl.nasa.gov/horizons/)
2. Forsman and others (2025), SSC25-IX-08. The steering rule, burn statistics, faults, planned tests, and the charts in Figures 9 and 11 to 14. [SmallSat 2025](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat)
3. *Operating in a Unique Three Body Orbit With a Stuck Thruster.* Burn sizes. [SmallSat 2024](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5873&context=smallsat)
4. *CAPSTONE: A Summary of a Highly Successful Mission.* Dates of early burns. [SmallSat 2023](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5595&context=smallsat)
5. *Cislunar autonomous positioning system technology operations and navigation experiment (CAPSTONE) pathfinder for Artemis Gateway.* Status reports with burn counts. [doi:10.1117/12.3060896](https://doi.org/10.1117/12.3060896). More counts come from Advanced Space's updates of [17 April 2023](https://advancedspace.com/?p=1933) and [29 May 2024](https://advancedspace.com/?p=2669)
6. Davis and others (2022). Station-keeping and phase control for this orbit. [NTRS 20220010495](https://ntrs.nasa.gov/api/citations/20220010495/downloads/AAS_Charlotte_DavSchWilSprMigHow.pdf)
7. NASA autoNGC on CAPSTONE (2026). Burn 184 and the targets used aboard. [NTRS 20260007794](https://ntrs.nasa.gov/api/citations/20260007794/downloads/AutoOnbrdNavAndMssnPlanNRHO_grphc_artst.pdf)

*Shayan Yar Khan started and directs this project. The analysis, code and text are by Claude, an AI assistant made by Anthropic, working for him.*
