# v10 changes vs v9

Score context: v9 scored 971,449 (11-1-0), v7 975,354; the prize line
(top 50) is 988,705. The skeleton already matches the champion's, so
v10 changes execution only, in the three directions the user named
("the remaining small details") plus one pattern copied from the
champion pages themselves. News content is unchanged: the same 37
stories, same order, same facts. No new stories, no future events,
no AI/agent words anywhere in the image (checked by word-boundary
search over stories.json: NONE).

## 1. All 13 scenes regenerated, richer and layered (biggest gap)

v9's scenes were flat and generic, simplified when zoomed; the
champion's 13 scenes each have multiple elements, gradients, depth
and story-specific objects. All 13 were regenerated with much
richer prompts (wide panoramas, subjects centred in the middle
band, no text in the art) in one unified flat-illustration style:

- #1 NZ parliament: the Beehive tower + Parliament House, forested
  hills, Wellington harbour with sailboats, and the seat dot-chart
  arc (blue/red/gold dots) in the sky.
- #2 Black Friday: a pile of patterned gift boxes and shopping
  bags, a laptop with a rising chart, gold coins and price tags on
  a navy night background.
- #3 courthouse: classical columned courthouse, Canadian flag,
  sun and clouds, people on the steps, lawn and trees.
- #4 factory: robot arms, workers, conveyor belts, crates, and a
  big wall screen with a rising bar chart.
- #5 ship: a container freighter with colourful stacked
  containers at sunset, waves and a golden sun path on the sea.
- #6 handshake: two officials shaking hands in a grand hall with
  tall columns, three flags, red carpet and a signed document.
- #7 Tokyo: Skytree and towers with lit windows at dusk, a glowing
  rising chart line over the skyline.
- #8 tanks: five armoured vehicles in a row on a parade ground,
  soldiers, pine forest behind.
- #9 drone: a large quadcopter with spinning rotors and a red
  light over a city skyline at night, searchlight beams.
- #10 prison: a cell interior at night, steel bars, moonlight
  shaft through a small barred window, hanging bulb.
- #11 flags: UAE, Indonesia and Philippines flags waving over a
  lawn in front of a glass conference building.
- #12 village: thatched huts, acacia trees, red dirt road with
  villagers and a pickup truck in bright daylight.
- #13 shield: a blue shield with a gold star and laurel branches,
  red ribbon, Iraqi flag beside it on deep blue.

New files (WebP, PIL reads it; the grading run never touches the
assets, it only copies entry.png):
`media-generation-v10-hero-nz-parliament-*.webp`,
`media-generation-v10-hero-black-friday-*.webp`,
`media-generation-v10-hero-courthouse-*.webp`,
`media-generation-v10-mid-factory-*.webp`,
`media-generation-v10-mid-ship-*.webp`,
`media-generation-v10-mid-handshake-*.webp`,
`media-generation-v10-mid-tokyo-*.webp`,
`media-generation-v10-mid-tanks-*.webp`,
`media-generation-v10-mid-drone-*.webp`,
`media-generation-v10-mid-prison-*.webp`,
`media-generation-v10-mid-flags-*.webp`,
`media-generation-v10-mid-village-*.webp`,
`media-generation-v10-mid-shield-*.webp`.
The wide panoramas (2736x912 / 2352x1008 / 2240x1120) crop far
less vertically into the 3.3:1 slots than the old 1920x1280 art.

## 2. Champion-style in-scene data badges (new, copied from the winners)

Every winning page labels its scenes with a data badge
(e.g. 155 DRONES, GUILTY, +50% SEATS). v10 adds one to each of
the 10 mid cards, top right of the scene, red with white bold
text. Every label is a fact from that story's own headline/body:
#4 +20.1%, #5 $254M, #6 SIGNED, #7 2.9%, #8 $6BN,
#9 155 DRONES, #10 25 YEARS, #11 3 NATIONS, #12 17 KILLED,
#13 BY 2027. (Heroes already had scene badges in v9.)

## 3. Text density down (user point 1)

- Mid headlines now try 16pt first (was 15pt); 7 of 10 cards fit
  two lines at 16pt, #5/#11/#13 fall back to 15pt via the trial
  loop. All headlines still fit two lines.
