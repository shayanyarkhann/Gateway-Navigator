# Protocol

These rules were fixed on 29 December 2026, before the rest of CAPSTONE's record was downloaded. The Git tag `protocol-v1` shows the exact text and code at that moment. Anything changed later is listed as a deviation in the report.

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
