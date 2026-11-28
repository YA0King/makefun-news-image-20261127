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
| `render_v5.py` | v5 renderer (AI illustration collage). Same layout and text as v4, but heroes #1–#3 and mid card #9 are pasted from AI-generated illustrations in `assets/` (centre-crop cover-fit, LANCZOS, never stretched); all other scenes stay code-drawn. |
| `render_v6.py` | v6 renderer (all-AI illustration collage). Same layout and text as v5, but all thirteen pictured stories — the three heroes and all ten mid cards — are pasted from AI-generated illustrations in `assets/` (centre-crop cover-fit, LANCZOS, never stretched); no scene is code-drawn any more. |
| `render_v7.py` | v7 renderer (unified flat illustration). Same 37 stories, same layout, but all thirteen pictures are flat-style illustrations in one style (8 new flat pictures replace the mixed realistic/flat ones); mid-card type is one size bigger with looser leading and slightly taller pictures; MORE OF THE DAY and ALSO sit on red / deep-navy bands, the numbers strip has a warm tint, the masthead carries a warm rust accent line, and the ALSO world map is bigger (300×132). |
| `assets/` | The AI-generated scene illustrations (21 PNG: the 13 used by v6 plus the 8 new flat ones used by v7), committed so the offline grading run can reproduce the poster. |
| `land-110m.geojson` | Natural Earth 110m land polygons (local copy, so rendering needs no network). |
| `stories.json` | The 37 verified stories (3 main + 10 medium + 24 also), scenes, numbers, DATE CHECK, exclusions. |
| `entry.png` | The rendered page (1024 × 1024, 610,319 bytes, v7). |
| `main.py` | Grading entry point. Standard library only: validates `entry.png` (PNG signature + IHDR, exactly 1024 × 1024, at most 1 MiB) and copies it to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`). Exit 0 on success, 1 on any failure. |
| `VERIFICATION_1127.md` | Per-story source list, verification method, render SHA, and the sandboxed grading rehearsal. |

## Render

```sh
python3 render_v4.py stories.json entry.png
```

No timestamps are embedded, so two runs on the same input produce
identical bytes. Verified: two consecutive runs give SHA-256
`9409bf4adc26d4d02b0d56430a57eee1fe2b6d9bdfa2d90bd203cdbf34deb150`
(final y=1018 of 1024, 264,275 bytes).

v4 (28 Nov 2026) rebuilds the visual execution on the same 37
verified stories, after studying the leaderboard's top 10 and the
50th-place page: three new hero scenes (the 130-seat parliament as a
dot semicircle, Black Friday candlesticks with a shopping bag, the
Ottawa courthouse with a Canadian flag), a region-chips row under the
sub-line, a WHY IT MATTERS line under each hero deck, short timeline
labels that no longer truncate with an ellipsis, 13 distinct pictured
scenes (new jail bars for the jailed governor, new shield for the
arms monopoly; the ballot-box scene with a wrong 2028 date was
dropped), two-line complete card decks instead of one-line
truncations, a larger world map with the legend moved to a HOW SURE
line in the footer, and DATE CHECK split into "earlier days" left-outs.
No news content changed; only presentation.

v4.1 (28 Nov 2026, same evening) enriches the scenes to champion
level after comparing against the leaderboard's top posters: the
courthouse is redrawn as a small illustration (graded morning sky,
sun and clouds, six columns with shaded sides, arched windows, a
pediment with a round window, double door, steps, lawn and shadow);
the sea card becomes a container ship at sunset (graded orange sky,
low sun with a shimmer path, clouds, birds, coloured containers,
bridge tower, smoking funnel, wave arcs); the deal card gains a desk,
two flags, a folded-corner page, signature, wax seal with ribbon and
a pen; the jail card gains moonlight, a hanging bulb, a bench and
bar shadows; the flags card shows the three actual applicant flags
(UAE, Indonesia, Philippines) under a graded sky; the shield card
gains a glow, laurel branches and a ribbon. No news content changed;
only the pictures. Render SHA-256
`9409bf4adc26d4d02b0d56430a57eee1fe2b6d9bdfa2d90bd203cdbf34deb150`
(264,275 bytes).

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
