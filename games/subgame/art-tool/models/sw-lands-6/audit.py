"""Independent checks on the packed, little-endian mesh primitives and the JPEG."""
from pathlib import Path
import json,struct,hashlib
from collections import defaultdict
import numpy as np

budgets={'lowdoor':200,'lowdoor-far':24,'leaf-names':84,'leaf-names-far':16,'wardrobe-open':190,
    'wardrobe-open-far':40,'doormat':44,'path':44,'path-b':44,'feet':36,'slivers':36,'bricks':48,
    'keepsakes':120,'powder':44}

def glb(f):
    data=Path(f).read_bytes()
    tag,ver,size,header,kind=struct.unpack_from('<4sIII4s',data)
    assert (tag,ver,size,kind)==(b'glTF',2,len(data),b'JSON')
    g=json.loads(data[20:20+header])
    def read(i):
        v=g['bufferViews'][i];start=28+header+v['byteOffset']
        return data[start:start+v['byteLength']]
    def arr(i):
        a=g['accessors'][i];w={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]
        return np.frombuffer(read(a['bufferView']),{5126:'<f4',5123:'<u2'}[a['componentType']]).reshape(a['count'],w).astype(float)
    assert g['nodes']==[{'mesh':0,'name':'hard'}]
    assert len(g['materials'])==len(g['images'])==len(g['meshes'])==len(g['textures'])==1
    mat=g['materials'][0]
    assert mat['name']=='set' and 'KHR_materials_unlit' in mat['extensions'] and mat.get('alphaMode','OPAQUE')=='OPAQUE'
    assert g['meshes'][0]['name']=='hard' and not any(k in g for k in ('cameras','animations','skins'))
    primitive,=g['meshes'][0]['primitives']
    attrib=primitive['attributes'];assert set(attrib)=={'POSITION','NORMAL','TEXCOORD_0'}
    assert g['images'][0]['mimeType']=='image/jpeg'
    idx=arr(primitive['indices']).astype(int).reshape(-1,3)
    pos=arr(attrib['POSITION'])[:,[0,2,1]]*[1,-1,1]
    normals=arr(attrib['NORMAL'])[:,[0,2,1]]*[1,-1,1]
    return pos[idx],normals[idx],arr(attrib['TEXCOORD_0'])[idx],read(g['images'][0]['bufferView'])

def cross(a,b):
    return np.cross(a,b)
def dot(a,b):
    return (a*b).sum(axis=-1)
def intersections(t):
    # Test all nonadjacent pairs with overlapping bounds. A seated edge touching
    # the opposite part is allowed. A through-crossing or area overlap is not.
    lo,hi=t.min(1),t.max(1)
    i,j=np.triu_indices(len(t),1)
    overlap=((hi[i]>=lo[j]-1e-7)&(hi[j]>=lo[i]-1e-7)).all(1)
    i=i[overlap];j=j[overlap]
    if not len(i):return []
    A,B=t[i],t[j]
    def hits(a,b):
        p,q,r=b.transpose(1,0,2);e=q-p;f=r-p
        normal=cross(e,f);normal/=np.linalg.norm(normal,axis=1)[:,None]
        d=dot(normal[:,None,:],a-p[:,None,:])
        D=np.roll(d,-1,axis=1)
        u=d/np.where(abs(d-D)<1e-10,1,d-D)
        candidate=a+(np.roll(a,-1,axis=1)-a)*u[:,:,None]-p[:,None,:]
        den=dot(e,e)*dot(f,f)-dot(e,f)**2
        x=dot(candidate,e[:,None,:]);y=dot(candidate,f[:,None,:])
        v=(dot(f,f)[:,None]*x-dot(e,f)[:,None]*y)/den[:,None]
        w=(dot(e,e)[:,None]*y-dot(e,f)[:,None]*x)/den[:,None]
        return (((d*D<0)&(np.minimum(abs(d),abs(D))>1e-6)&(v>1e-6)&(w>1e-6)&(v+w<.999999)).any(1)),d
    a,d=hits(A,B)
    b,_=hits(B,A)
    flag=a|b
    # Strict two-dimensional SAT for coplanar triangles.
    coplanar=(np.abs(d).max(axis=1)<1.e-6)
    for t1,t2 in [(A,B),(B,A)]:
        normal=cross(t1[:,1]-t1[:,0],t1[:,2]-t1[:,0])
        for k in range(3):
            axis=cross(normal,t1[:,k]-t1[:,(k+1)%3]);axis/=np.linalg.norm(axis,axis=1)[:,None]
            a=dot(t1,axis[:,None]);b=dot(t2,axis[:,None])
            coplanar&=(a.max(1)>b.min(1)+1e-6)&(b.max(1)>a.min(1)+1e-6)
    return list(zip(i[flag|coplanar].tolist(),j[flag|coplanar].tolist()))
