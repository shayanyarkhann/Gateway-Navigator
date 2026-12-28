# Changelog

## 2.0.0, in preparation

The project now has a new purpose: recovering CAPSTONE's engine burns from its public trajectory, and working out what they were for.

- New package `gn`, with a gravity model that explains quiet hours of the real flight to about 0.0015 cm/s.
- Rules and predictions frozen in `PROTOCOL.md` before the full record was downloaded.
- Four published burns recovered to within 0.1% of a value the operators published.
- New documents: method, data, validation, a plain-language guide and a classroom worksheet.
- Automatic tests on Linux and Windows.
- Closed the comparison of PID and LQR controllers. Both scripts followed a path that was not the true orbit, so their results should not be quoted.

## 1.0, July 2026

The first version: a simulator of the textbook 9:2 orbit, with sensor and controller models. Kept on the branch [`archive-2026`](https://github.com/shayanyarkhann/Gateway-Navigator/tree/archive-2026).
