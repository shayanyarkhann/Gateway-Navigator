# Gateway Navigator

**The open flight record of the Gateway orbit.** *In development. No results yet.*

NASA chose an unusual orbit around the Moon for its planned Gateway station: a 9:2 near-rectilinear halo orbit, or NRHO. One spacecraft, CAPSTONE, has flown that orbit since November 2022. JPL publishes CAPSTONE's path, but not a list of its engine burns.

This project recovers the burns from the public path and asks one question:

> **Where did the Δv go: staying on the orbit, or staying on schedule?**

## Status, 29 December 2026

| Part | State |
| --- | --- |
| Rules and predictions | Frozen in [PROTOCOL.md](PROTOCOL.md) before the full record was opened. The branch [`protocol-v2`](https://github.com/shayanyarkhann/Gateway-Navigator/tree/protocol-v2) keeps the exact state. |
| Method | Works on the four test burns. Each comes back within 0.1% of a size the operators published. |
| Full trajectory | Not downloaded yet. |
| Burn catalogue and answer | Not here yet. |
| Earlier PID versus LQR comparison | Closed. Both scripts followed a path that was not the true orbit, so please do not quote their results. The code is kept on [`archive-2026`](https://github.com/shayanyarkhann/Gateway-Navigator/tree/archive-2026). |

## Run the tests

```bash
git clone https://github.com/shayanyarkhann/Gateway-Navigator
cd Gateway-Navigator
pip install -r requirements.txt
python -m pytest
```

They take about three minutes and need no network. Python 3.11 or newer.

## Who did what

Shayan directs the project and chose its question. The code and documents are written by Claude, an AI assistant made by Anthropic, working for him.

## Licence

[MIT](LICENSE)
