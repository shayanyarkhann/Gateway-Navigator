# Validation

What has been checked, how it came out, and how to run each check yourself.

## 1. Real burns with published sizes

Four maintenance burns, recovered from public states six hours apart:

| Burn | Middle of the burn (UTC) | Found | Operators' plan | Operators' reconstruction | Closest to |
| --- | --- | ---: | ---: | ---: | --- |
| OMM-5 | 2022-12-21 10:07 | 63.34 cm/s | 61.92 | 63.37 | reconstruction, 0.05% off |
| OMM-10 | 2023-01-23 01:06 | 31.43 cm/s | 31.43 | 32.03 | plan, 0.01% off |
| OMM-13 | 2023-02-12 03:25 | 18.68 cm/s | 18.70 | 18.52 | plan, 0.10% off |
| OMM-22 | 2023-04-11 21:40 | 6.36 cm/s | 6.36 | 7.19 | plan, 0.07% off |

In every case the paths before and after the burn cross within 0.3 m. Hourly states give the same OMM-5 to within 0.03 cm/s.

These four burns were used to build the method, so this shows that it works, not that it works on unseen data.

*Run it:* `pytest tests/test_events.py -k published`

## 2. Planted burns

200 simulated two-day flights, starting from real states. Each has one planted burn of 1 to 80 cm/s in a random direction, one file join, random noise and random patches of shadow.

| | Planted | Found | Worst size error | Worst time error | Worst direction error |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5 cm/s or more | 124 | 121 | 0.3% | 4 s | 0.4° |
| 1 to 5 cm/s | 76 | 72 | 2.1% | 36 s | 1.4° |

All seven misses have one cause: the burn fell in the same hour as the join. Of the three large ones, the 39 and 29 cm/s burns were marked *unclear*, so they would get a second look. The 17 cm/s burn was taken for a plain join. It happened at closest approach, where joins naturally come with big speed jumps. Real maintenance burns happen far from the Moon, where it would take a join of more than 7 km to hide a burn that size.

100 simulated quiet days gave no events at all.

The simulated flights use the same gravity model as the finder, so they test the finding and measuring, not the model. Sections 1 and 3 test the model.

This run started from the four stretches used to build the method. Section 8 has the same check over the whole record.

*Run it:* a version with 30 flights is in `tests/test_events.py`.

## 3. The gravity model and the integrators

| Check | Result | Test |
| --- | --- | --- |
| Real quiet hours, close to the Moon and far away | About 0.0015 cm/s and 0.03 m left unexplained per hour | `test_forces.py` |
| The Moon's uneven field against a separate formula | Same to 5 parts in 10¹⁰ | `test_forces.py` |
| Fast integrator against the careful one | Within 3 mm and 0.0002 cm/s per hour | `test_forces.py` |
| The textbook orbit closes on itself | Within a millimetre after one orbit | `test_ideal.py` |
| Its growth factors against Williams (2024), Table 5.3 | −2.1893 and −0.4568, the same to four figures | `test_ideal.py` |

## 4. The steering calculation

| Check | Result |
| --- | --- |
| Predicted effect of a small extra burn against a separate flight | Within 1% for both targets |
| Angle between the four burns and the predicted plane, 7th closest approach | 0.15°, 0.03°, 0.16° and 0.27° |
| The same for the first five closest approaches | Medians of 37°, 37°, 16°, 15° and 8° |
| Position on the orbit at the burn | 190° to 191°. The operators [say](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=6190&context=smallsat) they aim for about 190° to 200° |

*Run it:* `pytest tests/test_targets.py`

## 5. The split

*hold* assumes that effects grow in a straight line. As a check, the smallest burn that corrects the speed alone was found by flying it, step by step, until it hit the target exactly:

| Burn | *hold*, calculated | *hold*, flown | *timing alone*, calculated | *timing alone*, flown |
| --- | ---: | ---: | ---: | ---: |
| OMM-5 | 49.72 cm/s | 49.68 | 55.09 cm/s | 55.75 |
| OMM-10 | 30.92 cm/s | 30.92 | 31.41 cm/s | 31.41 |
| OMM-13 | 5.08 cm/s | 5.07 | 8.27 cm/s | 8.53 |
| OMM-22 | 2.21 cm/s | 2.21 | 1.17 cm/s | 1.20 |

*hold* is good to 0.2%. *Timing alone* is good to about 3%, because arrival time responds less evenly to a burn.

*Run it:* a short version is in `tests/test_targets.py`. `python -m gn alone` does it for the largest burns in the catalogue. It is slow.

## 6. The download

The whole download runs in the tests against a stand-in for JPL: every block, the checksums, the gaps, and the check that notices a changed record. The links it builds were also opened by hand on 29 December 2026, for the hours around OMM-5 and for the last hours of the record. Both returned the expected states.

*Run it:* `pytest tests/test_download.py`

## 7. Installation

