import numpy as np
from collections import defaultdict
import math
def pack(ms):
    regions=defaultdict(list)
    for m in ms:
        for _,c,uv,tag,g in m.f:regions[c].extend(uv)
    rect={}
    for c,p in regions.items():
        wh=np.ptp(p,axis=0)
        if c in {'front','back','lining','flap'}:wh*=dict(front=124,back=103,lining=60,flap=144)[c]
        elif c.startswith(('arm','arch')):wh*=np.array([102,86])
        elif c.startswith('tail'):wh*=np.array([99,59])
        elif c.startswith('leaf'):wh=np.array([33,58])*(.81 if '-' in c else 1)
        elif c.startswith('rose'):wh*=43 if c.endswith('B') else 87
        elif c.startswith('mini'):wh*=39 if c=='mini1' else 63
        elif c=='face0':wh*=108
        elif c=='under0':wh*=36
        elif c.endswith('E') or c=='edge0':wh*=np.array([47,135])
        elif c.endswith('B'):wh*=25
        else:wh*=100 if c.startswith('crack') else 87
        rect[c]=wh
    bounds={c:(np.min(p,0),np.ptp(p,axis=0)) for c,p in regions.items()}
    def attempt(scale,mode):
        box={k:tuple(np.ceil(v*scale).astype(int)+10) for k,v in rect.items()}
        free=[(0,0,1024,1024)];result={}
        for k in sorted(box,key=lambda k:-(max(box[k])+mode*min(box[k]))):
            a,b=box[k]
            best=(1e9,)
            for x,y,X,Y in free:
                for w,h,flip in [(a,b,0),(b,a,1)]:
                    u=X-x-w;v=Y-y-h
                    if min(u,v)<0:continue
                    val=(min(u,v),max(u,v),x,y,x+w,y+h,flip)
                    if val<best:best=val
            if best[0]==1e9:return
            _,_,l,t,r,b,f=best;result[k]=(l,t,r,b,f)
            sp=[]
            for x,y,X,Y in free:
                if r<=x or b<=y or X<=l or Y<=t:sp.append((x,y,X,Y));continue
                if l-x>14:sp.append((x,y,l,Y))
                if t-y>14:sp.append((x,y,X,t))
                if X-r>14:sp.append((r,y,X,Y))
                if Y-b>14:sp.append((x,b,X,Y))
            free=[(x,y,X,Y) for x,y,X,Y in sp if not any(a<=x and b<=y and c>=X and d>=Y and (x,y,X,Y)!=(a,b,c,d) for a,b,c,d in sp)]
        return result
    a,b=.5,1.3
    for _ in range(7):
        s=(a+b)*.5
        res=attempt(s,.48) or attempt(s,.04)
        if res:boxes=res;a=s
        else:b=s
    print('Packing',len(boxes),'UV charts. Scale',a)
    area=0
    for m in ms:
        neg=defaultdict(list)
        for i,(ids,c,uv,tag,g) in enumerate(m.f):
            lo,wh=bounds[c];x,y,X,Y,f=boxes[c]
            t=(uv-lo)/wh
            if f:t=t[:,::-1]
            uv[:]=[x+5,y+5]+t*[X-x-10,Y-y-10]
            d=np.linalg.det(uv[1:]-uv[0])
            neg[c].append((np.sign(d),i))
            area+=abs(d)*.5
        for c,k in neg.items():
            sign=np.sign(sum(v for v,_ in k));odd=[i for v,i in k if v!=sign]
            if odd:print('UV winding',m.name,c,odd[:25])
    print('use',round(area/1024**2*100,2),'%')
    return boxes
