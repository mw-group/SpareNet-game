# Independent binary readback. Run python3 verify.py after Blender.
from inspectref import read
import numpy as np
import hashlib,glob,os
from collections import Counter
def parts(d,a):
    for me in d['meshes']:
        for p in me['primitives']:
            q=p['attributes']
            yield me['name'],a(q['POSITION'])[:,[0,2,1]]*[1,-1,1],a(p['indices']).reshape(-1,3),q
from layout import rect
from itertools import combinations
boxes=[v for k,v in rect.items() if k!='far']+[(5+87*i,5+71*j,77,61) for i in range(4) for j in range(4)]
def separation(a,b):
    x,y,w,h=a;u,v,r,t=b
    return np.hypot(max(0,u-x-w,x-u-r),max(0,v-y-h,y-v-t))
padding=min(separation(a,b) for a,b in combinations(boxes,2))
assert padding>=8
print('Material patch separation',padding,'pixels')
stats={}
seen=set()
limits={'house-b':2500,'house-c':2500,'station':3000,'hut':1400,'stall':1100,'house-b-far':150,'house-c-far':150,'station-far':170,'hut-far':110}
assert len(glob.glob('out/*.glb'))==len(limits)
def shellcount(f):
    sets={}
    for tri in f:
        combined=set(tri)
        for v in tri:combined.update(sets.get(v,()))
        for v in combined:sets[v]=combined
    return len(set(id(s) for s in sets.values()))
for path in sorted(glob.glob('out/*.glb')):
    n=os.path.basename(path)[:-4]
    d,a,data=read(path)
    k=d['bufferViews'][d['images'][0]['bufferView']]
    jpg=data[k['byteOffset']:k['byteOffset']+k['byteLength']]
    seen.add(hashlib.sha256(jpg).hexdigest())
    assert jpg[:2]==bytes([255,216])
    r,t,_=read('refs/'+n.replace('-far','')+'.glb')
    ref=np.vstack([pos for _,pos,_,_ in parts(r,t)])
    assert len(d['images'])==len(d['textures'])==1 and d['images'][0]['mimeType']=='image/jpeg'
    assert 'cameras' not in d and 'extensionsUsed' not in d
    assert [m['name'] for m in d['materials']]==['set','lit_shine'][:len(d['meshes'])]
    assert len(d['nodes'])==len(d['meshes'])==(1 if '-far' in n or n=='stall' else 2)
    vs=[];tris=[];edges=Counter();minscale=1e6
    print(n,end=' ')
    for part,x,ids,q in parts(d,a):
        assert part in ['hard','hard-light'] and set(q)=={'POSITION','TEXCOORD_0','NORMAL'}
        norms=a(q['NORMAL'])
        assert np.allclose(np.linalg.norm(norms,axis=-1),1,atol=.001)
        tex=a(q['TEXCOORD_0'])[ids]*1024.
        fit=np.zeros(len(tex),bool)
        for a0,b0,w,h in boxes:
            fit|=((tex>=[a0-.001,b0-.001])&(tex<=[a0+w+.001,b0+h+.001])).all((1,2))
        assert fit.all(),tex[~fit][:2]
        z=x[ids]
        area=np.linalg.norm(np.cross(z[:,1]-z[:,0],z[:,2]-z[:,0]),axis=1)
        assert area.min()>1.e-6
        minscale=min(minscale,np.sqrt(abs(np.linalg.det(tex[:,1:]-tex[:,:1]))/area).min())
        vs.append(x);tris.append(ids+sum(map(len,vs[:-1])))
    vs=np.vstack(vs)
    fs=np.vstack(tris)
    ratio=np.ptp(vs,axis=0)/np.ptp(ref,axis=0)
    u,i=np.unique(vs.round(5),axis=0,return_inverse=True)
    faces=i.flatten()[fs];edges=Counter((f[j-1],f[j]) for f in faces for j in range(3))
    double=sum(v>1 for v in edges.values())
    boundary=[e for e in edges if e[::-1] not in edges]
    shortest=min(np.linalg.norm(u[p]-u[q]) for p,q in edges)
    pos=u[faces];signed=np.sum(np.cross(pos[:,0],pos[:,1])*pos[:,2])/6
    print(len(fs),'size ratio',ratio.round(3),'open',len(boundary),'double',double,'min edge %.4f'%shortest,'volume %.1f'%signed)
    assert not double and max(abs(ratio-1))<=.05 and max([-.01]+[u[q,2] for e in boundary for q in e])<0
    assert len(fs)<=limits[n] and shortest>=.05999 and signed>0
    counts=[shellcount(i.flatten()[ids]) for ids in tris]
    stats[n]=[len(fs),counts[0],counts[1] if len(counts)>1 else 0]
    print('   shells',counts,'pixels per metre %.2f'%minscale)
    if '-far' in n:assert not boundary and shellcount(faces)==1
    else:assert minscale>=70
    if "--thin" in __import__("sys").argv:
        from proximity import thin
        print("close pairs",thin(u,faces))
print('Texture hashes',seen)

assert len(seen)==1
if '--report' in __import__('sys').argv:
    names=['house-b','house-c','station','hut','stall']
    exec(compile(open('report.py').read(),'report.py','exec'))