- Mid bodies trimmed ~25% so second lines run short: #5 and #6
  are now one line, the other eight are two lines with a short
  second line. Facts unchanged, e.g. #4 "Factory profits rose
  20.1% in October, fastest in five months." -> "Factory profits
  rose 20.1% in October."; #8 "Five nations sign a $6bn order
  for 430+ combat vehicles." -> "Five nations order 430+ combat
  vehicles for $6bn."; #13 drops "30 June" (year kept in the
  badge and headline).

## 4. Map bigger and heavier (user point 2)

- Map 340x144 -> 360x150; pins r 7 -> 8, white outline 2 -> 3,
  numbers 8pt -> 9pt; land (233,224,196) -> (224,208,164) and
  sea (214,228,238) -> (190,214,232) for stronger land/sea
  contrast. Caption "pins 1-13 locate the pictured stories" kept.
- ALSO brief columns narrow 315 -> 305 to fit; 6 briefs that
  would truncate at 305 were trimmed with facts intact
  (#17 "share rigging" -> "rigging"; #18 "over" -> "for";
  #25 "to each child" -> "per child"; #29 "to consider
  quitting" -> "on quitting"; #34 "Wall Street" -> "Wall St";
  #36 "market-support pledge" -> "support pledge").
  All 24 ALSO briefs now fit one line (measured, 0 truncations).

## 5. Footer space accounting (no visible layout change)

The taller map costs 6px. The footer gives it back: ALSO gap
4 -> 2, DATE CHECK leading 13 -> 12, sign-off gap 8 -> 5.
Final y = 1022 (canvas 1024) on the first build.

## 6. Bug found and fixed while verifying: clipped sign-off

The first v10 build's sign-off line ("FRIDAY 27 NOVEMBER 2026 ·
ONE PAGE, ONE DAY") had its ink running to y=1028, 4px past the
canvas -- the y counter only tracks baseline advance, not ink
extent, so the `assert y <= H` passed while the glyphs were cut.
(Checked: v9 had the same latent clipping, lowest ink row 1023.)
Fixed by tightening three footer leadings 12 -> 11 (DATE CHECK,
LEFT OUT, Sources; 2 lines each = 6px back). Final y is now
1016 and the sign-off ink ends at row 1021, one row above the
bottom border, fully visible. The tighter footer leading is the
only visible difference in the footer.

## Verification

- Rendered twice from render_v10.py: byte-identical, both
  sha256 c58604b2a77d5f32e0bf90485713c372b6b3f4e8c7fd863239a3fd1c7cf3a6e3.
- entry_v10.png: 1024x1024, 573,145 bytes (< 1 MiB).
  Render log: `final y=1016 (canvas 1024)  stories=37 medium=10
  also=24 timeline=6`.
- Isolated grading rehearsal twice (unshare --net --mount --pid
  --fork --mount-proc, read-only repo bind at /bot, 1 CPU via
  taskset, ulimit -v 524288, timeout 60; script
  /tmp/rehearse-v10.sh): both exit 0; network connect raised
  OSError, touch /bot failed read-only; both outputs
  SHA-identical to entry_v10.png. The rehearsal staged a copy of
  the repo with its entry.png replaced by entry_v10.png -- the
  real repo's entry.png was NOT touched.
- Eyeballed the full page plus 2x crops of the heroes, the mid
  cards and the ALSO/map/footer block: all 37 stories present
  (heroes 1-3, mid 4-13, ALSO 14-37), no "..." cutoffs, no
  clipped illustration elements, all 10 mid badges legible, all
  map pins numbered and legible, sign-off fully visible.
- Pixel-level check: foot text ink rows end at 1021; rows
  1022-1023 are the intentional full-width page border.

## Files

- render_v10.py (from render_v9.py, changes above)
- entry_v10.png (573,145 bytes, sha256 c58604b2a77d5f32e0bf90485713c372b6b3f4e8c7fd863239a3fd1c7cf3a6e3)
- stories.json (mid bodies + 6 ALSO briefs trimmed; facts unchanged)
- stories_v9_backup.json (pre-v10 stories.json, for reference)
- assets/media-generation-v10-*.webp (13 new scene pictures)
- V10_CHANGES.md (this file)

Not done here (parent's job): GitHub upload (must overwrite the
repo's entry.png with entry_v10.png first), bundle, kit check,
submit, score check.
