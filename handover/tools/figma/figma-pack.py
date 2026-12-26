"""python3 figma-pack.py <screens.json from drive-ui.mjs> <out.svg>
Packs the screens as text inside an SVG. Upload the SVG with upload_assets (image/svg+xml) and figma-build.js reads it back from the text layers.
This moves 60 KB of layout into Figma without typing it into a tool call."""
import json,math,cv2,sys
from xml.sax.saxutils import escape
S=json.load(open(sys.argv[1]))
def r(v): return round(v,2) if isinstance(v,float) else v
def simp(p,eps=.6):
    if len(p)<3: return p
    a,b=p[0],p[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); m,mi=0,0
    for i in range(1,len(p)-1):
        d=abs((p[i][0]-a[0])*dy-(p[i][1]-a[1])*dx)/L if L>1e-6 else math.hypot(p[i][0]-a[0],p[i][1]-a[1])
        if d>m: m,mi=d,i
    return simp(p[:mi+1],eps)[:-1]+simp(p[mi:],eps) if m>eps else [a,b]
def c(i):
    o={k:r(v) for k,v in i.items() if k not in('items','paths') and (v not in(None,False,0) or k in('x','y'))}
    if 'items' in i: o['items']=[c(j) for j in i['items']]
    if 'paths' in i:
        x,y,W,H=i['clip']; P=[]
        for p in i['paths']:
            q=simp([tuple(z) for z in p]); run=[]
            for a,b in zip(q,q[1:]):
                sc=16; ok,p1,p2=cv2.clipLine((int(x*sc),int(y*sc),int(W*sc),int(H*sc)),(int(a[0]*sc),int(a[1]*sc)),(int(b[0]*sc),int(b[1]*sc)))
                if not ok:
                    if run: P.append(run); run=[]
                    continue
                p1=[p1[0]/sc,p1[1]/sc]; p2=[p2[0]/sc,p2[1]/sc]
                if run and abs(run[-1][0]-p1[0])<.2 and abs(run[-1][1]-p1[1])<.2: run.append(p2)
                else:
                    if run: P.append(run)
                    run=[p1,p2]
            if run: P.append(run)
        o['paths']=[' '.join(('M' if n==0 else 'L')+f' {a[0]:.1f} {a[1]:.1f}' for n,a in enumerate(q)) for q in P]
    return o
t=[]
for n,s in enumerate(S):
    j=json.dumps(dict(id=s['id'],name=s['name'],w=s['w'],h=s['h'],items=[c(i) for i in s['items']]),ensure_ascii=False,separators=(',',':')); t.append(f'<text x="0" y="{20+n*20}" font-family="Barlow" font-size="4">{escape(j)}</text>'); print(s['id'],len(j))
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">{"".join(t)}</svg>')
