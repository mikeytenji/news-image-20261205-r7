import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, isAbsolute, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

// Copy-gate: this file only copies the committed entry.png byte-for-byte.
// It never renders, never spawns render.py, and never writes into the bot dir.
const botDir = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) {
  console.error("MAKEFUN_OUTPUT_DIR is not set");
  process.exit(1);
}
const targetDir = isAbsolute(outDir) ? outDir : resolve(botDir, outDir);
mkdirSync(targetDir, { recursive: true });
const src = join(botDir, "entry.png");
const dst = join(targetDir, "entry.png");
if (!existsSync(src)) {
  console.error("entry.png not found in bot directory");
  process.exit(1);
}
copyFileSync(src, dst);
console.log("copied entry.png to " + dst);
