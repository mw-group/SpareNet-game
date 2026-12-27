from forge import *
import forms
limits={'paperwall':(200,20),'doorpaper':(80,16),'kneelstone':(120,24),'axle':(500,60),'beampiece':(260,28),'beamend':(260,52),'panrim':(120,20),'panpin':(180,36),'pointer':(90,16)}
def distortion(v,t):
    e=v[:,1:]-v[:,:1]
    tc=t[:,1:]-t[:,:1]
    d=tc.transpose(0,2,1) @ np.linalg.pinv(e.transpose(0,2,1))
    sv=np.linalg.svd(d,compute_uv=False)
    return sv[:,1],sv[:,0]/np.maximum(sv[:,1],1e-8)
def report(name,detail=False):
    p,n,t,f,b=read(name)
    v=p[f].astype('d');t=t[f].astype('d')*1024
    d,ratio=distortion(v,t)
    norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    a=np.linalg.norm(norm,axis=1)
    assert np.all(a>1e-8)
    assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.002)
    bad=np.where((ratio>1.501)|(d<99.95))[0]
    if detail:
        for i in bad[:12]:print(i,'%.2f %.1f'%(ratio[i],d[i]),v[i].mean(0).round(2),t[i].mean(0).round(1))
    print(name,len(f),' UV %.1f %.2f (%d), range '%(d.min(),ratio.max(),len(bad)),t.reshape(-1,2).min(0).round(2),t.reshape(-1,2).max(0).round(2))
    assert not len(bad),(name,bad)
    regions=[(8,8,656,440),(672,8,826,352),(834,8,1016,352),(8,456,656,784),(672,368,1016,784),(8,800,290,1016),(306,800,454,1016),(470,800,670,848),(686,800,1016,848),(470,864,1016,910),(470,926,1016,961),(470,977,1016,1016)]
    for ix,tri in enumerate(t):
        x,y=tri.min(0);u,v=tri.max(0)
        assert any(x>=l-.001 and y>=top-.001 and u<=r+.001 and v<=bottom+.001 for l,top,r,bottom in regions),('margin',name,ix,tri)
    return p,f,b

def raster(pts,tri,w,h):
    grid=np.zeros((h,w),bool)
    for p in pts[tri]:
        l,t=np.maximum(np.ceil(p.min(0)).astype(int),0)
        r,b=np.minimum(np.floor(p.max(0)).astype(int)+1,[w,h])
        if r<=l or b<=t:continue
        X=np.arange(l,r)[None,:];Y=np.arange(t,b)[:,None]
        a,b0,c=p
        u=b0-a;v=c-a
        d=u[0]*v[1]-u[1]*v[0]
        if abs(d)<1e-6:continue
        s=((X-a[0])*v[1]-(Y-a[1])*v[0])/d
        t0=((Y-a[1])*u[0]-(X-a[0])*u[1])/d
        grid[t:b,l:r]|=(s>=-1.e-6)&(t0>=-1.e-6)&(s+t0<1.000001)
    return grid

def compare(pair,n=300,full=False):
    scores=[]
    dirs=[(0,0),(90,0),(0,90),(35,25),(-45,0)]
    if full:dirs.extend((a,b) for b in (-55,-20,0,30,60) for a in range(0,180,15))
    for a,b in dirs:
        x,y=radians(a),radians(b)
        rot=np.array([[cos(x),sin(x),0],[-sin(y)*sin(x),sin(y)*cos(x),cos(y)]])
        pts=[p@rot.T for p,f in pair]
        m=np.vstack(pts)
        span=np.ptp(m,axis=0)
        k=n/max(span)
        w,h=np.ceil(span*k+4).astype(int)
        q,r=[raster((v-m.min(0))*k+1.6,f,w,h) for v,(p,f) in zip(pts,pair)]
        scores.append((np.count_nonzero(q&r)/np.count_nonzero(q|r) if np.any(q|r) else 1.0,a,b))
    return np.round([e[0] for e in scores[:5]],3),min(scores)

