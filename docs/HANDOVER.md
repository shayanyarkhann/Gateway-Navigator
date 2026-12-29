# Working on this project

For whoever maintains the code next. [STATE.md](STATE.md) says where the project stands today. This page says how it is built and how to change it without breaking it.

## Set up

Python 3.11 or newer, on Windows, macOS or Linux.

```bash
git clone https://github.com/shayanyarkhann/Gateway-Navigator
cd Gateway-Navigator
python -m venv venv
venv\Scripts\activate          # Windows. On macOS and Linux: source venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

The tests take about three minutes and need no network.

## Commands

| Command | What it does | Needs a network |
| --- | --- | --- |
| `python -m gn fetch` | Downloads the raw trajectory from JPL into `data/raw`. Skips blocks it already has | Yes |
| `python -m gn verify` | Asks JPL again and reports any difference from the stored copy | Yes |
| `python -m gn rebuild` | Makes the catalogue, the main results and all figures from the raw trajectory. About eight minutes | No |
| `python -m gn compare` | Compares rebuilt files with the last commit. Rounding in the last digit is fine, anything else isn't | No |
| `python -m gn check` | Prints how the results compare with the operators' published values and charts | No |
| `python -m gn explore` | Answers the protocol's open questions and writes `results/exploratory.json` | No |
| `python -m gn simulate` | Plants burns in simulated flights and counts how many are found | No |
| `python -m gn alone` | Flies the orbit-only version of the largest burns, as a check on the split. Slow | No |

## How the pieces fit

```
JPL Horizons ─ horizons ─> data/raw ─ events ─> burns and joins ─ flown ─> what really happened ─ targets ─> what it was for
                                                                                                                │
                                              docs/figures <─ figures <─ results <─ data/capstone_burns.csv <─ catalogue
```

| File | Job |
| --- | --- |
| `gn/horizons.py` | Asks JPL for the path and stores the raw replies with checksums |
| `gn/sky.py` | Where the Earth and Sun are, and how the Moon is turned |
| `gn/forces.py` | Gravity and sunlight |
| `gn/paths.py` | Flies the spacecraft with its engine off, one at a time or thousands at once |
| `gn/events.py` | Finds burns and file joins, and measures them |
| `gn/targets.py` | Works out what a burn was aiming at, and splits its cost |
| `gn/flown.py` | Tells flown burns from planned ones, and finds burns that the record leaves out |
| `gn/catalogue.py` | Runs all of that over the whole record and writes the tables |
| `gn/results.py` | `summarise` is the frozen protocol. `flight_record` is the corrected picture |
| `gn/charts.py` | Compares the list with the operators' own charts |
| `gn/explore.py` | The questions asked without predicting an answer |
| `gn/figures.py` | Draws every figure |
| `gn/fake.py` | Simulated flights with planted burns |
| `gn/ideal.py` | The textbook orbit, used to check the theory |
| `examples/did_it_happen.py` | A rough second opinion on whether each burn happened. Shares no code with `gn` |
| `gn/stats.py`, `gn/clock.py`, `gn/constants.py`, `gn/mission.py` | Statistics, dates, shared numbers, and facts about CAPSTONE |

Almost everything specific to CAPSTONE is in `gn/mission.py`, the `data/published_*.csv` files, and the target number at the top of `gn/horizons.py`. Those are the places to change for another spacecraft in the same kind of orbit.

## Changing things safely

1. **The frozen rules are frozen.** The limits in [PROTOCOL.md](../PROTOCOL.md) are repeated in `tests/test_protocol.py`, and the test fails if one changes. `results/summary.json` must never change either. Anything new goes into the second layer, `gn/flown.py` and `flight_record`, and is described in section 11 of the protocol.
2. **Never edit files in `data/raw`, `data/capstone_*.csv`, `results` or `docs/figures` by hand.** Rebuild them.
3. **Rebuild after any change** to `forces`, `paths`, `events`, `flown`, `targets`, `catalogue` or `results`, and commit the new outputs with the code. On GitHub, the `rebuild` workflow repeats this and fails if a number differs by more than rounding.
4. **Keep the seven nudged flights in step.** In `targets.look_ahead` they must share the same step sizes. Different steps would drown the effect of the nudge.
5. **Times are TDB inside the code and UTC in the tables.** `gn/clock.py` is the only place that converts.
6. **Numbers in the front page and the report are tested.** If the results change, `tests/test_results.py` says which sentence to fix.

Code style: short comments in everyday English that say why, few blank lines, no decorative spacing. `ruff check .` must pass.

## Making a release

1. `pip install -r requirements-lock.txt`, `python -m gn rebuild`, then `python -m gn compare`. It should say that everything matches.
2. `python -m pytest` and `ruff check .`
3. Update the version in `pyproject.toml`, `CITATION.cff` and `CHANGELOG.md`.
4. On GitHub: **Releases**, **Draft a new release**, **Choose a tag**, type the new tag (for example `v2.0.0`), and publish.
5. For a permanent DOI, connect the repository to [Zenodo](https://zenodo.org) before publishing the release. Zenodo then archives each release by itself. Add the DOI to `CITATION.cff` and the README.

No passwords, keys or tokens are used anywhere in this project.
