# Protocol

These rules were fixed on 29 December 2026, before the rest of CAPSTONE's record was downloaded. The Git branch `protocol-v1` shows the first version of the text and code. Section 10 lists the changes made later that day, still before the download, and `protocol-v2` shows the result. Anything changed after that is listed as a deviation in the report.

## 1. What had already been seen

Four short stretches of the record, chosen because the operators had published the size of one burn in each:

| Stretch (TDB) | Burn inside |
| --- | --- |
| 12 to 23 December 2022 | OMM-5 |
| 14 to 24 January 2023 | OMM-10 |
| 11 to 13 February 2023 | OMM-13 |
| 11 to 13 April 2023 | OMM-22 |

These four burns were used to build and tune the method. They can't be used to test it.

The operators' papers had been read too, including their steering rule and their running burn counts.

## 2. Data

- JPL Horizons, target -1176 (CAPSTONE), positions and velocities relative to the Moon's centre, ICRF axes, one state per hour.
- From 5 July 2022 to 15 July 2026. JPL describes everything after 15 July 2026 as a forecast, so it is left out.
- The raw replies are stored with SHA-256 checksums. The analysis reads only the stored copies.

## 3. The model of an engine-off path

- Point-mass gravity of the Moon, Earth and Sun, with positions from DE421.
- The Moon's uneven gravity from GRAIL field GL0660B: degree 12 close to the Moon, less further out.
- Sunlight pressure as a push away from the Sun, scaled by distance. Its strength is a 7-day running median of the record itself.

Each hourly state is coasted for one hour and compared with the next.

## 4. Finding and naming events

An hour is flagged if more than **0.10 cm/s** or **5 m** is left unexplained. Neighbouring flagged hours are first tried as one event, then one by one.

For each event, the path before it is flown forward and the path after it is flown backward. Where they come closest is the event's time, and the velocity difference there is its Δv.

| Name | Rule |
| --- | --- |
| Burn | The two paths pass within 2 m, or within 0.2% of the distance the burn could have moved the spacecraft |
| File join | They don't. JPL's record is 140 navigation files placed end to end, and neighbours don't agree exactly |
| Unclear | A join with at least 4 cm/s of velocity change, and more than 5 times what its position jump explains. A burn may be hidden under it |

Burns are then sorted by date and size:

| Kind | Rule |
| --- | --- |
| Transfer | Before 14 November 2022, 1 m/s or more |
| Insertion | 14 to 19 November 2022, 1 m/s or more |
| **Maintenance** | After 19 November 2022, **4 cm/s or more** |
| Small event | Anything smaller. Many are probably wheel-unloading firings, which the operators put at about 1 cm/s |

The 4 cm/s limit comes from the operators' 5 cm/s planning minimum, with room for a weak burn.

## 5. What each burn was aiming at

The operators [say](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat) that they choose the smallest burn that corrects two things at a closest approach 6.5 orbits later: the speed along the Earth–Moon line, and the arrival time. Counted from the burn, that is the 7th closest approach.

For every burn, the coasting path is flown ahead with small nudges to measure how a burn changes those two numbers, at each of the next 10 closest approaches. This gives two directions. The smallest burn that corrects both must lie in the plane they span.

Each burn's size is split into three parts that add up:

- **hold**: what correcting the speed alone would have cost. This is what keeps the spacecraft in the orbit.
- **timing**: what steering the arrival time added.
- **neither**: what sticks out of the plane.

## 6. Predictions

Predictions 1 and 2 use maintenance burns before 1 July 2025, without the four in section 1. The operators' last paper on the rule appeared in August 2025. With fewer than 10 such burns, both stay undecided.

1. **The rule.** The median angle between burns and the predicted plane is below **5°**. It is also smaller than their median angle from the orbit's plane of symmetry, which is the simplest rival explanation. Random directions would give 30°.
2. **The distance.** The median miss at the 7th or 8th closest approach is smaller than at any of the first five.
3. **The share.** This is a measurement, so it has no pass mark. The answer is the total *hold* divided by the total size, over **all** maintenance burns, with a 95% range from resampling the burns 10,000 times. The four known burns are included, because the question is about the whole mission. The value without them is reported beside it.

