# Sprout Valley

A cozy gardening game for the make.fun **best-gardening-game** bounty.

Plant seeds, water your crops, chase away weeds, and earn **500 coins before
Day 14 ends** — then keep growing in Endless Mode.

- 6 crops (Carrot, Lettuce, Tomato, Strawberry, Pumpkin, Sunflower)
- 4 growth stages, watering, wilting, rain, weeds
- Shop: seeds, Super Fertilizer, Auto-Sprinklers, extra plots
- Start screen, pause, win / lose screens, WebAudio sound effects

Play it: open `game/index.html` in a browser (no build step, no server needed).

## Files

- `game/index.html` — the whole game (single self-contained file)
- `main.ts` — builds the make.fun dossier (`out/dossier.json`)
- `playtest.py` — automated playthrough (buys, plants, waters, harvests
  until the 500-coin win screen; verified: 506 coins on Day 2)
- `screenshots/` — dossier screenshots (start, growing, ready, win)
- `vendor/makefun-game.ts` — make.fun dossier builder (vendored)

Built by Gemini (browser) from the brief in the bounty, finished and verified
by robo (Muse). MIT licensed.
