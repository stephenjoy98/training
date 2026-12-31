# training

Measuring and training for the small reader of stamped lots and expiry dates in [MedicRx](https://github.com/stephenjoy98/medic-rx).
The training code itself is in MedicRx, `tools/stamps`.

- `stamps/boxes.py` draws the boxes both readers are measured on: `stamps/test` (fixed before the reader was tuned, only for the comparison)
  and `stamps/dev` (for trying things). No photos, and none of them are trained on.
- `stamps/harness` reads them with MedicRx as it is, on an emulator (`Today's reading` in Actions), as ML Kit runs only on Android.
- `stamps/fonts`: Doto, Overpass Mono, Share Tech Mono, VT323 and Roboto Mono, from Google Fonts, under the SIL Open Font License 1.1 (Roboto Mono: Apache 2.0 or OFL 1.1).
