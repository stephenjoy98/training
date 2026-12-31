# CLAUDE.md — training

Working notes for Claude. README.md says what's here.

- Owner **@stephenjoy98** (Canada). This repo is **public**. Commit trailers from the session's system reminder; no model names in commits or code.
- What was asked (owner, 2026-12-31): train the small on-device reader for MedicRx that reads stamped lot numbers and expiry dates, "in the medic-rx
  repo on a branch of your own", then "Use the repo training incase you need it". So the training code and the model are in medic-rx, `tools/stamps`;
  this repo has the boxes both readers are measured on and the emulator runs. MedicRx's chat builds the model into the app, not this one.
- It goes into the app only if it beats today's reading **on the same pictures**. Report both results, whichever wins.
- **Never in this repo**: photos of anybody's packages, pharmacy labels, outside datasets. Before using a dataset, check its licence and ask the owner.
- `stamps/test` was fixed before tuning: never tune on it, train on it or change it to help a reader. Try things on `stamps/dev`.
- The chat named "app-common" is the leader: message only that one (app-common's docs/ROLLOUT.md). Progress updates in chat start with a bar of
  20 blocks in backticks, times in America/Vancouver.

## Datasets looked at (2026-12-31), none used for training

| Source | Licence | Finding |
|---|---|---|
| Kaggle fareselmenshawii/license-plate-dataset | says CC0; photos from Google Open Images, so that's doubtful | only boxes around plates, no text: can't train a reader |
| Kaggle ronakgohil/license-plate-dataset | says CC0, photo source not stated | the same |
| Roboflow license-plate-recognition-rxg4e, and the letters and numbers searches | not confirmed: the site blocks automated visits | not seen |
| ExpDate (Seker and Ahn, 2022; felizang.github.io/expdate) | none given for the pictures; two copies on Hugging Face claim AFL 3.0 and Apache 2.0 | real dates with their text, the best match. Needs the authors' written yes, and the owner's |
| Kaggle rijulbansal01/product-expiry-dates-dataset | says CC0, but laid out like ExpDate, so most likely a copy | not downloaded |
| Kaggle tareqkhan/expiry-date-digits, kimhyeongminkhu/korean-expiry-date-ocr | CC BY-NC-SA: doesn't fit the GPL | not downloaded |
| Kaggle ziya07/retail-food-package-expiry-date-dataset | says CC0 | 60 pictures, mostly tiny, "generated" |
| Kaggle trainingdatapro/license-plates-1-209-438-ocr-plates | CC BY-NC-ND 4.0 | 151 photos. The owner allowed one private test: 10 of 29 plates read. Deleted, nothing trained on it |