def intersections(p,f):
    # edge/triangle tests for proper crossings
    q=p[f];a=q[:,0];b=q[:,1]-a;c=q[:,2]-a
    normals=np.cross(b,c)
    res=set()
    for i in range(len(q)):
        ix=np.where(((q.max(axis=1)>=q[i].min(0)-1e-6)&(q.min(1)<=q[i].max(0)+1e-6)).all(1))[0]
        q0=q[ix]
        n=normals[i]
        v=(q0-a[i])@n
        if not (v.max()>1e-7 and v.min()<-1e-7): continue
        for j in range(3):
            d=v[:,j];e=v[:,j-1]
            ok=(d*e < -1e-13)
            if ok.any():
                k=ix[ok]
                l=d[ok]/(d[ok]-e[ok])
                x=q[k,j]*(1-l[:,None])+q[k,j-1]*l[:,None]-a[i]
                y=x@np.linalg.pinv(np.stack([b[i],c[i]]))
                for r in k[(y.min(1)>-1e-6)&(y.sum(1)<1+1e-6)]:res.add((i,int(r)))
    return res

def topology(p,f,name):
    pos,idx=np.unique(p,axis=0,return_inverse=True)
    fs=idx.ravel()[f]
    edges=defaultdict(list)
    for j,q in enumerate(fs):
        for a,b in zip(q,np.roll(q,1)):
            edges[min(a,b),max(a,b)].append((j,a<b))
    graph=[[] for _ in fs]
    for edge,t in edges.items():
        if len(t)==1:
            v=pos[list(edge)]
            wall=name=='paperwall' and (np.all(v[:,1]==0) or np.all(v[:,2]==0))
            opening=name=='doorpaper' and np.all(v[:,1]==0)
            end=name in ('beampiece','panrim','paperwall','axle') and v[0,0]==v[1,0] and abs(v[0,0])==np.abs(pos[:,0]).max()
            assert wall or opening or end,(name,'boundary',v)
        else:
            assert len(t)==2 and t[0][1]!=t[1][1]
            i,j=t[0][0],t[1][0]
            graph[i].append(j);graph[j].append(i)
    seen=set();shells=0
    for seed in range(len(fs)):
        if seed in seen:continue
        shells+=1
        pending=[seed];seen.add(seed)
        for i in pending:
            for j in graph[i]:
                if j not in seen:pending.append(j);seen.add(j)
    issues=intersections(pos.astype('d'),fs)
    assert not issues,(name,'crossings',issues)
    return shells

def run(detail=False):
    jpg=None
    notes=['# The Beam','','All 18 GLBs embed the identical 1024 × 1024 JPEG. Each has one mesh named `hard` and one unlit material named `set`.','','| Part | Near triangles | Far triangles | Near shells | Far shells |','|---|---:|---:|---:|---:|']
    for name in limits:
        pair=[];tris=[];shell=[]
        for far in [0,1]:
            label='sw-'+name+('-far' if far else '')
            p,f,b=report(label,detail)
            if jpg is None:jpg=b
            assert jpg==b and len(f)<=limits[name][far]
            tris.append(len(f));shell.append(topology(p,f,name))
            pair.append((p,f))
        print(name,compare(pair,640,True))
        notes.append('| sw-%s | %d | %d | %d | %d |'%(name,*tris,*shell))
    notes.extend(['','Shells count connected surfaces after welding the UV and normal splits. The separate near pieces are the chain link and the removable pan pin with its pull ring. Open borders are intentional.','','The axle feet and the top corners of the stacks still change shape at the distance switch. The distant nail and pan post lose their open eyes. The last loose sheet uses the four-centimetre minimum and reads heavier than I would like.','','Rebuild from the workspace with `node blender.mjs make.py`. Run `node blender.mjs make.py review` for turnarounds and a 45 m comparison in `tmp/`.'])
    Path('out/notes.md').write_text(chr(10).join(notes)+chr(10))

if __name__=='__main__':run(True)
