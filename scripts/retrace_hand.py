"""Filled-in sample sheets -> a hand.json that keeps the writer's real letter shapes.

Usage: python3 scripts/retrace_hand.py <out.json> <page photo>... [--drop '#1' '/0']
`hwplot learn` traces at 12 px/mm, which turned 2 mm letters jagged. This reads
the colour photo at 40 px/mm, smooths the strokes, sits every letter on the
baseline and turns blending off (averaging two samples mangled the m).
--drop leaves out a bad sample: the character, then 0 for the first box or 1.
"""
import sys,json,statistics as st_,cv2,numpy as np
sys.path.insert(0,__file__.rsplit("/scripts",1)[0] if "/scripts" in __file__ else ".")
argv=sys.argv[1:]
drops=argv[argv.index("--drop")+1:] if "--drop" in argv else []
if "--drop" in argv: argv=argv[:argv.index("--drop")]
OUT,PHOTOS=argv[0],argv[1:]
from hwplot import template as T, strokes as K
from scipy.ndimage import gaussian_filter1d
S=40
def warp(img):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    c,ids,_=cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(T.DICT),cv2.aruco.DetectorParameters()).detectMarkers(g)
    f={int(i):q.reshape(4,2).mean(0) for i,q in zip(ids.ravel(),c)}
    pg=max({i//4 for i in f},key=lambda p:sum(i//4==p for i in f))
    return pg,cv2.getPerspectiveTransform(np.float32([f[pg*4+k] for k in range(4)]),np.float32([T.marker_centres_mm()[k] for k in range(4)]))
def smooth(l):
    a=np.array(l,float)
    if len(a)<6: return a
    closed=np.hypot(*(a[0]-a[-1]))<3
    b=gaussian_filter1d(a,5,axis=0,mode='wrap' if closed else 'nearest')
    if not closed: b[0],b[-1]=a[0],a[-1]
    else: b=np.vstack([b,b[:1]])
    keep=cv2.approxPolyDP(np.float32(b).reshape(-1,1,2),0.7,False).reshape(-1,2)
    return keep
out={}
for fn in PHOTOS:
    img=cv2.imread(fn);pg,m=warp(img)
    for c in (c for c in T.cells() if c.page==pg):
        A=np.array([[S,0,-(c.x+1)*S],[0,S,-(c.y+1)*S],[0,0,1]],float)
        w,h=int((T.BOX_W-2)*S),int((T.BOX_H-2)*S)
        q=cv2.warpPerspective(img,A@m,(w,h),flags=cv2.INTER_CUBIC,borderValue=(255,)*3)
        r=cv2.GaussianBlur(q[:,:,2].astype(np.float32),(0,0),3.5)
        ink=cv2.GaussianBlur(r,(0,0),90)-r
        blue=cv2.GaussianBlur(q[:,:,0].astype(np.float32)-q[:,:,2],(0,0),3.5); blue-=np.median(blue)
        sig=np.clip(ink,0,None)+np.clip(blue,0,None)
        pk=np.percentile(sig,99.7); 
        mask=((sig>max(.42*pk,22)).astype(np.uint8))*255
        n,lab,st,_=cv2.connectedComponentsWithStats(mask)
        for i in range(1,n):
            if st[i,4]<60 or sig[lab==i].max()<.55*pk: mask[lab==i]=0
        # one blob at a time: a small round one is a dot, and only where a dot belongs
        ls=[];n,lab,st,cen=cv2.connectedComponentsWithStats(mask);blobs=[]
        for i in range(1,n):
            ext=max(st[i,2],st[i,3])/S
            if ext<0.75 and c.char not in "'\"":
                if c.char in 'ij.:;!?%ü÷¿¡' : blobs.append((sig[lab==i].max()*st[i,4],[(cen[i][0]-2,cen[i][1]-1),(cen[i][0]+2,cen[i][1]+1)]))
                continue
            t=K.trace(((lab==i)*255).astype(np.uint8),0.0)
            ls+=[l for l in t if K.length(l)>14] or t[:1]
        most={':':2,'%':2,'ü':2,'÷':2}.get(c.char,1)
        ls+=[d for _,d in sorted(blobs,reverse=True)[:most]]
        ls=[smooth(l) for l in ls]
        ls=[[[float(x)/S,float(y)/S-(T.BASELINE_FROM_TOP-1)] for x,y in l] for l in ls if len(l)]
        out.setdefault(c.char,[]).append({'strokes':ls,'width':0})
Y=lambda s:[p[1] for q in s['strokes'] for p in q];X=lambda s:[p[0] for q in s['strokes'] for p in q]
g=out
for d in sorted(drops,reverse=True): del g[d[0]][int(d[1:])]
g={k:[s for s in v if s['strokes']] for k,v in g.items()};g={k:v for k,v in g.items() if v}
H=lambda s:max(Y(s))-min(Y(s))
xh=st_.median(H(s) for k in 'acemnorsuvwxz' for s in g.get(k,[]));cap=st_.median(H(s) for k in 'ABDEFHKLMNRTUVXZ0123456789' for s in g.get(k,[]))
for k,most,least in (('l',1.05,1.0),('!',1.0,.8),('(',1.3,1),(')',1.3,1)):
    for s in g.get(k,[]):
        r=min(max(H(s),least*cap),most*cap)/H(s)
        s['strokes']=[[[p[0],p[1]*r] for p in q] for q in s['strokes']]
for k,ss in g.items():
    for s in ss:
        lo,hi=min(Y(s)),max(Y(s))
        if k in 'gpqy': d=-xh-lo
        elif k=='j': d=-1.45*xh-lo
        elif k in '-+=<>*÷±≤≥≠≈→←∞': d=-.45*cap-(lo+hi)/2
        elif k in '\'"^°²³': d=-cap-lo
        elif k==',': d=-.4-lo
        elif k==';': d=.7-hi
        elif k in '()[]$/': d=.15*cap-hi
        elif k=='_': d=.2-hi
        elif k=='¿' or k=='¡': d=.25*cap-hi
        else: d=-hi
        x0=min(X(s));s['strokes']=[[[p[0]-x0,p[1]+d] for p in q] for q in s['strokes']];s['width']=max(X(s))
style=dict(letter_gap=.13,word_space=.5,size_jitter=.04,baseline_jitter=.03,slant_jitter_deg=1.5,line_drift_deg=.6,wobble=.006,blend=False,slant_deg=0.0)
json.dump(dict(cap_height=cap,x_height=xh,style=style,glyphs=g),open(OUT,'w'));print(cap,xh,len(g))
