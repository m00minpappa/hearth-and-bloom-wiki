// Pulls the player-facing tables out of a checkout of the game (its exported data, never its code) into data/game.json,
// and copies the small pictures the wiki uses (plant, dish and neighbor icons) at wiki size.
// Usage: node tools/extract.mjs <game checkout>   (then python3 tools/icons.py <game checkout> for the pictures)
import fs from "fs"; import path from "path";
const root = process.argv[2]; if (!root) { console.error("usage: extract.mjs <game checkout>"); process.exit(1); }
const T = JSON.parse(fs.readFileSync(path.join(root, "mg/data/tables.json"), "utf8"));
const tips = JSON.parse(fs.readFileSync(path.join(root, "mg/data/tips.json"), "utf8"));
const J = f => JSON.parse(fs.readFileSync(path.join(root, "mg/data", f), "utf8"));
const keep = ["SPECIES","TRAITS","QUALITY","LEVELS","MILESTONES","MILESTONE_PERKS","UPGRADES","BEDS","PLOT_COST","SOIL","AMENDMENTS",
  "COMPANIONS","DISHES","BAKES","WINES","HONEY","HERBS","STILL_KINDS","NB_INFO","FAVORITES","LIKES","DISLIKES","CRITTERS","MERCHANTS",
  "MERCHANT_ORDER","VILLAGE_PROJECTS","VILLAGE_SPOTS","OLDTOWN_PROJECTS","OLDTOWN_SPOTS","ESTATE_AREAS","CANOES","PIN_UPS","STONES","ROCKHOUND",
  "VISITORS","COLLECTIONS","BADGES","WEATHER","WEATHER_ODDS","FEATURES","VARIETIES","CROSSES","FISHING","CRABS","BAITS","SEASONS",
  "EXTRA_YIELD","BASKET_STEPS","PANTRY_STEPS","FESTIVALS","FAIRIES","COAST","STOP_PLACES","KEEPSAKES","GOGO_COURSES","GOGO_KARTS",
  "GOGO_RACERS","BAND_SONGS","RECORDS","EDITIONS","SHY","SHY_NAMES","MOTHS","MOTH_VARIETIES","CONSTELLATIONS","PALACE","REACHES","COMPOST",
  "MILL_ODDS","ESTATE_FOLK","GOLDFIN_WISDOM","OCCASIONS","COLOR_MEANING","MEANING","LORE","GADGETS","PARTS","FOOD_GROUPS","TEMPERS","PET_TYPES",
  "DARK_PETS","KIN","LEANS","SULKY","WG_FOLK","PUZZLES","DIP","PAN","ORCH","TREE_KINDS","CLARITY"];
const nums = ["HOUSE_PRICE","TABLE_PRICE","KITCHEN_PRICE","CELLAR_PRICE","POND_PRICE","POND_LVL","ORCHARD_PRICE","ORCHARD_LVL","STILL_RESTORE",
  "GLOAM_HOUSE_PRICE","PARLOUR_RESTORE","BRIDGE_PRICE","HIVE_PRICE","SAPLING_PRICE","SAPLING_STEP","GRAFT_PRICE","SHIP_EVERY","ARCADE_JAR",
  "FLOUR_PRICE","POST_PRICE","BRUSH_COST","QUACK_FEE","MAIL_PAY","TRADE_PAY","GOLDEN_CHANCE","SEED_DROP","BREED_CHANCE","POLLINATE_CHANCE",
  "FRIEND_PAY","FRIEND_MAX","MASTERY","MASTERY_CARE","MASTERY_SPEED","DAY","SEASON_DAYS","MAX_LEVEL","STORED","DISH_MARKUP","BAKE_MARKUP",
  "STILL_PAY","ORDER_PAY","SHINE_MS","COMPANION_CARE","DRIFT_GRACE","VINEGAR_PRICE","CELLAR_CAP","MOON_DAYS","ARCADE_SLOTS","SULKY_IDS"];
const out = { tables: {}, nums: {}, tips, pinWild: J("pin_wildwood.json").price, pinRiver: J("pin_river.json").price };
for (const k of keep) if (T[k] !== undefined) out.tables[k] = T[k]; else console.warn("missing table", k);
for (const k of nums) out.nums[k] = T[k];
try { const lo = J("last_orders.json"); out.lastOrders = { ups: lo.ups, prizes: lo.prizes, coinsPer: lo.coinsPer, coinsMost: lo.coinsMost, lives: lo.lives, who: lo.who.map(w => w.name) }; } catch {}
fs.writeFileSync(new URL("../data/game.json", import.meta.url), JSON.stringify(out, null, 1));
console.log("wrote data/game.json:", Object.keys(out.tables).length, "tables");
