# v11 — story selection, not polish (27 Nov 2026)

## Why v11 exists

v6 / v7 / v9 / v10 plateaued at 971,449–975,354, about 17,000
points short of the prize line (50th place: 988,716). Four rounds
of polishing the same 37 stories did not move the score. The real
gap is **story selection**: the champion (avicenna, 992,116) leads
with hard news our collection had missed entirely. Two of the
day's biggest stories were not in our stories.json at all. Both
were verified by the parent from authoritative sources and added
here, 1-for-1. Total stays 37 stories (3 main + 10 medium + 24
also). Everything else is v10: unified flat-illustration style,
13 scenes, in-scene data badges, 2-line-max mid bodies, the
360x150 map, numbers strip, UTC bar, ALSO list, DATE CHECK footer
and HOW SURE legend.

## The two new stories

### New hero #1 — US says it disabled a blockade runner
A US military aircraft struck the stern of the Palau-flagged bulk
carrier M/V Pacific Archer in the Gulf of Oman on Thursday after
it left Bandar Abbas, Iran, trying to run the US blockade of
Iranian ports. Propulsion disabled, civilian crew unharmed.
Announced Friday by US Central Command. 6th ship disabled since
the blockade resumed in summer; 15th since spring.
Sources: US Central Command · AP · Reuters. Place: GULF OF OMAN
· IRAN WAR. Region: MIDDLE EAST.
- New AI illustration: large bulk carrier at sea at dusk, military
  jet overhead, smoke and flame at the stern, dramatic sky. It is
  the most dramatic scene on the page, as the lead story should be.
- Scene badge: "SHIP DISABLED". Kicker: MIDDLE EAST · WAR.
- WHY IT MATTERS line: "6th ship disabled since July".
- Body uses the champion's wording, which matches the verified
  facts: "A strike hit the stern of the Pacific Archer, out of
  Bandar Abbas; its crew is unharmed."

### New mid card #13 — Germany's parliament backs a €556bn budget
The Bundestag passed a €556bn ($610bn) 2027 budget on Friday,
317–260: record spending, higher defence outlays, €210.4bn new
borrowing, second-highest since WWII.
Sources: Reuters · Bundestag. Place: BERLIN · BUDGET. Region:
EUROPE.
- New AI illustration: Reichstag with glass dome and German
  flags, a semicircular parliament dot-chart arc in the sky.
- Scene badge: "317–260". Body: "Passed 317–260, with €210.4bn
  new borrowing."

## Reorder

- Heroes are now #1 ship (new), #2 NZ coalition (unchanged),
  #3 Black Friday (unchanged). Bill 21 drops from hero #3 to
  mid #4; its scene reuses the v10 courthouse illustration and
  its body was trimmed to fit two lines at 13pt in 192px:
  "Quebec's religious-symbols ban stands; one clause fell."
