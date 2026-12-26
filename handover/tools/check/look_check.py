"""Puts game pictures on one sheet and says which ones drift from the look.
  python3 look_check.py sheet.jpg [--ref reference.png] [--rain] [--cols 3] shot1.png shot2.png ...
warmth = mean red / mean blue of the whole picture. warm and cool = the same for the warmest and the coolest third of it:
a good warm picture holds both, a filtered one is warm all over. light = brightness 0..255. white, black = share of blown and crushed pixels.
colour = mean saturation 0..255. sharp = fine detail, only useful between versions of the same picture.
--rain judges by the rain look instead of the warm one. Needs opencv-python and numpy."""
import sys,os
def main(a):
    if len(a)<2 or a[0] in('-h','--help'): print(__doc__); return 1
    import cv2,numpy as np
    out=a.pop(0); ref=None; rain=False; cols=3; files=[]
    while a:
        x=a.pop(0)
        if x=='--ref': ref=a.pop(0)
        elif x=='--rain': rain=True
        elif x=='--cols': cols=int(a.pop(0))
        else: files.append(x)
    lim=dict(warmth=(.92,1.22),light=(85,170),colour=(15,110)) if rain else dict(warmth=(1.03,1.42),warm=(1.33,2.6),cool=(.60,1.18),light=(125,188),colour=(52,95)); cells=[]; bad=0
    for f in ([ref] if ref else [])+files:
        i=cv2.imread(f)
        if i is None: print(f'{f}: cannot be read'); bad+=1; continue
        m=i.reshape(-1,3).mean(0); g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)
        b=cv2.resize(i,(48,27),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(float); q=np.sort(b[:,2]/np.maximum(b[:,0],1)); t=len(q)//3
        v=dict(warmth=m[2]/max(m[0],1),warm=q[-t:].mean(),cool=q[:t].mean(),light=.114*m[0]+.587*m[1]+.299*m[2],white=(i.min(2)>250).mean()*100,black=(i.max(2)<8).mean()*100,colour=cv2.cvtColor(i,cv2.COLOR_BGR2HSV)[:,:,1].mean(),sharp=cv2.Laplacian(cv2.resize(g,(960,int(960*g.shape[0]/g.shape[1])),interpolation=cv2.INTER_AREA),cv2.CV_32F).std())
        n=[]
        for k,(lo,hi) in lim.items():
            if v[k]<lo: n.append({'warmth':'too cold','warm':'no warm side','cool':'cool side too blue','light':'too dark','colour':'too grey'}[k])
            if v[k]>hi: n.append({'warmth':'too yellow','warm':'warm side too orange','cool':'no cool side','light':'too bright','colour':'too strong'}[k])
        if v['white']>1: n.append('blown whites')
        if v['black']>3: n.append('crushed blacks')
        isref=f==ref; bad+=bool(n) and not isref; name=os.path.splitext(os.path.basename(f))[0]
        print(f"{'ref ' if isref else '    '}{name:22s} warmth {v['warmth']:.2f} (warm {v['warm']:.2f}, cool {v['cool']:.2f})  light {v['light']:3.0f}  white {v['white']:.1f}%  black {v['black']:.1f}%  colour {v['colour']:3.0f}  sharp {v['sharp']:4.1f}  {'reference' if isref else ', '.join(n) or 'ok'}")
        c=cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA); t=('reference' if isref else name)+f"  {v['warmth']:.2f}"; cv2.rectangle(c,(0,332),(640,360),(18,18,18),-1); cv2.putText(c,t,(10,351),cv2.FONT_HERSHEY_SIMPLEX,.55,(235,235,235),1,cv2.LINE_AA); cells.append(c)
    if not cells: return 1
    while len(cells)%cols: cells.append(np.zeros_like(cells[0]))
    cv2.imwrite(out,np.vstack([np.hstack(cells[k:k+cols]) for k in range(0,len(cells),cols)]),[1,90]); print(f'{out}: {len(files)} pictures, {bad} to look at'); return 0
if __name__=='__main__': sys.exit(main(sys.argv[1:]))
