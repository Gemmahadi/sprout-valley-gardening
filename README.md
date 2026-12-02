# Graft & Bloom — Botanical Alchemy

A cozy cross-breeding gardening game for the make.fun
**best-gardening-game** bounty.

Grow crops, splice them into exotic hybrids, fill your Botanical
Almanac and fulfil Guild contracts to win the Grand Botanical Expo:
discover **8 hybrids** and complete **3 contracts before Day 14 ends**
— then keep growing in Endless Mode.

- 6 base crops (Carrot, Lettuce, Tomato, Strawberry, Pumpkin, Sunflower)
- 12 hybrids across 2 tiers (Tier 2 needs a Sunflower or Strawberry nearby)
- 18-species Almanac with a Cross-Breeding Guide
- Guild Contracts that pay out on harvest (60–150 coins)
- "New Hybrid Discovered!" splash: big plant art + the cross diagram (A + B → hybrid)
- 4 growth stages, watering, wilting, rain, weeds, fertiliser, sprinklers, extra plots
- Start screen, pause, win / lose screens, WebAudio sound effects

Play it: open `game/index.html` in a browser (no build step, no server needed).

## Files

- `game/index.html` — the whole game (single self-contained file)
- `main.ts` — builds the make.fun dossier (`out/dossier.json`)
- `playtest.py` — automated playthrough (verified: win on Day 2,
  9 hybrids, 3 contracts, 0 JS errors)
- `screenshots/` — dossier screenshots (start, splash, ready, win)
- `vendor/makefun-game.ts` — make.fun dossier builder (vendored)

Built fresh in-session by robo (Muse) with a polish pass for the
hybrid-discovery splash. MIT licensed.
