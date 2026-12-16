// Scrive src/adventure.json nel compendio LevelDB packs/avventura, con la classic-level inclusa in Foundry.
// usage: node pack.cjs <cartella_modulo> <cartella_app_foundry>
const path = require("path"), fs = require("fs");
const [mod, app] = process.argv.slice(2);
const { ClassicLevel } = require(path.join(app, "node_modules", "classic-level"));
(async () => {
  const dir = path.join(mod, "packs", "avventura");
  if (fs.existsSync(dir)) throw new Error(`${dir} esiste già: rimuovilo prima di ricostruire`);
  const adv = JSON.parse(fs.readFileSync(path.join(mod, "src", "adventure.json"), "utf8"));
  const db = new ClassicLevel(dir, { valueEncoding: "json" });
  await db.put(`!adventures!${adv._id}`, adv);
  const back = await db.get(`!adventures!${adv._id}`);
  if (back.journal.length !== adv.journal.length) throw new Error("rilettura non coerente");
  await db.close();
  console.log("pack ok:", dir);
})().catch(e => { console.error(e); process.exit(1); });
