# Project state

*Last updated: 29 December 2026. Update this page whenever a milestone is finished or a decision changes.*

## To continue in a new session

Paste this:

> Continue Gateway Navigator: https://github.com/shayanyarkhann/Gateway-Navigator. Read `docs/STATE.md` first, then start from "Next actions". The direction is settled, so don't reopen it. Keep the rules in `PROTOCOL.md` as they are.

## Purpose

**The open flight record of the Gateway orbit.** Recover CAPSTONE's engine burns from its public trajectory, publish them as open data, and answer one question: where did the Δv go, staying on the orbit or staying on schedule?

The project is not a controller comparison, an app or a course, and it uses no machine learning.

## Where things stand

| Milestone | State | Evidence |
| --- | --- | --- |
| Old work kept safe, front page corrected | Done | Branch `archive-2026` |
| Gravity model, burn finder, steering calculation, cost split | Done | [VALIDATION.md](VALIDATION.md), sections 1 to 5 |
| Rules and predictions frozen before the download | Done | [PROTOCOL.md](../PROTOCOL.md), branches `protocol-v1` and `protocol-v2` |
| Method, data, validation, plain-language guide, worksheet, handover | Done, to be extended with results | `docs/` |
| Full trajectory downloaded | **Waiting** | See "Known problems" |
| Burn catalogue, answer, figures | Not started, needs the trajectory | |
| Report and final front page | Not started, needs the results | |
| Release 2.0.0 | Not started | |

## Findings so far

From four burns only. They were used to build the method, so none of this is a test yet.

- Each burn comes back within 0.1% of a size the operators published. One matches the reconstruction and three match the plan, so JPL's record mixes both.
- All four lie within 0.3° of the plane that the operators' published rule predicts, at the 7th closest approach after the burn.
- Holding the orbit alone would have cost 73% of their Δv. Charged the other way round, with the schedule first, only 20% is left for the orbit. The two goals point almost the same way, so both numbers have to be shown together.

## Data, and how far it is checked

| Data | State |
| --- | --- |
| `data/raw`, JPL's hourly record | Not downloaded yet |
| `data/published_burns.csv`, nine sizes | Copied from the operators' 2024 paper. Four compared so far, all agree |
| `data/published_counts.csv`, six counts | Copied from public updates. Not compared yet |
| `gn/data/moon_gravity.csv` | Checked against a separate formula and against the real flight |
| `tests/data` | 44 six-hourly states and 30 hourly states, copied from JPL Horizons on 28 December 2026 |

## Decisions, and why

| Decision | Why |
| --- | --- |
| Retire the PID against LQR comparison | Both scripts followed a path that wasn't the true orbit, and the scenarios weren't alike. The question had also been answered elsewhere |
| Recover burns from public data instead | Real data, a clear question, values to check against, and no public list found |
| Measure a burn where the two paths cross | It gives the time as well as the size, and it tells burns from file joins |
| Test the rule at the 7th closest approach | It is what the operators published, not what fits best |
| Charge the orbit first in the split | The orbit's growing error has to be cancelled with or without a schedule. The other order is reported beside it |
| Leave out burns under 4 cm/s | Wheel-unloading firings are about 1 cm/s, and the operators don't plan maintenance burns under 5 |
| Say "no public list was found", never "the first" | Nobody can prove that a list doesn't exist |
| Say openly that an AI wrote the code | It's true |

## Known problems

1. **JPL can't be reached from the AI workspace.** Its network settings block `ssd.jpl.nasa.gov`. The download code is ready: it has been run against a stand-in for JPL, and the links it builds were opened by hand and work. Any one of these solves it:
   - Open the [download workflow](https://github.com/shayanyarkhann/Gateway-Navigator/actions/workflows/fetch.yml) on GitHub, sign in, press **Run workflow**, then the green button. It takes a few minutes and saves the data to `main`.
   - Run `python -m gn fetch` on any computer, then commit `data/raw`.
   - Allow `ssd.jpl.nasa.gov` in the workspace's network settings.
2. **Tags and releases have to be made on the GitHub website.** The workspace can push branches but not tags.
3. **A burn in the same hour as a file join** can't be measured cleanly. It is marked *unclear*, or missed if the join is large. The published burn counts will show whether that happened.

## Next actions

1. Get `data/raw` (problem 1), then `git pull`.
2. `python -m gn rebuild`, then `python -m gn check`. About six minutes. Expect somewhere between 60 and 75 maintenance burns.
3. Look at every *unclear* event, every burn within two hours of a join, and the gaps in the count.
4. `python -m gn explore` for the open questions, then `python -m gn simulate` and `python -m gn alone`. The last two take around five minutes each.
5. Write down every deviation from the protocol.
6. Look at each figure. Titles must state what the data shows.
7. Write `docs/REPORT.md`. Extend `VALIDATION.md` and `EXPLAINED.md` with the results. Rewrite the front page around them.
8. Clone into an empty folder, install, rebuild, and check that every file comes out the same.
9. Prepare release notes. Shayan makes the release on GitHub, ideally with Zenodo connected so that it gets a DOI.
10. Before calling it 2.0.0: one person outside the project rebuilds it, and Shayan has reviewed every part.

## Test and rebuild

```bash
pip install -r requirements.txt
python -m pytest          # about three minutes
python -m gn rebuild      # needs data/raw
python -m gn check
```

## Dates

| Date | Aim |
| --- | --- |
| 1 January 2027 | Clean, honest public repository |
| 8 February 2027 | Main work starts, after the AIME |
| 18 April 2027 | Target for release 2.0.0 |
