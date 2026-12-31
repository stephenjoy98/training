# training

Measuring and training for the small reader of stamped lots and expiry dates in [MedicRx](https://github.com/stephenjoy98/medic-rx).
The training code itself is in MedicRx, `tools/stamps`.

- `stamps/boxes.py` draws the boxes both readers are measured on: `stamps/test` (fixed before the reader was tuned, only for the comparison)
  and `stamps/dev` (for trying things). No photos, and none of them are trained on.
- `stamps/fresh`, `stamps/fresh2`, `stamps/busy`: 112 more each, made after `test` had been looked at, with lots that have a Q or a 0. `busy` has made-up DINs, phone numbers and addresses around the stamp. Not read by MedicRx.
- `stamps/harness` reads them with MedicRx as it is, on an emulator (`Today's reading` in Actions), as ML Kit runs only on Android.
- `stamps/fonts`: Doto, Overpass Mono, Share Tech Mono, VT323 and Roboto Mono, from Google Fonts, under the SIL Open Font License 1.1.
- `stamps/today.json`: what MedicRx 0.6.0 showed for each box, and the words ML Kit found. `stamps/compare.py` counts both readings.

## Result (2026-12-31)

| 106 test boxes | both right | wrong lot shown | wrong date shown |
|---|---|---|---|
| MedicRx today | 72 | 13 | 0 |
| the new reader alone | 85 | 0 | 0 |
| the new reader when it's at least 0.6 sure, else today's | 100 | 1 | 0 |

`test` has been used once with this model. A run of `Today's reading` takes about 100 minutes of Actions time.
