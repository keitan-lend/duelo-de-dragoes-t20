// Compila packs-src/<pack>/*.json  ->  packs/<pack> (LevelDB)
// Uso: npm install && npm run pack
import fs from "node:fs";
import path from "node:path";
import { compilePack } from "@foundryvtt/foundryvtt-cli";

const SRC = "packs-src";
const DEST = "packs";

const packs = fs
  .readdirSync(SRC, { withFileTypes: true })
  .filter((d) => d.isDirectory())
  .map((d) => d.name);

fs.mkdirSync(DEST, { recursive: true });

for (const name of packs) {
  const out = path.join(DEST, name);
  fs.rmSync(out, { recursive: true, force: true });
  console.log(`Compilando ${name} ...`);
  await compilePack(path.join(SRC, name), out, { yaml: false, log: true });
}
console.log("Pronto.");
