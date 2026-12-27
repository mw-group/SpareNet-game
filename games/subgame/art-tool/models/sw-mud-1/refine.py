"""Optional constrained edge adjustments to improve distant readability."""
from audit import *
def refine(n,steps):
    src,g,q,_=read(n)
    far,h,_,_=read(n+'-far')
    low=src.min(0);high=src.max(0);span=high-low
    dim=205
    def raster(p,faces):
        P=list(map(tuple,np.rint(p).astype('int32')))
        img=Image.new('1',(dim,dim))
        draw=ImageDraw.Draw(img)
        for i,j,k in faces:draw.polygon([P[i],P[j],P[k]],1)
        return int.from_bytes(img.tobytes(),'little')
    mats=[];ref=[];off=[]
    for r in views()+[view(a,0) for a in [22.5,67.5,112.5,157.5]]:
        y=src@r
        mat=r*((dim-9)/np.ptp(y,axis=0).max())
        x=src@mat
        center=(dim-1-x.max(0)-x.min(0))/2
        ref.append(raster(far@mat+center,h.tolist()))
        off.append(center)
        mats.append(mat)
    faces=g.tolist()
    mats=np.array(mats);off=np.array(off)[:,None]
    def score(p):
        scores=[]
        for a,x in zip(ref,p@mats+off):
            b=raster(x,faces)
            scores.append((a&b).bit_count()/(a|b).bit_count())
        return np.mean(scores)+.4*min(scores)+1.53*np.mean(np.minimum(0,np.array(scores)-.87))-.66*np.mean(((p-src)/span)**2)
    def normals(p):
        a,b,c=p[g].transpose(1,0,2)
        return np.cross(b-a,c-a)
    def lengths(p):
        a,b,c=p[g].transpose(1,0,2)
        return np.linalg.norm(a-b,axis=1)
    old=normals(src);L=lengths(src)
    p=src.copy();s=score(p);rng=np.random.default_rng(781)
    root='root' in n
    plant='tuft' in n
    maxdisp=.025 if plant else .017
    for it in range(steps):
        j=rng.integers(len(src));v=src[j];k=rng.integers(3)
        if 'lampfoot' in n and (np.linalg.norm(v[:2])<.3 or v[2]>.225):continue
        if plant and v[2]<.001:continue
        if plant and v[2]>.268*(.667 if n.endswith("b") else 1):continue
        if v[k]<=low[k]+.000001 or v[k]>=high[k]-.000001:continue
        a=p.copy()
        a[j,k]+=maxdisp*rng.uniform(-1,1)*(1-.85*it/steps)
        if a[j,k]<low[k] or a[j,k]>high[k]:continue
        if np.linalg.norm(a[j]-v)>maxdisp:continue
        N=normals(a)
        if np.min(np.sum(N*old,axis=1)/np.sum(old*old,axis=1))<.44:continue
        if np.min(lengths(a)/L)<.62:continue
        if plant:
            fail=False
            for t in range(8):
                inner=g[6+5*t:6+5*t+4]
                if j not in inner:continue
                tip=set.intersection(*(set(x) for x in inner)).pop()
                E=[(x[list(x).index(tip)-2],x[list(x).index(tip)-1]) for x in inner]
                b,c=E[0]
                d=dict(E)[c]
                axis=np.cross(a[c]-a[b],a[d]-a[b])
                if axis@(a[tip]-a[b])<.035*np.linalg.norm(axis):fail=True;break
            if fail:continue
        val=score(a)
        if val>s:s=val;p=a
    print(n,s,flush=True)
    return [[a.tolist(),b.round(7).tolist()] for a,b in zip(src,p) if np.linalg.norm(a-b)>1e-5]
out={}
for k in ['tuft-a','tuft-b','lampfoot']:
    out['sw-'+k]=refine('sw-'+k,3200 if k.startswith('tuft') else 2100)
Path('tmp/inc.json').write_text(json.dumps(out))
