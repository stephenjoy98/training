# training

Measuring and training for the small reader of stamped lots and expiry dates in [MedicRx](https://github.com/stephenjoy98/medic-rx).
The training code itself is in MedicRx, `tools/stamps`.

- `stamps/boxes.py` draws the boxes both readers are measured on: `stamps/test` (fixed before the reader was tuned, only for the comparison)
  and `stamps/dev` (for trying things). No photos, and none of them are trained on.
- `stamps/fresh`, `stamps/fresh2`, `stamps/busy`: 112 more each, made after `test` had been looked at, with lots that have a Q or a 0. `busy` has made-up DINs, phone numbers and addresses around the stamp. MedicRx 0.7.0 has read `fresh2` and `busy`.
- `stamps/harness` reads them with MedicRx as it is, on an emulator (`Today's reading` in Actions), as ML Kit runs only on Android.
- `stamps/fonts`: Doto, Overpass Mono, Share Tech Mono, VT323 and Roboto Mono, from Google Fonts, under the SIL Open Font License 1.1.
- `stamps/today.json`: what MedicRx 0.6.0 showed for each box, and the words ML Kit found. `stamps/compare.py` counts both readings.

## Result (2026-12-31)

| 106 test boxes | both right | wrong lot shown | wrong date shown |
|---|---|---|---|
| MedicRx today | 72 | 13 | 0 |
| the new reader alone | 85 | 0 | 0 |
| the new reader when it's at least 0.6 sure, else today's | 100 | 1 | 0 |

### With the letter Q (`stamps.bin` in MedicRx's `tools/stamps`, the user's choice)

| Sure from 0.6 | | first version | with Q |
|---|---|---|---|
| 106 test boxes, no Q (second look) | with today's reading for the rest: both right / wrong lot / wrong date | 100 / 1 / 0 | 100 / 1 / 0 |
| the same | alone | 85 / 0 / 0 | 81 / 0 / 0 |
| 112 new boxes, 41 lots with a Q (`stamps/fresh2`) | alone | 61 / 37 / 0 | 85 / 2 / 0 |
| 112 with other print around the stamp, 40 with a Q (`stamps/busy`) | alone | 56 / 29 / 0 | 83 / 2 / 0 |

The whole app (0.7.0) on emulators, up to six pictures a box, with ML Kit finding the words itself; both right / wrong lot / wrong date:

| | without this reader | with it |
|---|---|---|
| 106 test boxes | 72 / 13 / 0 | 100 / 1 / 0 |
| `fresh2` | 77 / 26 / 1 | 102 / 7 / 0 |
| `busy` | 66 / 31 / 0 | 101 / 8 / 0 |

`fresh` was used to look at the guard for Q, so it's no test any more. `test` has been looked at twice more, with the first and the second version with Q. A run of `Today's reading` takes about 100 minutes of Actions time.
