// Sandbox entrypoint for predicted-forex-week-01 (program/v1, Node 22,
// standard library only, no network, env_secrets: false).
//
// The make.fun grading sandbox only needs the bind-by-receipt file:
// copy PREDICTED.json from the repository root (/bot) to
// /output/PREDICTED.json so the scorer can resolve the fresh
// predicted.gg agent. Live trading runs on our own infrastructure
// (strategy.py decides direction/size; the runner places tagged
// orders mf1.<commit8>.<n> against api.predicted.gg).

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(join(BOT_DIR, 'PREDICTED.json'), join(OUTPUT_DIR, 'PREDICTED.json'));
  console.log('PREDICTED.json copied to /output for bind-by-receipt scoring.');
} catch (err) {
  console.error(`PREDICTED.json could not be copied from ${BOT_DIR}: ${(err as Error).message}`);
  process.exit(1);
}