## 7. Checks against the operators

| Check | Pass mark |
| --- | --- |
| Nine published burn sizes (`data/published_burns.csv`) | Within 3% of the planned or the reconstructed value |
| Six published burn counts (`data/published_counts.csv`) | Within one burn |
| Planted burns of 5 cm/s or more in simulated flights | At least 95% found, sizes within 5% |
| 100 simulated quiet days | No false burn above 2 cm/s |

## 8. Reported without a prediction

- Whether larger burns are more about holding the orbit.
- Whether the plan changed after 1 July 2025. A change is claimed only if a group of at least 5 burns in a row shows one of these: a median position on the orbit more than 8° away from the earlier median, or a median miss under 5° at the 2nd, 3rd or 4th closest approach and over 5° at the 7th.
- How often small events happen, and what the file joins say about which burns are planned and which are reconstructed.

## 9. What this can't show

- The record is the operators' own estimate of the path. It isn't tracking data.
- Some burns in it are planned values, not measured ones.
- Δv isn't fuel. Turning one into the other needs the mass, the engine's efficiency and the losses from a stuck thruster, and those aren't public burn by burn.

## 10. Changes made before the download

Sections 1 to 9 are as first frozen, apart from the sentence above about branches. These points were added on 29 December 2026. They come from a closer look at the four burns in section 1 and from one more paper, not from the record itself.

1. **A second accounting.** In the four test burns, the two steering directions are only 9° to 12° apart, so one push often serves both goals, and the split depends on which goal pays first. If the orbit pays first, as in section 5, *hold* is 73% of those four burns. If the schedule pays first, only 20% is left for the orbit. Prediction 3 stays as it is, but the report will give both numbers side by side.
2. **Why the orbit pays first.** The speed direction stops changing as the look-ahead grows. At the 7th closest approach it is already within 0.2° of its value at the 10th. That is the sign of the orbit's own growing error taking over, and any plan has to cancel that growth, with or without a schedule. *Hold* also barely changes with the look-ahead: from the 4th closest approach on, it stays within 2% for the two larger burns and within 0.6 cm/s for the two smaller ones.
3. **A check on the split.** *Hold* is calculated as if effects grew in a straight line. Flying the smallest speed-only burn properly gave 49.68, 30.92, 5.07 and 2.21 cm/s, against 49.72, 30.92, 5.08 and 2.21 from the calculation. The same check will be run on the five largest burns of the full record. If any differs by more than 5%, the flown values replace the calculated ones for all burns above 20 cm/s.
4. **Burns that leave the orbit.** If the path after a burn doesn't make seven more closest approaches, or hits the Moon first, there is nothing to aim at. Such a burn is listed in the catalogue, but it has no split and is left out of the share.
5. **A test of the names.** The catalogue names burns by counting orbits from OMM-5, in December 2022. NASA's autoNGC team [planned a burn numbered 184](https://ntrs.nasa.gov/api/citations/20260007794/downloads/AutoOnbrdNavAndMssnPlanNRHO_grphc_artst.pdf) aboard the spacecraft, with the last data cut-off on 9 March 2026 at 02:13. Counting 179 orbits from OMM-5 puts burn 184 on 10 March 2026 at about 02:00 UTC. If the operators went ahead with it, the record should show a burn within 12 hours of that time. The size isn't a fair check, because the last onboard plan (28.0 cm/s) used a position that was about 25 km off.
6. **What the next file says.** Where the record only holds a plan, the navigation file after it was made with tracking from after the burn. Flying back from the start of that file to the burn should show what the engine really did. These revised sizes are exploratory. They go into the catalogue only if all three known plans (OMM-10, OMM-13 and OMM-22) come within 5% of the operators' reconstructions, or within the blur caused by the two files disagreeing, if that is larger. The average change will also be compared with the operators' own averages: 4.57 cm/s, 13% in size and 6.08° in direction.
7. **The open questions.** The code for section 8 and for point 6 is in `gn/explore.py`. It was written before the download too.

