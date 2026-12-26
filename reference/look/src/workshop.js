// Make a tuktuk yours. No new models: every point on a tuktuk knows its own colour and what it is made of, so paint is a swap.
// Nothing here changes how it drives. The difference between tuktuks is the point of the game.
export const PAINTS = { paddy: ['Paddy', '#1c7a45'], taxi: ['Taxi', '#e3a51b'], river: ['River', '#1f5fa8'], brick: ['Brick', '#a4382c'], milk: ['Milk', '#e8e4d8'], coal: ['Coal', '#1a1c1f'], tea: ['Tea leaf', '#5b6b3a'], sky: ['Sky', '#86adc2'], rose: ['Rose', '#b9686f'], indigo: ['Indigo', '#2f3a66'], clay: ['Clay', '#93583d'], mint: ['Mint', '#86b8a0'] };
/** What can be painted. [colour in the model, what it is made of (roughness), darker cousins that follow along]. First the body, then the hood or roof. */
export const PARTS = { cng: [['#1c7a45', 0, ['#1b5a36']], ['#17231d', .74]], easybike: [['#b3261f', 0], ['#1f5f86', .46]], kaalipeeli: [['#15171a', .34, ['#1d1f22']], ['#e3a51b', 0]], chhakda: [['#b5291f', 0, ['#5b1512']], ['#1f7a6a', 0]], bangkok: [['#1c4fa3', 0], ['#e8b51e', .46]], keke: [['#e9b412', 0, ['#b98d10']], ['#17181a', .74]], mombasa: [['#1f5fa8', 0, ['#17406f']], ['#17181a', .74]], bajaj_et: [['#2a6fc2', 0, ['#1d4f8c']], ['#e8e7e1', .74]] };
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)/255), lum = (c) => c[0]*.3 + c[1]*.59 + c[2]*.11, near = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]) < .02;
/** picks: [body, hood], names from PAINTS or null to leave it as it came. Takes a few milliseconds. */
export function repaint(vehicle, picks) {
  const P = PARTS[vehicle.name]; for (const m of Object.values(vehicle.parts)) { const c = m.geometry.attributes.color, s = m.geometry.attributes._mat; if (!c || !s) continue; let o = m.geometry.userData.asBuilt; if (!o) { o = m.geometry.userData.asBuilt = new Float32Array(c.count*3); for (let i = 0; i < c.count; i++) o.set([c.getX(i), c.getY(i), c.getZ(i)], i*3); }
    for (let i = 0; i < c.count; i++) { const was = [o[i*3], o[i*3 + 1], o[i*3 + 2]]; let now = was; P.forEach(([hex, rough, kin = []], k) => { const to = picks?.[k] && PAINTS[picks[k]]; if (!to || (rough && Math.abs(s.getX(i) - rough) > .03)) return; const base = rgb(hex); if (near(was, base)) now = rgb(to[1]); else if (kin.some((h) => near(was, rgb(h)))) now = rgb(to[1]).map((v) => v*Math.min(1, lum(was)/lum(base))); }); c.setXYZ(i, ...now); }
    (c.isInterleavedBufferAttribute ? c.data : c).needsUpdate = true; }
  vehicle.picks = picks || null;
}
/** Words on the back, drawn by the browser, so every script joins its letters by itself. Changes one strip of the shared lettering sheet. */
export const SCRIPTS = { bn: '"Anek Bangla"', gu: '"Anek Gujarati"', th: '"Noto Sans Thai"', am: '"Noto Sans Ethiopic"', en: '"Barlow Condensed"' };
export const scriptOf = (t) => /[\u0980-\u09ff]/.test(t) ? 'bn' : /[\u0a80-\u0aff]/.test(t) ? 'gu' : /[\u0e00-\u0e7f]/.test(t) ? 'th' : /[\u1200-\u137f]/.test(t) ? 'am' : 'en';
export const tidy = (t) => [...String(t).replace(/[\u0000-\u001f\u200e\u200f\u202a-\u202e<>]/g, '').replace(/\s+/g, ' ').trimStart()].slice(0, 18).join('');
export async function letter(sheet, row, text, ink = '#f3d34a', shade = '#12161a') {
  const c = sheet.userData.canvas ||= (() => { const c = document.createElement('canvas'); c.width = sheet.image.width; c.height = sheet.image.height; const x = c.getContext('2d'); x.drawImage(sheet.image, 0, 0); sheet.userData.asBuilt = sheet.image; sheet.image = c; return c; })(), x = c.getContext('2d'), k = c.width/2048, X = 256*k, Y = row*128*k, W = 768*k, H = 128*k, f = SCRIPTS[scriptOf(text)];
  x.clearRect(X, Y, W, H); if (text) { let size = 100*k; await document.fonts.load(`800 ${size}px ${f}`, text).catch(() => {}); x.save(); x.beginPath(); x.rect(X, Y, W, H); x.clip(); x.textAlign = 'center'; x.textBaseline = 'middle'; do { x.font = `800 ${size}px ${f}, "Barlow Condensed", sans-serif`; size *= .94; } while (x.measureText(text).width > W*.95 && size > 20*k); x.lineJoin = 'round'; x.lineWidth = 7*k; x.strokeStyle = shade; x.strokeText(text, X + W/2 + 3*k, Y + H*.54 + 4*k); x.fillStyle = ink; x.fillText(text, X + W/2, Y + H*.54); x.restore(); } else x.drawImage(sheet.userData.asBuilt, X, Y, W, H, X, Y, W, H);
  sheet.needsUpdate = true;
}