def check(f,t,n,u):
    assert np.isfinite(t).all() and np.isfinite(u).all() and u.min()>0 and u.max()<1
    e=t[:,1]-t[:,0];h=t[:,2]-t[:,0];a=cross(e,h)
    assert np.allclose(np.linalg.norm(n,axis=2),1,atol=1.e-5)
    assert (dot(a[:,None],n)>1e-10).all()
    sheet=f in ('path','path-b','feet')
    if sheet:assert (n[:,:,2]>.96).all()
    layout=defaultdict(list)
    for i,row in enumerate(t):
        for k in range(3):
            p,q=tuple(row[k]),tuple(row[(k+1)%3])
            layout[tuple(sorted([p,q]))].append((i,p>q))
    adjacency=defaultdict(set)
    for items in layout.values():
        if sheet and len(items)==1:continue
        assert len(items)==2 and items[0][1]!=items[1][1]
        v,w=items[0][0],items[1][0]
        adjacency[v].add(w);adjacency[w].add(v)
    groups=0;unused=set(range(len(t)))
    while unused:
        groups+=1; todo=[unused.pop()];comp=[]
        while todo:
            i=todo.pop();comp.append(i)
            for j in adjacency[i]:
                if j in unused:unused.remove(j);todo.append(j)
        if not sheet:assert dot(a[comp],t[comp,0]).sum()>0
    x,y=u[:,1]-u[:,0],u[:,2]-u[:,0]
    uvarea=np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])*512*1024
    print('%-21s %3d triangles %d shells'%(f,len(t),groups),'extents',np.round(np.ptp(t.reshape(-1,3),axis=0),5),'zero UV',np.where(uvarea<.0001)[0].tolist())
    assert (uvarea>.0001).all()
    collisions=intersections(t)
    if collisions:
        print('Intersection warnings:',collisions)
        for i,j in collisions[:2]:print(t[[i,j]])
    return groups,collisions
def run():
    rgb=Path('atlas.jpg').read_bytes()
    digest=hashlib.sha256(rgb).hexdigest()
    rows=[];seams=[];bad=[]
    for f,budget in budgets.items():
        t,n,u,pic=glb('out/sw-'+f+'.glb')
        assert pic==rgb and len(t)<=budget
        groups,c=check(f,t,n,u)
        if c:bad.append(f)
        rows.append('| sw-%s | %d / %d | %d |'%(f,len(t),budget,groups))
        if f in ('path','path-b'):
            for sign in [-1,1]:
                coords=t[t[:,:,0]==2*sign]
                seams.append(np.unique(coords[:,1:],axis=0))
    assert all(np.allclose(seams[0],a) for a in seams)
    print('Embedded image SHA-256 × 14',digest)
    assert not bad,bad
    return rows,digest
def notes(rows,digest):
    content=[
        '# Traces','',
        'One unlit material `set` on one mesh `hard` per file. Each GLB contains the same opaque 1024 × 1024 JPEG at quality 92.',
        '',
        'All 14 embedded images matched `atlas.jpg` byte for byte. The shared SHA-256 is',
        '', '`'+digest+'`','',
        '| Model | Triangles / limit | Loose shells |',
        '|---|---:|---:|',*rows,'',
        'Shells count faces joined along edges after matching positions across UV and normal seams. Each path includes four detached crumbs. Only the paths and feet have open edges.',
        '',
        'The 10 cm door thickness measures the boards. The bolt supports project forward to Y = −0.306 m. The wardrobe body keeps the reference footprint, with its doors opening beyond it.',
        '',
        '## Review','',
        'The far wardrobe loses some of the moulding profile at an angle. The nail holes and the little keepsakes are easiest to pick out closer than 4 m. The last row of the sheet compares both levels at 45 m, assuming a 1080-pixel view and 48° vertical field of view.',
        '',
        'Rebuild from the project folder with `node blender.mjs make.py`. The proof uses the triangles and embedded JPEG read back from the finished GLBs. Run `python3 audit.py` to repeat the file checks.','']
    Path('out/notes.md').write_text('\n'.join(content))

if __name__=='__main__':run()
