// Extrai packs/<pack> (LevelDB) -> packs-src/<pack>/*.json
// Use depois de editar o compêndio dentro do Foundry:
// copie a pasta do pack para ./packs/<pack> e rode `npm run unpack`.
import fs from "node:fs";
import path from "node:path";
import { extractPack } from "@foundryvtt/foundryvtt-cli";

const SRC = "packs";
const DEST = "packs-src";

const packs = fs
  .readdirSync(SRC, { withFileTypes: true })
  .filter((d) => d.isDirectory())
  .map((d) => d.name);

for (const name of packs) {
  console.log(`Extraindo ${name} ...`);
  await extractPack(path.join(SRC, name), path.join(DEST, name), { yaml: false, log: true });
}
console.log("Pronto.");
