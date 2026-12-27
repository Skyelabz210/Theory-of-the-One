// app_probe.mjs -- the app's own house code (houses_probe.mjs, a copy of houses.js with the clocks supplied by the caller).
// Floating point (IEEE 754) baseline. Usage:  node app_probe.mjs cases.json out.json
//   cases = [{id, ramc_deg, eps_deg, lat_deg}]; out = {id: {system: [12 cusp longitudes in degrees] | {error}}}
import fs from 'node:fs';
import * as hs from './houses_probe.mjs';
const cases = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const fns = { placidus: hs.placidusCusps, regiomontanus: hs.regiomontanusCusps, koch: hs.kochCusps, campanus: hs.campanusCusps,
  alcabitius: hs.alcabitiusCusps, topocentric: hs.topocentricCusps, morinus: hs.morinusCusps, meridian: hs.meridianCusps };
const out = {};
for (const c of cases) {
  hs.setOverride(c.ramc_deg, c.eps_deg);
  out[c.id] = {};
  for (const [name, fn] of Object.entries(fns)) {
    try { out[c.id][name] = fn(2451545.0, 2451545.0, c.lat_deg, 0); } catch (e) { out[c.id][name] = { error: String(e && e.name || e) + ': ' + String(e && e.message || e) }; }
  }
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
