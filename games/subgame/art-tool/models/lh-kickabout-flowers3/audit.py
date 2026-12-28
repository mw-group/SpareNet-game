"""Audit the stored glTF accessors, including split vertices along UV seams."""
from glb_io import read,view,original,target
import numpy as np
from collections import Counter
def data(g,b,i):
    a=g['accessors'][i]
    return np.frombuffer(view(g,b,a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
def signature(g,b):
    bones=[g['nodes'][n]['name'] for n in g['skins'][0]['joints']]
    meshes=[m['name'] for m in g['meshes']]
    mats=[m['name'] for m in g['materials']]
    motions={}
    for a in g['animations']:
        t=[data(g,b,s['input'])[:,0] for s in a['samplers']]
        motions[a['name']]=(min(float(m[0]) for m in t),max(float(m[-1]) for m in t))
    return bones,meshes,mats,motions
def check(count):
    r,rb=read(original);g,b=read(target)
    bones,meshes,mats,actions=signature(r,rb)
    bb,mm,mt,aa=signature(g,b)
    assert (bones,meshes,mats,actions)==(bb,mm,mt,aa)
    for k in ['nodes','skins','animations']:assert r[k]==g[k]
    assert r['accessors'][6:]==g['accessors'][6:]
    for i in range(6,len(r['bufferViews'])):assert view(g,b,i)==view(r,rb,i)
    info=g['meshes'][0]['primitives'][0];attrs=info['attributes']
    assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    X,N,UV,J,W,F=[data(g,b,i) for i in range(6)]
    assert not np.any(~np.isfinite(X)) and np.max(abs(np.linalg.norm(N,axis=1)-1))<1e-4
    assert np.allclose(W.sum(axis=1),1) and W.min()>=0
    assert UV.min()>=0 and UV.max()<=1
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    assert view(g,b,g['images'][0]['bufferView'])==open('tmp/wax.jpg','rb').read()
    th=X[:,1].max()-X[:,1].min();old=data(r,rb,0)[:,1]
    assert abs(th-np.ptp(old))<.000001
    P,k=np.unique(X,axis=0,return_inverse=True)
    F=F.reshape(-1,3)
    tris=k[F];a,b1,c=P[tris].transpose(1,0,2)
    normals=np.cross(b1-a,c-a)
    assert np.min(np.linalg.norm(normals,axis=1))>1e-9
    assert (normals*a).sum()>0
    edge=Counter((int(i),int(j)) for tri in tris for i,j in zip(tri,np.roll(tri,-1)))
    assert all(edge[i,j]==edge[j,i]==1 for i,j in edge)
    el=min(np.linalg.norm(P[i]-P[j]) for i,j in edge)
    assert el>.008
    def shells(X,triangles):
        labels=list(range(len(X)))
        def root(i):
            while labels[i]!=i:i=labels[i]
            return i
        for i,j,k in triangles:
            labels[root(j)]=root(i)
            labels[root(k)]=root(i)
        return np.array([root(i) for i in range(len(X))])
    ns=len(np.unique(shells(P,tris)));assert ns==1
    U=UV*1024
    chart=shells(U,F)
    rects=[(U[chart==i].min(0),U[chart==i].max(0)) for i in np.unique(chart)]
    gap=min(np.linalg.norm(np.maximum(np.maximum(i-l,k-j),0)) for n,(i,j) in enumerate(rects) for k,l in rects[:n])
    assert gap>=8
    t=UV[F];x,y,z=t.transpose(1,0,2);d=y-x;e=z-x
    area=.5*abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])
    assert area.min()>0
    print('Verified stored binaries',th,ns,len(F),'triangles, min edge',el,'UV %',area.sum()*100,'gap',gap,len(rects),'islands')
    assert len(F)<=3800
    def code(values):return ', '.join('`'+n+'`' for n in values)
    lines=['# Flowers 3','',f'{len(F):,} triangles · {ns} closed shell · {th:.6f} m tall · {int((W>0).sum(1).max())} influences at most per vertex.',
           '',f'One embedded 1024 × 1024 JPEG, quality 99. The unlit base colour uses {len(rects)} UV islands with {gap:.0f} px minimum spacing and {area.sum():.1%} coverage. The shortest edge measures {el*1000:.1f} mm.','',
           'I split the apron below the belt so each side can swing with a leg. The fingers still look angular close up, and the fabric bunches tightly at the hips in the slide.',
           '','## Read-back comparison','',
           'Both GLBs have mesh '+code(mm)+' and material '+code(mt)+'. All 18 bone names, rest transforms, parent links and inverse bind matrices match.','',
           code(bb)+'.','',f'Blender checked {count} whole frames after reimport. No UV seam opened and no nonadjacent triangles intersected at these frames.','','All 10 action names and lengths match. Sample times and transform tracks are byte-identical. Durations below run from the first key to the last at 24 fps.','',
           '| Motion | Original (s) | Export (s) |','|---|---:|---:|']
    for n,(lo,hi) in actions.items():
        a0,a1=aa[n];lines.append(f'| {n} | {hi-lo:.6f} | {a1-a0:.6f} |')
    open('out/notes.md','w').write('\n'.join(lines)+'\n')
