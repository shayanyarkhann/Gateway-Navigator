# Changelog

## 2.0.0-rc1, 29 December 2026

The project has a new purpose: recovering CAPSTONE's engine burns from its public trajectory, and working out what they were for.

- **The list:** 71 flown maintenance burns, eight that never happened, and nine burns from before the maintenance phase.
- **The answer:** holding the orbit alone would have taken 13.0 of 17.9 m/s. Charged the other way round, 21% is left for the orbit.
- **The record:** eight planned burns in JPL's public trajectory were never flown, and one real burn is missing from it.
- **The check:** after the list was public, it was compared with charts in the operators' 2025 paper. The same 41 burns are marked as executed. Sizes agree to 2.3% in the median. One time was wrong, OMM-95 by 25 hours.
- **The rule:** 43 unseen burns follow the operators' published steering rule to 0.42° in the median. In mid-2025 the target moves from 6.5 orbits ahead to 2.5, and in 2026 it moves back.
- Rules and predictions were frozen in `PROTOCOL.md` before the record was downloaded. The frozen results and the corrected ones are published side by side.
- New package `gn`, with a gravity model that explains quiet hours of the real flight to about 0.0015 cm/s.
- Report, method, data, validation, plain-language guide, classroom worksheet and handover.
- Automatic tests on Linux and Windows, and a rebuild that fails if any published number changes by more than rounding.
- Closed the comparison of PID and LQR controllers. Both scripts followed a path that was not the true orbit, so their results should not be quoted.

## 1.0, July 2026

The first version: a simulator of the textbook 9:2 orbit, with sensor and controller models. Kept on the branch [`archive-2026`](https://github.com/shayanyarkhann/Gateway-Navigator/tree/archive-2026).