Every push runs the whole test suite on Ubuntu with Python 3.11 and 3.13, and on Windows with Python 3.13. The [Actions page](https://github.com/shayanyarkhann/Gateway-Navigator/actions/workflows/tests.yml) shows each run.

## 8. The full record

What the protocol promised to check, on all 35,305 hours. The [report](REPORT.md#4-what-was-fixed-in-advance-and-how-it-came-out) discusses the three failures.

| Check | Result | |
| --- | --- | --- |
| Prediction 1, the rule | 0.42° over 43 unseen burns, limit 5° | Passed |
| Prediction 2, the distance | The 7th closest approach fits best | Passed |
| Nine published sizes within 3% | Eight | Failed |
| Six published counts within one burn | Two | Failed |
| 200 planted burns, starting from states all over the record | 121 of 124 large ones found, sizes within 0.5%. All 100 quiet days stayed quiet | Passed |
| The split, by flying the five largest burns | Within 0.7%, limit 5% | Passed |
| Burn 184 within 12 hours | 23 hours early | Failed |
| Next file against three known reconstructions | 31.95 against 32.03, 17.70 against 18.52 and 7.25 against 7.19 cm/s | Passed |

*Run it:* `python -m gn check`, `python -m gn simulate`, `python -m gn alone`, `python -m gn explore`

## 9. Planned or flown?

This layer was added after the record was opened, so it needs its own checks:

| Check | Result |
| --- | --- |
| Simulated records with a cancelled, a halved and a normal burn | All three told apart |
| A simulated burn that the record leaves out | Found within 10 minutes and 0.05 cm/s |
| All 80 burns with a later file, with separate code and simple gravity | 73 clear answers, all the same as in the list, including every cancelled burn. The two burns cut short fit neither answer, and five were too close to call |
| Burns that the operators call truncated | The same two, OMM-81 and OMM-82, come out as cut short |
| The operators' six counts | Five match exactly. The sixth is off by two |
| A transfer burn that NASA's blog says was stood down | Comes out as never flown |
| 25 maneuvers and "over 98 m/s" by November 2023 | 25 burns and 98.5 m/s |

An answer counts as clear if one landing is more than 10 km closer than the other, and more than twice as close.

*Run it:* `python examples/did_it_happen.py all`, `pytest tests/test_flown.py tests/test_results.py`

One check is weaker than the rest. The operators say that OMM-22 went more than 30° off its planned direction. The next file gives 13°, but with a blur of about 11°, because it starts 16 days later.

## 10. The operators' own charts

Forsman and others (2025) show each planned burn up to OMM-137 as executed or cancelled (Figure 9), and the planned size, uncertainty, size error and pointing error of the executed ones up to OMM-141 (Figures 11 to 14). We measured these charts after the list was public and changed nothing in it to fit them.

| Compared | Result |
| --- | --- |
| Executed burns | The same 41 on both sides, none missing and none extra |
| Cancelled burns that the record contains | All six that the chart covers are marked as cancelled |
| Place on the orbit, 46 burns | 0.02° apart in the median and 0.19° at worst, which is 3 and 24 minutes |
| Place of OMM-95 | 11.7° apart, which is 25 hours. **Our time is wrong** |
| Sizes, 42 burns | 2.3% apart in the median, 31 within 5%, 37 within 10%. Worst: OMM-81, 28% too small |
| Sizes corrected from the next file, 31 burns | 26 within twice the stated blur |
| Total of the 42 burns | 10.39 m/s here, 10.31 m/s there |
| Angle between plan and outcome, 19 burns | 2.2° apart in the median. OMM-49, OMM-114 and OMM-130 are 12° to 14° apart, unexplained |
| The bill, with the operators' sizes | 72.1% for the orbit, against 72.4% |

**How the charts were read.** By measuring the centre of each mark in a magnified picture of the PDF, and scaling with the grid lines. In Figure 9 some marks overlap, so a program looked for the set of marks that best redraws the picture. The reading can be tested, because the operators printed four of these burns elsewhere (OMM-5, 10, 13 and 22): the planned sizes come out within 0.03 cm/s and the errors within 0.15 percentage points. The values are in `data/published_charts.csv`. The charts themselves aren't copied here.

**The angle.** The chart's angle only fits when the true anomaly is worked out in the frame that turns with the Earth and Moon. In that frame all 46 burns fall into place at once. In a fixed frame they would be off by a varying 1° to 5°. That's how we know which angle the operators use.

*Run it:* `python -m gn check`, `pytest tests/test_charts.py`

## 11. The same answer twice

`tests/test_results.py` recalculates the published results from the catalogue and compares the numbers quoted in the front page and the report.

A fresh clone on the same machine rebuilt every file in `data` and `results` to the last character. Other processors round differently. With older processor instructions, 8 of 4,539 numbers in the catalogue moved by one step in the last printed digit, and no verdict changed. So `python -m gn compare` accepts steps of up to 0.002 or 0.1%, and a few seconds in the time of a file join, but nothing else. On GitHub, a separate run rebuilds everything from the raw record and makes this comparison.
