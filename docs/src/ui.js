// Shows the menus. A screen is a function in screens.js that returns kit shapes; this file scales it, draws it once, and turns taps, keys and gamepad into its `act` words.
import { svg } from './draw.js';
import { SCREENS } from './screens.js';
import { t } from './words.js';
const css = `html,body{margin:0;background:#0b1013;height:100%;overflow:hidden;overscroll-behavior:none;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
body>canvas{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;display:block}
#hud,#ui{position:fixed;top:0;bottom:0;left:env(safe-area-inset-left);right:env(safe-area-inset-right);font-family:"Barlow Condensed","Anek Bangla","Anek Gujarati","Noto Sans Thai","Anek Devanagari",Menbere,sans-serif}
#hud{pointer-events:none}#ui{display:none}#ui.solid{background:#0b1216;left:0;right:0}#ui svg,#hud svg{display:block;overflow:visible}
#ui .b,#hud .b{cursor:pointer;outline:0}#hud .b{pointer-events:auto}#hud .b:hover .btn{fill:#2a3d47}#ui .b:hover .btn{fill:#2a3d47}#ui .b:hover .go{fill:#ffd25c}#ui .b:active .btn{fill:#33434b}.keys #ui .b:focus .btn{fill:#527080}.keys #ui .b:focus .go{fill:#ffe49a}
#wm{position:fixed;right:max(24px,calc(env(safe-area-inset-right) + 14px));bottom:16px;font:600 14px Barlow,sans-serif;color:#f9faf7;opacity:.62;pointer-events:none;z-index:10;text-shadow:0 1px 2px #0710148c}
.phone #wm{right:max(14px,env(safe-area-inset-right));bottom:9px;font-size:10px}
#turn{position:fixed;inset:0;background:#0b1216;color:#f9faf7;display:none;z-index:9;place-content:center;text-align:center;font:700 26px "Barlow Condensed","Anek Bangla",sans-serif}
.upright #turn{display:grid}
.n{position:absolute;white-space:nowrap;color:#f9faf7;line-height:1;text-shadow:0 1px 2px #071014bf,0 1px 5px #07101466;font-variant-numeric:tabular-nums}
.pad{position:absolute;pointer-events:auto;touch-action:none}
#type{position:fixed;font:700 22px "Barlow Condensed","Anek Bangla","Anek Gujarati","Noto Sans Thai","Anek Devanagari",Menbere,sans-serif;background:#24353f;color:#f9faf7;border:0;outline:0;box-sizing:border-box;z-index:6;user-select:text;-webkit-user-select:text}`;
export class UI {
  constructor(G) { this.G = G; const st = document.createElement('style'); st.textContent = css; document.head.append(st); const mk = (id, h = '') => { const d = document.createElement('div'); d.id = id; d.innerHTML = h; document.body.append(d); return d; }; this.hud = mk('hud'); this.el = mk('ui'); mk('wm', 'tanziro.com'); this.turn = mk('turn', 'Turn your phone sideways'); this.name = null; this.size();
    this.el.addEventListener('click', (e) => { const b = e.target.closest?.('.b'); if (b?.dataset.act) { document.body.classList.remove('keys'); this.go(b.dataset.act, e, b); } }); }
  /** One scale for everything: 1600 x 900 on a desk, 390 high on a phone held sideways. Wider windows get more room in the middle. */
  size() { const w = innerWidth, h = innerHeight, touch = matchMedia('(pointer:coarse)').matches; this.ph = touch && Math.min(w, h) < 560; const cs = getComputedStyle(this.hud), W = w - (parseFloat(cs.left) || 0) - (parseFloat(cs.right) || 0); this.k = this.ph ? h/390 : Math.min(W/1600, h/900); this.W = Math.round((this.ph ? W : W)/this.k); this.H = Math.round(h/this.k); document.body.classList.toggle('phone', this.ph); document.body.classList.toggle('upright', touch && h > w*1.05 && Math.min(w, h) < 560); this.turn.textContent = t('Turn your phone sideways'); this.G.hud?.layout(); if (this.name) this.draw(); }
  show(name, data) { this.name = name; this.data = data || {}; this.focus = null; this.el.style.display = 'block'; this.draw(); this.G.hud?.show(false); }
  hide() { this.name = null; this.el.style.display = 'none'; this.el.innerHTML = ''; this.field?.remove(); this.field = null; this.G.hud?.show(true); }
  draw() { if (!this.name) return; const had = document.activeElement?.closest?.('#ui') ? document.activeElement.dataset.act : null, f = SCREENS[this.name], c = { W: this.W, H: this.H, ph: this.ph, G: this.G, S: this.G.S, d: this.data }, items = f(c); this.el.classList.toggle('solid', !!f.solid); this.el.innerHTML = svg(items, this.W, this.H); const s = this.el.firstChild; s.setAttribute('width', this.W*this.k); s.setAttribute('height', this.H*this.k); const b = had && this.el.querySelector(`[data-act="${CSS.escape(had)}"]`); b?.focus(); f.after?.(c, this); }
  go(a, e, b) { const [k, ...r] = a.split(':'); this.G.act[k]?.(...r); }
  get list() { return [...this.el.querySelectorAll('.b[data-act]')].filter((b) => b.dataset.act).map((b) => { const [x, y, w, h] = b.dataset.hit.split(',').map(Number); return { b, x: x + w/2, y: y + h/2, w, h }; }); }
  /** arrow keys and gamepad: jump to the nearest thing that way */
  move(dx, dy) { document.body.classList.add('keys'); const L = this.list; if (!L.length) return; const at = L.find((o) => o.b === document.activeElement); if (!at) { (L.find((o) => o.b.dataset.go) || L[0]).b.focus(); return; } let best, bs = 1e9; for (const o of L) { if (o === at) continue; const u = (o.x - at.x)*dx + (o.y - at.y)*dy, v = Math.abs((o.x - at.x)*dy) + Math.abs((o.y - at.y)*dx), over = dy ? Math.max(0, v - at.w/2 - o.w/2) : Math.max(0, v - at.h/2 - o.h/2); if (u < 4) continue; const s = u + over*3 + v*.3; if (s < bs) { bs = s; best = o; } } best?.b.focus(); }
  press() { const b = document.activeElement?.closest?.('.b'); if (b) { const a = b.dataset.act; this.go(a, null, b); } else { const g = this.list.find((o) => o.b.dataset.go); if (g) this.go(g.b.dataset.act, null, g.b); } }
}
