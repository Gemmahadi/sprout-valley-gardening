// main.ts — assembles the Graft & Bloom entry for make.fun
// "Make the best gardening game" (best-gardening-game-20261201-2200).
//
// Run it with Node 22+ and nothing else installed:
//   MAKEFUN_OUTPUT_DIR=out node main.ts
//
// It builds a clean output directory in three moves:
//   1. clear the entries inside the target dir (never the dir itself:
//      the grader mounts /output, owned by root, and removing it fails
//      with EACCES — the run exits 1),
//   2. copy game/ and screenshots/ into it verbatim,
//   3. write dossier.json from the finished output using the kit's
//      buildDossier, with the bounty family's caps (4 screenshots,
//      256 KiB each, game under 993 files / 48 MiB).
import { cpSync, mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { buildDossier } from './vendor/makefun-game.ts';

// This repo's own folder, so paths never depend on the caller's cwd.
const repoRoot = fileURLToPath(new URL('.', import.meta.url));

// Output goes to $MAKEFUN_OUTPUT_DIR, or ./out when it is unset.
const target = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? join(repoRoot, 'out'));

function assemble() {
  mkdirSync(target, { recursive: true });
  // Clear only what is inside the target: the grader's /output is a mount
  // point owned by root, so rmSync on the directory itself fails EACCES.
  for (const entry of readdirSync(target)) {
    rmSync(join(target, entry), { recursive: true, force: true });
  }

  cpSync(join(repoRoot, 'game'), join(target, 'game'), { recursive: true });
  cpSync(join(repoRoot, 'screenshots'), join(target, 'screenshots'), {
    recursive: true,
  });

  const dossier = buildDossier(target, {
    text_max_bytes: 163840,
    screenshots: { max: 4, max_bytes: 262144 },
    game_max_files: 993,
    game_max_bytes: 50331648,
  });
  writeFileSync(join(target, 'dossier.json'), dossier);
}

assemble();
console.log(`Graft & Bloom -> ${target}`);
