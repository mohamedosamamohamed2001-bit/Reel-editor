import numpy as np, sys
from PIL import Image
from scipy.ndimage import shift, uniform_filter, uniform_filter1d
w=np.array(Image.open('work/crop/cms_warp.png')).astype(np.float32)
y1,x0,x1=155,105,880
def liney(xx):
    col=w[30:100,xx-2:xx+3].mean(axis=(1,2)); return 30+int(col.argmin())
yl,yr=liney(x0-4),liney(x1+4)
Lp=w[:y1+10,x0-8:x0-2].mean(axis=1); Rp=w[:y1+10,x1+2:x1+8].mean(axis=1)
o=w.copy(); n=x1-x0
for i in range(n):
    t=i/(n-1)
    pr=shift(Rp,((yl-yr)*(1-t),0),order=1,mode='nearest'); pl=shift(Lp,(-(yl-yr)*t,0),order=1,mode='nearest')
    o[:y1,x0+i]=(pl*(1-t)+pr*t)[:y1]
f=14
for i in range(f):
    a=(i+1)/(f+1); o[y1-f+i,x0:x1]=o[y1-f+i,x0:x1]*(1-a)+w[y1-f+i,x0:x1]*a
ya,yb,xa,xb=72,212,255,900
top=uniform_filter1d(o[ya-6:ya,xa:xb].mean(axis=0),41,axis=0); bot=uniform_filter1d(o[yb:yb+6,xa:xb].mean(axis=0),41,axis=0)
s=np.linspace(0,1,yb-ya)[:,None,None]
base=top[None]*(1-s)+bot[None]*s
reg=o[ya:yb,xa:xb]
a=np.ones((1,xb-xa,1)); f=24; a[0,:f,0]=np.linspace(0,1,f); a[0,-f:,0]=np.linspace(1,0,f)
o[ya:yb,xa:xb]=reg*(1-a)+base*a
rng=np.random.default_rng(1); o[ya:yb,xa:xb]+=rng.normal(0,1.2,o[ya:yb,xa:xb].shape)*a
Image.fromarray(np.rot90(o.clip(0,255).astype(np.uint8),1)).save('work/crop/cms.jpg',quality=95)
Image.fromarray(o[:300,0:1000].clip(0,255).astype(np.uint8)).save('/tmp/claude-0/s/596653622140/scratchpad/cms_edge.jpg')
