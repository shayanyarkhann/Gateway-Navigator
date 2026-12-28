# Contributing

Corrections are the most useful thing you can send, especially from anyone who worked on CAPSTONE or on orbits like this one.

- **A mistake in a burn, a date or a claim:** open an [issue](https://github.com/shayanyarkhann/Gateway-Navigator/issues) with the row or sentence, what you think it should say, and where that comes from.
- **A published value that isn't used yet:** open an issue with the source. New published burn sizes make the checks stronger.
- **A code change:** keep it small, add a test, and run `python -m pytest` and `ruff check .` first. [docs/HANDOVER.md](docs/HANDOVER.md) explains how the code fits together.

The rules in [PROTOCOL.md](PROTOCOL.md) are frozen. Changes to them are still welcome as extra results, reported next to the frozen ones.

Please don't edit the catalogue or the figures by hand. They are always rebuilt from the raw trajectory.