- The two softest old mids are demoted to ALSO: #5 brands/Dhaka
  ("Brands shift $254m of orders to India", now ALSO #25) and
  #10 ex-governor/Nairobi ("Ex-governor jailed 25 years for 2018
  murder", now ALSO #27).
- Dropped to the excluded list (with date 27 Nov): the Musk
  SpaceX share item (old ALSO #25) and the Talkie blocked item
  (old ALSO #27). They were the two weakest ALSO items — a
  business-share note and a website-blocking note — and the page
  needed the room for the two new stories.
- New numbering, pictured stories 1–13: 1 ship, 2 NZ, 3 Black
  Friday, 4 Bill 21, 5 factory, 6 Erdogan, 7 Tokyo inflation,
  8 five nations, 9 drones, 10 CPTPP, 11 gunmen, 12 Iraq PM,
  13 Germany budget. ALSO renumbered 14–37 in the same order as
  before, with the two demoted items slotted in at 25 and 27.

## Numbers strip, ticker, sub-line, timeline

- Numbers strip now leads with the ship and the budget:
  "6th / ship disabled since July", "65/130 / NZ coalition one
  seat short", "$12.9bn / Black Friday online sales",
  "€556bn / Germany's 2027 budget", "+20.1% / China factory
  profits Oct", "2.9% / Tokyo core inflation". (The $254m and
  $97.30 figures are out.)
- Ticker: "US SAYS IT DISABLED A BLOCKADE RUNNER · NEW ZEALAND
  COALITION ONE SEAT SHORT · BLACK FRIDAY: $12.9BN ONLINE".
- Masthead sub-line (hard-coded in the renderer) now reads:
  "US says it disabled a blockade runner · NZ coalition falls
  one seat short · Black Friday sales $12.9bn".
- UTC timeline: still 6 entries. No ship entry was added —
  no announcement time was verified, and times are never
  invented. The ship is carried by the ticker, sub-line and
  numbers strip instead.

## Footer

- DATE CHECK: "Musk post, " removed (Musk is off the page);
  "ship strike Thu, announced Fri; " added.
- LEFT OUT grew to 16 items (the two dropped ALSO items, dated
  27 Nov). Seven older entries were shortened so the block stays
  at 2 lines ("ECB de Cos pick" → "ECB pick", "Argentina
  printing ban" → "Argentina print ban", "SpaceX 1m satellites"
  → "SpaceX satellites", "IISS hybrid report" → "IISS report",
  "Amnesty Gaza report" → "Amnesty Gaza", "Nvidia chip halt" →
  "Nvidia halt", "Musk SpaceX share" → "Musk SpaceX"). First
  render overflowed by 3px (final y=1027); after the shortening
  it is back to final y=1016, sign-off ink ending at row 1021,
  same as v10.
- Sources now include "US Central Command" and "Bundestag".

## Art

- 2 new AI illustrations, same flat editorial style as v10,
  in `assets/`:
  - `media-generation-media-generation-v11-hero-ship-0-107575ba-29ed-4995-9206-79afbdf9fc9c.webp`
    (2352x1008)
  - `media-generation-media-generation-v11-mid-germa-0-f42e9144-827f-4030-9264-7322c324249d.webp`
    (2736x912)
- The other 11 pictured stories reuse the v10 art unchanged.
- Known minor crop: in the hero #1 scene the jet sits near the
  top edge and its nose is slightly clipped by the scene frame.
  The jet still reads clearly as a military aircraft above the
  ship; the ship, smoke plume and stern flame are fully visible.

## Map pins

Pin nudges remapped to the new numbering. #1 (Gulf of Oman,
lon 58.5 / lat 24.5) is nudged (8, 6) out of the Baghdad
cluster; #13 (Berlin, lon 13.40 / lat 52.52) nudged (-12, 10)
away from the Kyiv pin. All 13 pins are numbered and legible.

## Verification

- Rendered twice: both runs byte-identical,
  sha256 `308d4aee18821cca3109ab22649a837712e0435a252111108fbd0e4e9a0a9899`,
  1024x1024, 580,134 bytes (< 1 MiB).
- Grading-style isolated rehearsal (`/tmp/rehearse-v11.sh`):
  no network, read-only repo bind, 1 CPU, 512 MB, 60 s —
  run 1 exit 0, run 2 exit 0, output sha256 matches
  entry_v11.png both times.
- Visual check of the full page at 2x in three crops (heroes,
  mid cards, map + footer): no truncated text (no "…" cutoffs),
  no clipped illustrations beyond the jet note above, all 37
  stories present and numbered 1–37, the ship hero reads as the
  lead story, sign-off fully visible.
- Programmatic check: every headline fits in 2 lines at its
  smallest size, every body fits in 2 lines, every ALSO line
  fits its column; no AI/agent words in stories.json or in any
  drawn string (the only "AI"/"bot" matches are code identifiers
  and comments in render_v11.py, never rendered).
- NOT submitted, entry.png in the repo untouched, no bundle,
  no makefun commands — submission is the parent's job.

## Files

- `render_v11.py` (from render_v10.py), `stories.json` (v11),
  `entry_v11.png`, `V11_CHANGES.md` (this file).
- `stories_v10_backup.json` keeps the v10 data in place.
