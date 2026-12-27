"""Optional silhouette fitting study. Run on unfitted meshes with fit.json absent."""
from audit import *
import sys
def fit(name,iterations=450):
    near,f,_,_=read(name)
    src,g,_,_=read(name+'-far')
    print(name,flush=True)
    dim=210
    def packed(p):
        pixels=list(map(tuple,np.rint(p).astype('int32')))
        img=Image.new('1',(dim,dim))
        draw=ImageDraw.Draw(img)
        for face in tuples:
            draw.polygon([pixels[i] for i in face],1)
        return int.from_bytes(img.tobytes(),'little')
    mats=[];origins=[];ref=[]
    tuples=f.tolist()
    for r in views()+[view(a,0) for a in [22.5,67.5,112.5,157.5]]:
        y=near@r
        mat=r*((dim-12)/np.ptp(y,axis=0).max())
        x=near@mat
        offset=(dim-1-x.max(0)-x.min(0))/2
        ref.append(packed(x+offset))
        mats.append(mat);origins.append(offset)
    tuples=g.tolist()
    def score(verts):
        a=[]
        for s,p in zip(ref,verts@mats+np.array(origins)[:,None]):
            b=packed(p)
            a.append((s&b).bit_count()/(s|b).bit_count())
        return np.mean(a)+.58*min(a)+np.minimum(0,np.array(a)-.861).mean()*.63
    rng=np.random.default_rng(473)
    verts=src.copy()
    low=src.min(0);high=src.max(0)
    span=high-low
    v=score(src)
    for it in range(iterations):
        i=rng.integers(len(verts));j=rng.integers(3)
        step=rng.uniform(-1,1)*(.123-.1*it/iterations)
        test=verts.copy()
        if 'lamp' in name and np.linalg.norm(verts[i,:2])<.34:continue
        if 'nest' in name and src[i,2]==0:continue
        if 'root' in name and j==2:step*=.23
        if ('root' in name or 'lead' in name) and j==2 and src[i,2]==low[2]:continue
        test[i,j]+=step*span[j]
        test=np.minimum(np.maximum(test,low),high)
        if 'nest' in name:
            if j<2:continue
        else:
            test=(test-test.min(0))/np.ptp(test,axis=0)*span+low
        if (abs(test-src)/span).max()>.154:continue
        if 'lamp' in name:
            fix=np.linalg.norm(src[:,:2],axis=1)<.34
            test[fix]=src[fix]
        val=score(test)
        if val>v:
            verts=test;v=val
    print('final',v,flush=True)
    return list(zip(src.tolist(),verts.round(7).tolist()))
out={}
for name in sys.argv[1:]:
    name='sw-'+name
    out[name+'-far']=fit(name,3600 if 'root' in name else 2180)
Path('tmp/fitted.json').write_text(json.dumps(out))
