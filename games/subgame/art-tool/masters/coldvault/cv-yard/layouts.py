"""Texture pages and authored coordinate windows. Each rectangle has its own 10 px bleed."""
import json
from pathlib import Path
import numpy as np
from survey import keys,rates,quant
PAGES={'van-police':('armor','carrier'),'truck-robbers':('recovery','load'),'car-wreck':('saloon','oxidation'),'rock-a':('bluff',),'rock-b':('bluff',),'booth':('security',)}
def pages(nm):return PAGES.get(nm,('yard',))
# Coordinates on the original drawing, in the same units as the stations of the control cage.
bounds=dict(vs=(434,37,1139,292),cs=(390,751,1153,961),ts=(439,394,756,634),boards=(754,472,1180,617),
    vf=(64,45,194,285),vb=(1222,43,1358,284),tf=(47,397,192,638),tb=(1227,475,1365,607),
    cf=(21,831,185,953),cb=(1184,832,1350,951))
def rootkey(k):return k.split('.')[0]
def pack(sizes):
    import random
    rng=random.Random(753)
    def attempt(order,heur):
        free=[(0,0,4096,4096)];out={}
        for k in order:
            W,H=sizes[k];w,h=W+20,H+20
            def score(r):
                x,y,a,b=r
                dx=a-w;dy=b-h
                return [(min(dx,dy),max(dx,dy)),(a*b,x,y),(y,x),(max(dx,dy),min(dx,dy))][heur]
            fits=[r for r in free if r[2]>=w and r[3]>=h]
            if not fits:return
            x,y,*_=min(fits,key=score)
            out[k]=[x+10,y+10,W,H]
            nf=set()
            for a,b,c,d in free:
                if a+c<=x or b+d<=y or a>=x+w or b>=y+h:nf.add((a,b,c,d));continue
                if a<x:nf.add((a,b,x-a,d))
                if b<y:nf.add((a,b,c,y-b))
                if a+c>x+w:nf.add((x+w,b,a+c-x-w,d))
                if b+d>y+h:nf.add((a,y+h,c,b+d-y-h))
            free=sorted(r for r in nf if not any(a<=r[0] and b<=r[1] and a+c>=r[0]+r[2] and b+d>=r[1]+r[3] and r!=(a,b,c,d) for a,b,c,d in nf))
        return out
    for it in range(320):
        def priority(k):
            w,h=sizes[k];return -(max(w,h),w*h,h,w,w+h)[(it//4)%5]*(1 if it<20 else rng.uniform(.62,1.48))
        out=attempt(sorted(sizes,key=priority),it%4)
        if out:return out
    raise ValueError('Cannot place %s'%sizes)
def make_layouts():
    old=json.load(open('tmp/uv.json'))
    def stock(ks,**sizes):
        return {**{k:old[k][2:4] for k in ks.split()},**sizes}
    def pair(k,w,h):return {k+'.L':(w,h),k+'.R':(w,h)}
    auto='bolt chrome galv gasket iron trim rubber'
    sets={
      'armor':pair('vs',4072,2026),
      'carrier':stock(auto+' navy blue amber lamp red tread',vf=(1980,2030),vb=(2070,2030),vr=(1490,1510),ty=(1174,1174),tar=(1160,1030),iron=(651,424)),
      'recovery':stock('',**pair('ts',1995,1780),**pair('boards',3080,1110),tt=(960,960),wood=(927,592),cable=(605,585)),
      'load':stock(auto+' lamp red tread patina',tf=(1790,1670),tb=(1870,930),tr=(1420,1130),cloth=(2810,1420),burlap=(1650,765),leather=(380,364),stitch=(164,1960),tar=(1120,1030),iron=(812,506)),
      'saloon':pair('cs',4072,2026),
      'oxidation':stock(auto+' patina vent',cf=(2008,1072),cb=(2036,1072),cr=(2096,1850),tar=(1780,1720),leather=(1040,940),rubber=(943,670),iron=(721,553),gasket=(866,698)),
      'security':stock('bolt galv',bo=(2580,3720),petrol=(1370,2060),gasket=(760,412),trim=(1420,248),iron=(836,530),tar=(1350,930)),
      'bluff':dict(rock=(4072,3430),tar=(4072,620)),
      'yard':stock('corrugation barb hazard bolt grip amber patina leather red mesh rubber',bush=(1536,1024),op=(972,1510),lit=(692,466),fl=(892,667),post=(314,3160),
        petrol=(998,868),trim=(1930,514),galv=(1200,640),iron=(1210,1040),gasket=(1100,490),tar=(1190,696))
    }
    layouts={}
    for name,sizes in sets.items():
        pct=sum((w+20)*(h+20) for w,h in sizes.values())/4096**2
        try:layouts[name]=pack(sizes);print(name,round(pct,3),'packed')
        except ValueError:print(name,round(pct,3),'FAILED')
    assert len(layouts)==len(sets)
    json.dump(layouts,open('tmp/pages.json','w'),indent=1)
if __name__=='__main__':make_layouts()
def map_faces(nm,xyz,orig,tiles,papers):
    loc={k:(i,r) for i,name in enumerate(pages(nm)) for k,r in papers[name].items()}
    src=keys(orig,tiles)
    q=np.zeros_like(orig)
    for k in set(src):
        x,y,w,h,domain=tiles[k]
        q[src==k]=(orig[src==k]-[x+.6,y+.6])/[w-1.2,h-1.2]
    label=src.copy()
    center=xyz.mean(1)
    neg=center[:,0]<0
    for k in ['ts','cs','vs','vf','tf','cf','vb','tb','cb']:
        mask=src==k
        if not mask.any():continue
        a,b,c,d=tiles[k][-1]
        p=q[mask]*[c-a,d-b]+[a,b]
        if k[1]=='s':
            sides=np.where(neg[mask],k+'.L',k+'.R').astype("U20")
            if k=='ts':
                bed=p[:,:,0].mean(1)>755
                sides[bed]=np.where(neg[mask][bed],'boards.L','boards.R')
            label[mask]=sides
            win=np.array([bounds[rootkey(j)] for j in sides])
            q[mask]=(p-win[:,None,:2])/(win[:,None,2:]-win[:,None,:2])
        else:
            l,t,r,b=bounds[k]
            q[mask,:,0]=.5+(p[:,:,0]-r)*np.where(neg[mask,None],-1,1)*.5/(r-l)
            q[mask,:,1]=(p[:,:,1]-t)/(b-t)
    # Top faces take a different, shallowly bedded outcrop of the same formation.
    top=src=='sand'
    if top.any():
        # Spread the longitudinal cuts by the average arc length of the actual
        # eroded surface, including the narrow returns in the main fracture.
        m=src=='rock'
        v=q[m,:,0];xx=xyz[m]
        area,_=rates(xyz[m],orig[m])
        span=np.linspace(0,1,2049)
        inv=np.diff(span)
        mid=span[:-1]+inv/2
        lo=v.min(1);hi=v.max(1)
        intensity=np.zeros_like(mid)
        for a,b,S in zip(lo,hi,area):
            if b>a:intensity[(mid>=a)&(mid<b)]+=S/(b-a)
        s=np.r_[0,np.cumsum(intensity)]
        q[m,:,0]=.27*v+.73*np.interp(v,span,s/s[-1])
        label[top]='rock'
        q[top]=q[top]*[.681,.49]+[.132,.042]
    if nm=='rock-b':
        band=src=='rock'
        q[band,:,1]=.06+.88*q[band,:,1]
    if nm=='scrub':
        i=src=='bush'
        q[i,:,0]=(q[i,:,0]-.5)*.994+.5
    if nm=='truck-robbers':
        # Wrap over the crown in proportion to the actual run of cloth.
        i=src=='cloth';x=q[i,:,0]-.5
        q[i,:,0]=.5+np.sign(x)*np.interp(abs(x),[0,.138,.286,.35,.384,.42,.468,.493],[0,.105,.222,.261,.295,.37,.457,.499])
        i=(src=='tr')&neg&(center[:,2]<1.71)
        q[i,:,0]=1-q[i,:,0]
    if nm in ('van-police','truck-robbers'):
        i=(src=='ty')|(src=='tt')
        # Redistribute the moulding rings by their developed section length.
        t=q[i]-.5
        rr=np.maximum(.001,np.linalg.norm(t,axis=2)/.486)
        arc=np.interp(rr,[0,.14,.186,.209,.263,.353,.402,.475,.51,.553,.577,.632,.744,.852,.924,1],
                            [0,.13,.172,.212,.262,.342,.408,.463,.534,.566,.594,.649,.757,.857,.924,1])
        q[i]=.5+t*(arc/rr)[:,:,None]
        for j in range(4):
            m=i&((center[:,1]>0).astype(int)+neg*2==j)
            # Four different clock positions on the tyre mould; keep the rim in register.
            angle=[0,np.pi/2,np.pi,3*np.pi/2][j]
            q[m]=(q[m]-.5)@np.array([[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]])+.5
    q=np.clip(q,0,1)
    counts=np.array([loc[k][0] for k in label])
    rc=np.array([loc[k][1] for k in label],float)
    def pixels(q):return rc[:,None,:2]+.6+q*(rc[:,None,2:]-1.2)
    area,r=rates(xyz,pixels(q))
    return q,rc,label,area,r,counts
def unwrap(nm,xyz,orig,tiles,papers):
    q,rc,label,area,r,counts=map_faces(nm,xyz,orig,tiles,papers)
    px=q*(rc[:,None,2:]-1.2)
    mid=xyz.mean(1)
    # The deckhead is a run of rolled sections. Seams are put under the ribs.
    if nm=='van-police':
        roof=(label=='vr')&(mid[:,2]>2.04)
        # Two pitches across the width on either side of the centre.
        px[roof,:,0]=q[roof,:,0]*(rc[roof,2,None]-1.2)
        v=q[roof,:,1]
        px[roof,:,1]=(v*4-np.floor(v.mean(1)*4)[:,None]).clip(0,1)*(rc[roof,3,None]-1.2)
    # Physical projections for the undertray, wheel arch liners and cabin returns.
    # The folds are split along their true lengths in bridge.py.
    for i in np.flatnonzero(((label=='tar')&((area>.018)|(r<12))) |
            (np.isin(label,['iron','gasket','rubber','trim','tr','patina','leather'])&(r<9.0))):
        g=xyz[i];w,h=rc[i,2:]-2
        if label[i]=='tar' and nm.startswith('rock'):
            # Thin rock undersides, reusing the shaded bed.
            axes=[0,1]
        else:axes=np.argsort(abs(np.cross(g[1]-g[0],g[2]-g[0])))[:2]
        a=g[:,sorted(axes)]
        span=np.ptp(a,axis=0)
        if (span[0]<span[1])==(w>h):a=a[:,::-1]
        # Preserve scale on the main axis wherever room permits.
        span=np.maximum(1e-7,np.ptp(a,axis=0));mx=np.array([w,h])/span
        sc=np.minimum(mx,1320.)
        if np.prod(sc)<1280**2:
            j=np.argmax(mx);sc[j]=min(mx[j],1280**2/sc[1-j])
        px[i]=(a-a.min(0))*sc+([w,h]-span*sc)*.5
    # Elastic relaxation of narrow rolled lips. Constraint gradients are
    # accumulated at welded UV vertices so edges of panels remain connected.
    def tune(idx,target):
        v=px[idx]
        size=rc[idx,2:]-1.2
        _,f,inv=np.unique(np.round(v.reshape(-1,2),3),axis=0,return_index=True,return_inverse=True)
        inv=inv.reshape(-1,3);p=v.reshape(-1,2)[f].copy()
        def signed(v):
            a=v[:,1]-v[:,0];b=v[:,2]-v[:,0]
            return a[:,0]*b[:,1]-a[:,1]*b[:,0]
        sign=np.where(signed(v)<0,-1.,1.)
        need=area[idx]*2*(target*100)**2
        for it in range(380 if label[idx][0]=="cloth" else 92):
            v=p[inv];d=need-signed(v)*sign
            sel=d>.0004*need
            if not sel.any():break
            t=v[sel];ix=inv[sel].ravel()
            grad=(t[:,[1,2,0]]-t[:,[2,0,1]])[:,:,[1,0]]*[1,-1]
            shift=grad*(d[sel]*sign[sel]/np.maximum(.0001,(grad**2).sum((1,2))))[:,None,None]
            wt=np.maximum(1,np.bincount(ix,minlength=len(p)))
            for j in range(2):p[:,j]+=.94*np.bincount(ix,weights=shift[:,:,j].ravel(),minlength=len(p))/wt
            p=p.clip(0,size[0])
        px[idx]=p[inv]
    ar,rr=rates(xyz,px)
    for k in sorted(set(label)):
        j=label==k
        if k in ['mesh','barb','bush','ty','tt','tread','hazard','corrugation']:continue
        if not (rr[j]<8.01).any():continue
        # Only resolve projected transitions. Don't displace fittings or stitches.
        tune(j,np.full(sum(j),8.215))
    p=rc[:,None,:2]+.6+px
    ar,rr=rates(xyz,p)
    bad=(rr<7.995)&(ar>.01)
    print(nm,'px/cm',quant(ar,rr),'below 8 on >.01 m2',bad.sum(),[(k,int(sum(bad&(label==k))),round(ar[bad&(label==k)].max(),3)) for k in set(label[bad])],flush=True)
    print('  Minimum',round(rr.min(),3),label[rr.argmin()],'under 8',sum(rr<8),flush=True)
    return p,counts,label
