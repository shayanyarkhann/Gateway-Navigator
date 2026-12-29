# Project state

*Last updated: 29 December 2026. Update this page whenever a milestone is finished or a decision changes.*

## To continue in a new session

Paste this:

> Continue Gateway Navigator: https://github.com/shayanyarkhann/Gateway-Navigator. Read `docs/STATE.md` first, then start from "Next actions". The direction is settled, so don't reopen it. Keep the frozen rules in `PROTOCOL.md` as they are.

## Purpose

**The open flight record of the Gateway orbit.** Recover CAPSTONE's engine burns from its public trajectory, publish them as open data, and answer one question: where did the Δv go, staying on the orbit or staying on schedule?

The project is not a controller comparison, an app or a course, and it uses no machine learning.

## Where things stand

**Release candidate 2.0.0-rc1.** Everything planned for the release exists. What's left needs people: a review, an outside rebuild and the release itself.

| Milestone | State |
| --- | --- |
| Old work kept safe on `archive-2026` | Done |
| Rules and predictions frozen (`protocol-v1`, `protocol-v2`) | Done, before the download |
| Trajectory downloaded, 35,305 hourly states | Done, 29 December 2026 |
| Frozen protocol run, results saved unchanged | Done, commit `d912417` and `results/summary.json` |
| Second layer: which burns were really flown | Done, `results/flight_record.json` |
| Catalogue, figures, report, all documents | Done |
| Tests, and a rebuild on GitHub that must give the same numbers | Done |
| Review by Shayan | **Next** |
| Rebuild by someone outside the project | Not started |
| Operators asked for comments | Not started |
| Release 2.0.0 with a DOI | Not started |

## Findings

1. Holding the orbit alone would have taken 12.97 of 17.91 m/s, 72% (64% to 80%). With the schedule charged first, 21%.
2. Eight burns in JPL's record never happened: OMM-19, 25, 69, 70, 80, 85, 138 and 156. OMM-81 and OMM-82 were cut short. OMM-95, on 1 August 2024, is missing from the record.
3. The operators' rule fits 43 unseen burns to 0.42° in the median.
4. From late June 2025 the burns aim 2.5 orbits ahead, and from 22 March 2026 they aim 6.5 ahead again.
5. After a cancelled burn, holding the orbit cost 2.0 times as much one orbit later. Expected: 2.1.

Failed checks: the size of the insertion burn (3.2% off, limit 3%), the burn counts before the correction, and the time of burn 184 (23 hours early, limit 12).

## Data, and how far it is checked

| Data | State |
| --- | --- |
| `data/raw`, JPL's hourly record | Complete, with checksums. `python -m gn verify` compares it with JPL again |
| `data/published_burns.csv`, `published_extra.csv` | Twelve sizes from the operators' 2024 paper. Eleven match within 1% |
| `data/published_counts.csv` | Six counts. Five match exactly after the correction |
| `gn/data/moon_gravity.csv` | Checked against a separate formula and against the real flight |

## Decisions, and why

| Decision | Why |
| --- | --- |
| Retire the PID against LQR comparison | Both scripts followed a path that wasn't the true orbit, and the scenarios weren't alike |
| Recover burns from public data instead | Real data, a clear question, values to check against, and no public list found |
| Test the rule at the 7th closest approach | It is what the operators published, not what fits best |
| Charge the orbit first in the split | The orbit's growing error has to be cancelled with or without a schedule. The other order is always shown too |
| Keep the frozen results and the corrected ones apart | The second layer was designed after seeing the data. Readers should be able to tell |
| Call eight burns "never flown" | The next navigation files, the operators' counts and separate code all agree. The same test is right about a transfer burn that NASA stood down and about the two burns that were cut short |
| Say "no public list was found", never "the first" | Nobody can prove that a list doesn't exist |
| Say openly that an AI wrote the code | It's true |

## Known problems

1. **Tags and releases have to be made on the GitHub website.** The AI workspace can push branches but not tags.
2. **The sixth published count is off by one or two.** The operators' text doesn't say whether burns that were cut short are included.
3. **Other burns could be missing.** Files disagree strongly around 24 June 2024 and 23 November 2025, but not in a way that points to one clear burn.
4. **The AI workspace can't reach JPL.** New downloads go through the [download workflow](https://github.com/shayanyarkhann/Gateway-Navigator/actions/workflows/fetch.yml) on GitHub or `python -m gn fetch` on any computer.

## Next actions

1. Shayan reads the report and the step-by-step guide, and checks the name in `CITATION.cff`.
2. One person outside the project follows the front page on their own computer: install, `python examples/did_it_happen.py`, `python -m gn rebuild`. Record who, when and what happened in `docs/VALIDATION.md`.
3. Shayan writes to the operators. Two questions matter most: were these eight burns cancelled, and does a public list of burns exist? Add their answer to the report, whatever it is.
4. Fix what comes up. Rerun `python -m gn rebuild` and the tests.
5. Make the release as described in [HANDOVER.md](HANDOVER.md#making-a-release).

After the release, the project is finished. Corrections are welcome, new features aren't planned.

## Test and rebuild

```bash
pip install -r requirements.txt
python -m pytest                   # about three minutes
python examples/did_it_happen.py   # one second
python -m gn rebuild               # about eight minutes
python -m gn check
```

`requirements-lock.txt` has the exact versions behind the published numbers.

## Dates

| Date | Aim |
| --- | --- |
| 1 January 2027 | Clean, honest public repository. Reached on 29 December 2026 |
| 8 February 2027 | Review, outside rebuild and contact with the operators, after the AIME |
| 18 April 2027 | Release 2.0.0 at the latest |
