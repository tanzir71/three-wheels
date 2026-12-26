"""python3 fetch_assets.py <cache folder> <reference/look/tex>
Downloads the CC0 scans and skies, and packs them small: <name>.webp colour, <name>_n.webp = slope x, slope y, roughness. Skies get the warm step and are stored as display colour."""
import sys, os, json, urllib.request, cv2, numpy as np
cache, out = sys.argv[1:3]; os.makedirs(cache, exist_ok=True); os.makedirs(out, exist_ok=True)
UA = {'User-Agent': 'ThreeWheels asset fetch'}
def get(u, f):
    f = f'{cache}/{f}'
    if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read())
    return f
TEX = dict(gravel='gravel_road', clay='brown_mud_03', litter='forest_leaves_03', grass='grass_path_2', mud='muddy_tracks', cracked='mud_cracked_dry_03', laterite='red_laterite_soil_stones', redmud='red_dirt_mud_01', dry='withered_grass', rocky='rocky_trail', basalt='dark_rock', mossrock='mossy_rock', lime='marble_cliff_01', asphalt='asphalt_04', sand='coast_sand_01', bark='bark_willow', plaster='clay_plaster', thatch='thatch_roof_angled')
SKY = dict(rain='kloofendal_overcast_puresky', haor='kloofendal_48d_partly_cloudy_puresky', mist='kloofendal_28d_misty_puresky', kutch='syferfontein_18d_clear_puresky', kenya='kloofendal_38d_partly_cloudy_puresky', simien='drakensberg_solitary_mountain_puresky')
info = json.load(open(out+'/tex.json')) if os.path.exists(out+'/tex.json') else {}
S = 1024
for n, a in TEX.items():
    try:
        J = json.load(open(get(f'https://api.polyhaven.com/files/{a}', a+'.json'))); k = lambda *q: next(J[x]['1k']['jpg']['url'] for x in q if x in J)
        c = cv2.imread(get(k('Diffuse', 'diff', 'Color', 'coll1', 'col_1', 'col1', 'col_01'), a+'_d.jpg')); nm = cv2.imread(get(k('nor_gl'), a+'_n.jpg')); r = cv2.imread(get(k('Rough', 'rough', 'arm', 'ARM'), a+'_r.jpg')); r = r[..., 1]
        c = cv2.resize(c, (S, S), interpolation=cv2.INTER_AREA); mean = c.reshape(-1, 3).mean(0)[::-1]/255; lo = cv2.GaussianBlur(c.astype(np.float32), (0, 0), S/7, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT); c = np.clip(c.astype(np.float32)*(.35+.65*(c.reshape(-1, 3).mean(0)/np.maximum(lo, 1))), 0, 255).astype(np.uint8)
        cv2.imwrite(f'{out}/{n}.webp', c, [cv2.IMWRITE_WEBP_QUALITY, 82]); m = cv2.resize(nm, (512, 512), interpolation=cv2.INTER_AREA); m = np.dstack([cv2.resize(r, (512, 512), interpolation=cv2.INTER_AREA), m[..., 1], m[..., 2]]); cv2.imwrite(f'{out}/{n}_n.webp', m, [cv2.IMWRITE_WEBP_QUALITY, 88]); info[n] = dict(asset=a, mean=[round(float(x), 4) for x in mean]); print(n, a, info[n]['mean'], flush=True)
    except Exception as e: print('FAILED', n, a, repr(e))
def film(x): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14), 0, 1)**(1/1.0)
for n, a in SKY.items():
    try:
        J = json.load(open(get(f'https://api.polyhaven.com/files/{a}', a+'.json'))); h = cv2.imread(get(J['hdri']['2k']['hdr']['url'], a+'.hdr'), cv2.IMREAD_UNCHANGED)[..., ::-1]; H, W = h.shape[:2]; L = h @ np.float32([.21, .72, .07]); b = cv2.GaussianBlur(np.minimum(L, 400), (0, 0), 6); b[H//2:] = 0; iy, ix = np.unravel_index(b.argmax(), b.shape); el = 90-180*(iy+.5)/H; h = np.roll(h, W//2-ix, 1)     # sun to the centre column
        yy, xx = np.mgrid[0:H, 0:W]; lat = (.5-(yy+.5)/H)*np.pi; lon = ((xx+.5)/W-.5)*2*np.pi; se = np.radians(el); cosd = np.sin(lat)*np.sin(se)+np.cos(lat)*np.cos(se)*np.cos(lon); near = np.clip(.5+.5*np.cos(lon)*np.cos(lat)+.0, 0, 1)**2
        warm = n != 'rain'; top = h[:H//2]; ex = .36/np.median(L[:H//2]) if not warm else .30/np.median(L[:H//2]); x = h*ex
        if warm:
            blue = np.clip((x[..., 2]-x[..., 0])/np.maximum(x[..., 2], 1e-4), 0, 1); g = x @ np.float32([.3, .59, .11]); m = (blue*(.10+.62*near))[..., None]; x = x*(1-m)+g[..., None]*np.float32([1.05, 1.0, .93])*m; x = x*(np.float32([1.10, 1.0, .84])*near[..., None]+np.float32([.98, 1.0, 1.04])*(1-near[..., None])); cd = np.clip(cosd, 0, 1); x += np.float32([1.0, .82, .56])*(.16*cd[..., None]**7+.42*cd[..., None]**40)
        else: g = x @ np.float32([.3, .59, .11]); x = x*.45+g[..., None]*np.float32([.95, 1.0, 1.06])*.55
        y = film(np.minimum(x, 30)*(1.0 if warm else .92))**(1/2.2); y = np.clip(y*(.985 if warm else .93), 0, 1); hz = y[int(H*.485):int(H*.497)].mean(0); hz = hz[None, :]; hz = cv2.GaussianBlur(np.tile(hz, (3, 1, 1)).reshape(3, W, 3).astype(np.float32), (0, 0), 40)[1]
        y[int(H*.497):] = hz[None]*np.float32([.80, .82, .84]); cv2.imwrite(f'{out}/sky_{n}.webp', (y[..., ::-1]*255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88]); q = lambda z: [round(float(v), 3) for v in z]; info['sky_'+n] = dict(asset=a, sun_height=round(float(el), 1), horizon_sun=q(hz[W//2]), horizon_back=q(hz[0]), zenith=q(y[:H//8].reshape(-1, 3).mean(0))); print(n, info['sky_'+n], flush=True)
    except Exception as e: print('FAILED', n, a, repr(e))
json.dump(info, open(out+'/tex.json', 'w'), indent=1)
