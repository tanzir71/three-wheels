// Numbers and names the way they are shown, and the menu words in the chosen language.
import { PLACES, placeName } from './fares.js'; import { REGIONS, NATIVE } from './regions.js';
export const cfg = { miles: false, lang: 'en' }; import BN from './bn.js'; export { BN };
export const t = (s) => cfg.lang === 'bn' && BN[s] || s;
export const speed = (kmh) => cfg.miles ? kmh*.6214 : kmh, unit = () => cfg.miles ? 'mph' : 'km/h';
export const dist = (m) => { if (cfg.miles) { const mi = m/1609.34; return mi < .19 ? Math.round(m*1.0936/10)*10 + ' yd' : mi.toFixed(1) + ' mi'; } return m < 950 ? (m < 100 ? Math.max(0, Math.round(m/5)*5) : Math.round(m/50)*50) + ' m' : (m/1000).toFixed(1) + ' km'; };
export const km = (m) => cfg.miles ? (m/1609.34).toFixed(1) + ' mi' : (m/1000).toFixed(1) + ' km';
export const money = (region, n) => PLACES[region].money + ' ' + n; 
export const time = (s, n = 3) => { s = Math.max(0, s); const m = Math.floor(s/60), r = s - m*60; return String(m).padStart(2, '0') + ':' + r.toFixed(n).padStart(n ? 3 + n : 2, '0'); };
export const diff = (s, n = 2) => (s < 0 ? '−' : '+') + Math.abs(s).toFixed(n);
/** node is a place in this region, a pass mouth ('>east') or the end of a side track ('~1') */
export const spot = (region, node) => placeName(region, node), local = (region, node) => NATIVE[region]?.[node] || '';
export const title = (region) => REGIONS[region].title;
