"""python3 draw_maps.py <world folder> <out folder>   The dark relief map behind the interface, one per region, 1200 x 1200, and the road lines as numbers."""
import sys, json, numpy as np, cv2, os
w, out = sys.argv[1:3]; O = {}
for n in sorted(os.listdir(w)):
    J = json.load(open(f'{w}/{n}/world.json')); h = np.fromfile(f'{w}/{n}/height.bin', '<u2').reshape(1025, 1025).astype(np.float32); lo, hi = J['height']; h = lo+h/65535*(hi-lo); m = cv2.imread(f'{w}/{n}/mask.png'); S = 1200; h = cv2.resize(h, (S, S), interpolation=cv2.INTER_CUBIC); m = cv2.resize(m, (S, S), interpolation=cv2.INTER_LINEAR).astype(np.float32)/255
    gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 1.2), 2*J['extent']/S); s = np.clip(.62+.55*(gx*.8+gy*.6)*1.5, .25, 1.25)[..., None]; base = np.float32([58, 50, 38]); c = base*(1+.9*np.float32([.55, .95, .45])*m[..., 1:2])*(1+.35*m[..., 2:3]); c = c*s+6
    if J['water'] is not None and n == 'haor': wt = np.clip((J['water']+.05-h)/.4, 0, 1)[..., None]; c = c*(1-wt)+np.float32([58, 44, 24])*wt
    if n == 'kutch': c = c+np.float32([58, 60, 58])*m[..., 2:3]*.55
    st = 20 if hi-lo > 30 else 1e9
    if st < 1e9: q = np.abs(((h/st) % 1)-.5); g2 = np.hypot(*np.gradient(h/st)); ln = np.clip(1-(0.5-q)/np.maximum(g2, 1e-3), 0, 1)[..., None]; c = c*(1-.10*ln)+np.float32([120, 118, 100])*.10*ln
    yy, xx = np.mgrid[0:S, 0:S]/S-.5; v = np.clip((np.maximum(np.abs(xx), np.abs(yy))-.36)/.14, 0, 1); v = (v*v*(3-2*v))[..., None]; c = c*(1-v)+np.float32([22, 18, 11])*v; cv2.imwrite(f'{out}/map_{n}.jpg', np.clip(c, 0, 255).astype(np.uint8), [1, 88])
    E = J['extent']; L = lambda r: dict(a=r['a'], b=r['b'], m=round(r['length']), p=[round((v/100+E)/(2*E), 4) for i in range(0, len(r['pts'])//3, 6) for v in (r['pts'][i*3], r['pts'][i*3+2])]); O[n] = dict(extra=[L(r) for r in J.get('extra', [])], km=round(sum(r['length'] for r in J['roads'])/1000, 1), nodes={k: [round((v[0]+E)/(2*E), 4), round((v[1]+E)/(2*E), 4)] for k, v in J['nodes'].items()}, roads=[L(r) for r in J['roads']])
json.dump(O, open(f'{out}/maps.json', 'w'), separators=(',', ':')); print({k: v['km'] for k, v in O.items()})
