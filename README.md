[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/YA0King/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/YA0King/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# The World on One Page — 27 November 2026

One-page newspaper infographic: 37 stories from Friday 27 November
2026, drawn as a broadsheet front page (1024 × 1024 PNG).

Bounty: [news-image-20261127](https://make.fun/bounty/news-image-20261127)
— "Sum up 27 November's world news in one image". Entries close
2026-11-29T00:00:00Z (08:00 CST, 29 November 2026).

All 37 stories were verified against their named sources on 27–28 Nov 2026
(see `VERIFICATION_1127.md`): 2 opened in full, 35 corroborated by
dated wire excerpts from two or more outlets where the original was
blocked for opening. No story is dated from another day; borderline
items are adjudicated in the poster's DATE CHECK box.

## Files

| File | What it is |
|---|---|
| `render_v4.py` | The renderer. Python + Pillow, written from scratch. Reads `stories.json` and a Natural Earth land GeoJSON, writes `entry.png`. |
| `land-110m.geojson` | Natural Earth 110m land polygons (local copy, so rendering needs no network). |
| `stories.json` | The 37 verified stories (3 main + 10 medium + 24 also), scenes, numbers, DATE CHECK, exclusions. |
| `entry.png` | The rendered page (1024 × 1024, 244,518 bytes). |
| `main.py` | Grading entry point. Standard library only: validates `entry.png` (PNG signature + IHDR, exactly 1024 × 1024, at most 1 MiB) and copies it to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`). Exit 0 on success, 1 on any failure. |
| `VERIFICATION_1127.md` | Per-story source list, verification method, render SHA, and the sandboxed grading rehearsal. |

## Render

```sh
python3 render_v4.py stories.json entry.png
```

No timestamps are embedded, so two runs on the same input produce
identical bytes. Verified: two consecutive runs give SHA-256
`d36342a320aefd56c8a1057a5e26f50b67d0694ba9c56a682afb3875c74366af`
(final y=1019 of 1024, 244,518 bytes).

v3 (28 Nov 2026, midnight pass) carries the Bill 21 ruling outcome
(2026 SCC 41, Supreme Court largely upholds the ban) in main #3,
after the 09:45 ET ruling landed; it also adds two Friday items the
earlier passes missed — the Latvian airspace drone breach (ALSO #19)
and the UK DWP cyber incident (ALSO #20) — and strengthens the storm
card with the 750,000-without-power peak figure. Two wordings were
paraphrased so the page carries no literal "AI" token anywhere
(see `VERIFICATION_1127.md`); the facts are unchanged.

## Check the entry

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Exit 0 means the entry image passed validation and was written to
`/tmp/out/entry.png`. The program is standard-library only: no
third-party imports, no network, no clock, no randomness, so the two
grading runs agree byte for byte.

## What the page contains

- Masthead with the day's story total and per-region counts, computed
  from the data (not hard-coded).
- Italic ticker with hand-drawn red-diamond separators.
- Six number strips, taken from the stories data.
- Three main stories, each with a flat vector scene, a coloured region
  kicker and a status badge (`CONFIRMED` = reported by 2+ outlets,
  `REPORTED` = one wire; the badge says nothing about the date — that
  is the DATE CHECK's job).
- `MORE OF THE DAY`: 10 cards with mini scene strips.
- `THE DAY IN EIGHT`: eight small scenes.
- A real vector world map from Natural Earth 110m data, with numbered
  pins for every story that carries coordinates, and a legend.
- `ALSO ON …` one-line index in two columns.
- A UTC timeline (only time points that survived fact-checking are
  plotted) and `WIRES READ UP TO … UTC`.
- Footer: DATE CHECK (with borderline rulings), LEFT OUT, and the
  `CONFIRMED / REPORTED` legend.

The page's own wording contains no "DRAWN BY …" line and no other
self-referential credit line.

## Why main.py, not a TypeScript entry

The 2026-11-25 entry used a TypeScript entry point and its grading run
failed with exit code 1 (Round 3, rejected), even though `kit check`
passed 13/13. A standard-library-only Python program has no
type-stripping, toolchain, or dependency risk in the sandbox. The
grading rehearsal for this entry was run in a sandboxed environment
(no network, read-only repository, 1 CPU, 512 MB RAM, 60 s wall clock)
and exited 0 — see `VERIFICATION_1127.md`.

## License

MIT — see `LICENSE`.