## 11. What happened when the record was opened

The full record was downloaded on 29 December 2026 at 07:20 UTC, after everything above was public. The first rebuild used the frozen code without a single change. Commit [`d912417`](https://github.com/shayanyarkhann/Gateway-Navigator/commit/d912417) holds what came out, and `results/summary.json` still holds exactly those numbers.

**How the checks came out**

| Fixed in advance | Result | |
| --- | --- | --- |
| Prediction 1, the rule | Median miss 0.42° over 43 burns, against 12.1° from the symmetry plane | Passed |
| Prediction 2, the distance | The 7th closest approach fits best | Passed |
| Prediction 3, the share | 70%, range 62% to 78%. With the schedule first, 24% | Measured |
| Nine published sizes within 3% | Eight. The insertion burn, NIM, is 3.2% off | Failed |
| Six published counts within one burn | Two | Failed |
| Planted burns of 5 cm/s or more | 121 of 124 found, sizes within 0.5% | Passed |
| 100 quiet days | No false burns | Passed |
| Flown check of the split, limit 5% | 0.7% at worst | Passed |
| Burn 184 within 12 hours of the predicted time | 23 hours early | Failed |
| Next file agrees with three known reconstructions | All three | Passed |
| A change of plan after July 2025 | Yes, towards the 3rd closest approach | Found |

**What was added afterwards**

The failed count check had a cause: some burns in the record are plans that were never carried out. The next navigation file shows it. (NASA's blog confirms one such case, a transfer burn planned for 9 July 2022.) So a second layer was added on top of the frozen one. Its results are in `results/flight_record.json`, and its limits were chosen after seeing the data:

- A burn **never happened** if the next file shows less than 20% of it, nothing beyond the blur, and the path without the burn meets that file at least five times more closely.
- A burn was **cut short** if it surely stayed below 80% of its plan.
- The next file's size replaces the recorded one when its blur is below 10% of the burn, or when the burn was cut short. A next file that starts more than 600 hours later isn't used.
- Three events that the frozen rule called *unclear* (OMM-45, OMM-56 and OMM-124) are taken as burns. Their paths miss by 22 to 45 m, while files usually disagree by kilometres.
- A burn is **left out of the record** if two files disagree in a way that points to one clear change of speed, of at least 4 cm/s and ten times what the remaining gap explains, more than a day after any listed burn.

Other changes that don't affect the frozen results: the fit uncertainty no longer reaches into neighbouring events, a second burn on the same orbit gets a letter, and three more published sizes were added as extra checks.

**A blind test that wasn't planned**

The operators' 2025 paper has charts of every planned burn up to OMM-137 and every executed one up to OMM-141. We had read the text of that paper before writing this protocol, through a tool that doesn't show pictures, and hadn't seen the charts. The list went public on 29 December 2026 at 09:01 UTC, in commit [`1ad0c97`](https://github.com/shayanyarkhann/Gateway-Navigator/commit/1ad0c97). We opened the charts at 09:17 UTC the same day and measured them.

No limit, size, time or verdict was changed because of them. Two things were added: the angle that the operators plot, as a new column, and a note on OMM-95. The comparison is in `results/operators_charts.json`:

| Compared with the charts | Result |
| --- | --- |
| Burns executed, up to OMM-137 | 41 there, 41 here, the same 41 |
| Burns called *never flown* here | The six on the chart are all marked as cancelled |
| The burn called *left out of the record*, OMM-95 | Marked as executed. The size is 3.5% off, and the time 25 hours |
| Times of the other 46 burns | Within 3 minutes in the median, 24 at worst |
| Sizes of 42 burns | 2.3% off in the median, 37 within 10%, 28% off at worst |

