"""Optional silhouette fit pass. Start from unadjusted far parts."""
from check import *
from PIL import ImageChops
def fit(name,d):
    rng=np.random.default_rng(3811)
    target=np.array([p for p,t in load(name)])
    data=np.array([p for p,t in load(name+'-far')])
    v,ids=np.unique(data.reshape(-1,3),axis=0,return_inverse=True)
    ids=ids.reshape(-1,3)
    base=v.copy()
    centroid=.5*(target.max((0,1))+target.min((0,1)))
    views=[(0,0),(90,0),(0,90),(23,12),(66,6),(130,18),(-45,15),(-97,32),(29,-24)]
    arr=np.stack([view(a,b)[:2,:] for a,b in views])
    imgs=[]
    def shape(x):
        dst=Image.new('1',(148,148))
        draw=ImageDraw.Draw(dst)
        for t in x.reshape(-1,6).tolist():draw.polygon(t,1)
        return dst
    def project(p):return np.einsum('abc,dc->adb',arr,p-centroid)
    size=project(target.reshape(-1,3))
    arr*=68/np.amax(abs(size),axis=(1,2),keepdims=True)
    for y in project(target.reshape(-1,3))+73:imgs.append(shape(y))
    def val(x):
        ratios=[]
        for f,im in zip(project(x)+73,imgs):
            mask=shape(f[ids])
            ratios.append(ImageChops.logical_and(im,mask).histogram()[-1]/max(1,ImageChops.logical_or(im,mask).histogram()[-1]))
        return np.array(ratios)
    def score(x):
        a=val(x)
        return (a.sum()+a[:3].sum()*.34+a.min()*.19-.0008*np.sum(((x-base)/d)**2))
    old=score(v)
    print(name,'initial',val(v),flush=True)
    tris=base[ids];norms=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    def ok(x):
        p=x[ids]
        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        return np.all((norms*n).sum(axis=-1)>.32*(norms*norms).sum(axis=-1))
    for size in [1,.66,.44,.28,.14]:
        for i in rng.permutation(len(v)):
            if 'steps' in name and abs(v[i,1])==1.5:continue
            for j in rng.permutation(3):
                if base[i,j]==base[:,j].min() or base[i,j]==base[:,j].max():continue
                if 'grip' in name and v[i,2]>-.16 and j>0:continue
                if 'chair' in name and j==2 and .29<v[i,j]<.52:continue
                for k in (1,-1):
                    trial=v.copy()
                    trial[i,j]+=k*size*d
                    if abs(trial[i,j]-base[i,j])>1.68*d or trial[i,j]<base[:,j].min() or trial[i,j]>base[:,j].max():continue
                    if not ok(trial):continue
                    new=score(trial)
                    if new>old:old=new;v=trial
    print(name,'refined',val(v),flush=True)
    report=[[np.round(a,6).tolist(),np.round(b,6).tolist()] for a,b in zip(base,v) if np.linalg.norm(a-b)>1e-4]
    Path('tmp/'+name+'.json').write_text(json.dumps(report))
for name,d in zip(names,[.046,.054,.076,.121,.062]):fit(name,d)
