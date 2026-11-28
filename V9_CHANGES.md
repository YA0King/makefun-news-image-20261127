# v9.1 changes (from v9, 2026-11-28 ~22:06 CST)

v9 was never submitted; the live leaderboard version is still v7
(975,354). v9.1 is the same file, entry_v9.png, re-rendered in
place after a text-only fix.

## Why: ALSO briefs truncated at the narrower width

v9 narrowed the ALSO columns 335 -> 315 to fit the bigger map.
4 of the 24 briefs lost a trailing word to "…" and the #11
mid-card body was also clipped to "with the …". The facts were
unchanged, but the meaning was visibly cut. Fix was to shorten
the copy (facts and order untouched) so every line fits whole.

## What changed (5 strings, all in stories.json)

1. **#18 CANBERRA**: "Two sanctioned over antisemitic attacks
   blamed on Iran" -> "Two sanctioned over antisemitic attacks
   tied to Iran" (keeps "tied to Iran"; 226.3px of 231.7px).
2. **#25 WASHINGTON**: "Musk pledges a SpaceX share for every
   child, yearly" -> "Musk pledges yearly SpaceX share to each
   child" (keeps "yearly" and "each child"). Note: the first
   attempt ("…for every child") still measured 221.8px vs 220.2px
   available and rendered "for every …", so it was shortened
   once more to the "to each child" wording (215.7px).
3. **#29 WASHINGTON**: "US pressed Venezuela, Iraq to consider
   quitting OPEC" -> "US pressed Venezuela, Iraq to consider
   quitting" (211.3px of 220.2px; the OPEC detail is dropped,
   the pressuring meaning is whole).
4. **#30 WASHINGTON**: "Storm leaves 750,000 without power;
   flights delayed" -> "Storm cuts power to 750,000; flights
   delayed" (keeps "flights delayed"; 197.4px of 220.2px).
5. **#11 CPTPP mid-card body**: "Members agreed in Hanoi to
   start accession talks with the UAE." -> "Members agreed in
   Hanoi to start UAE accession talks." (now fits the 2-line
   body cap whole, no "…").

Widths measured with the real fonts (LiberationSans 10pt,
head "N · PLACE: " in bold) before re-rendering.

## Verification (all passed)

- entry_v9.png: 1024x1024, 594,741 bytes (<= 1MiB),
  SHA-256 ff8b5edb05595ca5508e250326f33cbd063b4614fe6533ebeca19fb261c3f405
  (old v9 SHA 37a806cd69b04167f2003e5e35ca247847ba9f342cb95dd34f69009ebe48e41a
  superseded by this re-render).
- Two renders SHA-identical (deterministic).
- Isolation rehearsal twice exit 0 (unshare --net --mount --pid
  --fork --mount-proc, read-only repo bind at /bot, 1 CPU via
  taskset, ulimit -v 524288, timeout 60; script /tmp/rehearse_v91.sh):
  network connect to 1.1.1.1:443 raised OSError 101, touch /bot
  failed read-only, both outputs SHA-identical to entry_v9.png.
- Eyeballed the full page plus 2x crops of the ALSO block and
  the #11 card: all 5 fixed lines display whole with no "…",
  no overflow; the other 20 ALSO briefs, the other 12 mid cards,
  heroes, masthead, map and footer are unchanged (only the 5
  strings in stories.json were edited).

---

# v9 changes (from v8, 2026-11-28 ~22:05 CST)

v8 was never submitted; the live leaderboard version is still v7
(975,354). v9 is built to replace v7.

## What changed (3 items, per user feedback on v8)

1. **#9 and #12 pictures swapped for bright daytime versions**
   - #9 "155 drones hit Ukraine": night drone swarm ->
     `media-generation-mid-drone-day-...png` (one big quadcopter
     against a bright blue sky, city skyline below). Reads clearly
     even at card size.
   - #12 "Gunmen kill 17 villagers in Plateau state": dusk burning
     hut -> `media-generation-mid-village-day-...png` (daytime
     thatched village, one thick black smoke column, dirt road with
     villagers and a pickup). Reads clearly at card size.
   - Same cover_paste centre-crop cover-fit + LANCZOS, no stretch.

2. **Mid-card type one size bigger, card height unchanged (141px)**
   - Headline trial sizes 14/13/12 -> 15/14/13 (falls back if a
     headline needs 3 lines at the bigger size).
   - Body 12pt -> 13pt, leading 13 -> 14.
   - Scene height 66 -> 58px to make room; the card still ends at
     the same y, so the page layout below does not move.

3. **Map bigger, pins deeper**
   - Map 300x132 -> 340x144 (width +13%, height +9%, area +24%).
     Height is 144, not 150: v8's footer already ends at y=1023 of
     1024, and 150 would push the sign-off off the canvas. 144
     equals the ALSO text block height (12 rows x 12), so the
     footer does not move at all (verified: final y still 1023).
   - Pins: radius 5 -> 7, white outline width 1 -> 2, number 7pt
     -> 8pt, edge clamp 6 -> 8.
   - ALSO brief columns narrow 335 -> 315 to fit the wider map.

## Honest trade-offs (seen in the render)

- #9: the centre crop clips the top rotor discs of the big drone;
  the drone body and lower rotors are complete and dominant.
- #12: the centre crop keeps the huts and smoke column; the
  villagers on the road are tiny and partly cut at the bottom edge.
- ALSO briefs: 4 of 24 lose a trailing word to "…" at the narrower
  width (#18 Canberra "on Iran" -> "…", #25 Washington "yearly"
  -> "…", #29 Washington "quitting …" -> "consider …", #30
  Washington "flights delayed" -> "flights …"). Same stories,
  same order, still readable.
- The other 11 pictures, all news text, masthead, number strip,
  UTC bar, hero stories, DATE CHECK footer are unchanged.

## Verification (all passed)

- entry_v9.png: 1024x1024, 594,457 bytes (<= 1MiB),
  SHA-256 37a806cd69b04167f2003e5e35ca247847ba9f342cb95dd34f69009ebe48e41a.
- Two renders SHA-identical (deterministic).
- Isolation rehearsal twice exit 0 (unshare --net --mount --pid
  --fork --mount-proc, read-only repo bind at /bot, 1 CPU via
  taskset, ulimit -v 524288, timeout 60): network connect to
  1.1.1.1:443 raised OSError 101, touch /bot failed read-only,
  both outputs SHA-identical to entry_v9.png.
- Pixel diff v8 -> v9: 242,464 px changed, all inside the MORE
  cards zone (180,731 px: two swapped scenes + all 10 cards'
  bigger type and shorter scenes) and the ALSO zone (61,733 px:
  map rect 23,187 px + briefs columns shifted right 40px and
  narrowed). Above the MORE band (masthead/heroes/numbers/UTC):
  0 px. Footer zone: 0 px.
- Eyeballed the full page plus 3x crops of the #9 card, #12 card
  and the map: daytime pictures read at thumbnail size, bigger
  type is cleaner, all 13 map pins legible, no text overflow,
  no crop accidents beyond the two noted above.
