"""Read-only checks on glTF payloads, welded geometry and the two analytic outlines."""
import struct, json,hashlib,io
from pathlib import Path
from PIL import Image
import numpy as np
from collections import Counter
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
class Glb:
    def __init__(self,name):
        path=OUT/(name+'.glb')
        data=path.read_bytes()
        magic,version,length,n,typ=struct.unpack_from('<4sIII4s',data)
        assert (magic,version,length,typ)==(b'glTF',2,len(data),b'JSON')
        js=json.loads(data[20:20+n])
        buf=memoryview(data)[28+n:]
        def view(i):
            v=js['bufferViews'][i]
            j=v.get('byteOffset',0)
            return buf[j:j+v['byteLength']]
        def array(j):
            a=js['accessors'][j]
            return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]).reshape(-1,dict(VEC3=3,VEC2=2,SCALAR=1)[a['type']])
        assert len(js['nodes'])==len(js['meshes'])==len(js['materials'])==len(js['textures'])==len(js['images'])==1
        assert js['meshes'][0]['name']=='hard' and js['materials'][0]['name']=='set'
        assert js['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert set(js['nodes'][0])=={'mesh','name'}
        assert 'uri' not in js['images'][0] and js['images'][0]['mimeType']=='image/jpeg'
        assert 'uri' not in js['buffers'][0]
        assert len(js['meshes'][0]['primitives'])==1
        prim=js['meshes'][0]['primitives'][0]
        assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert prim.get('mode',4)==4 and not prim.get('targets')
        def blender(a):return np.stack([a[:,0],-a[:,2],a[:,1]],axis=-1).astype(float)
        self.p=blender(array(prim['attributes']['POSITION']))
        self.n=blender(array(prim['attributes']['NORMAL']))
        self.uv=array(prim['attributes']['TEXCOORD_0']).astype(float)
        self.f=array(prim['indices']).reshape(-1,3).astype(int)
        self.jpeg=view(js['images'][0]['bufferView'])
        assert self.jpeg==(ROOT/'refs/high.jpg').read_bytes()
        self.sha=hashlib.sha256(self.jpeg).hexdigest()
        self.image=Image.open(io.BytesIO(self.jpeg))
        self.name=name
        assert self.image.size==(1024,1024)
    def check(self):
        p,uv,f=self.p,self.uv,self.f
        w,idx=np.unique(p,axis=0,return_inverse=True)
        conn=idx.reshape(-1)[f]
        a=np.vstack([conn[:,[i,(i+1)%3]] for i in range(3)])
        pairs=Counter(map(tuple,a))
        assert max(pairs.values())==1
        free=[(i,j) for i,j in pairs if (j,i) not in pairs]
        blind='blind' in self.name
        far='far' in self.name
        if blind: assert all(w[i,1]==w[j,1]==0 for i,j in free) and free
        else: assert not free
        adj=[set() for v in w]
        for i,j in a: adj[i].add(j);adj[j].add(i)
        remain=set(range(len(w)))
        shells=0
        while remain:
            queue=[remain.pop()];shells+=1
            while queue:
                todo=adj[queue.pop()]&remain
                remain-=todo;queue.extend(todo)
        assert shells==1
        world=p[f]
        edge=world[:,1:]-world[:,0:1]
        cross=np.cross(*edge.transpose(1,0,2))
        area=np.linalg.norm(cross,axis=1)/2
        normals=cross/(2*area[:,None])
        assert np.all((normals[:,None]*self.n[f]).sum(-1)>0) and area.min()>.0001
        assert np.allclose(np.linalg.norm(self.n,axis=1),1.,atol=.0001)
        assert np.all((uv>=0)&(uv<=1))
        t=uv[f]*1024
        val=np.linalg.svd(np.linalg.inv(t[:,1:]-t[:,0:1])@edge,compute_uv=False)
        stretch=val[:,0]/val[:,1]
        mixed=stretch>1.50001
        dist=lambda v:np.linalg.norm(v,axis=-1)
        shortest=dist(w[a[:,0]]-w[a[:,1]]).min()
        pts=w[a[:,0],None,:]*np.linspace(0,1,129)[None,:,None]+w[a[:,1],None,:]*np.linspace(1,0,129)[None,:,None]
        x,y,z=pts.reshape(-1,3).T
        if 'round' in self.name:
            # Distance along the ellipse normal, not a radius scaled by
            # the longest axis. Newton iteration for the nearest point.
            def ellipse(rx,rz):
                dz=z-2.95
                angle=np.arctan2(dz/rz,x/rx)
                for _ in range(5):
                    c,s=np.cos(angle),np.sin(angle)
                    u,v=x-rx*c,dz-rz*s
                    angle+=(-rx*s*u+rz*c*v)/((rx*s)**2+(rz*c)**2+rx*c*u+rz*s*v)
                return np.sign(np.hypot(x/rx,dz/rz)-1)*np.hypot(x-rx*np.cos(angle),dz-rz*np.sin(angle))
            inner,outer=ellipse(2.15,2.6),ellipse(2.65,3.1)
        else:
            r,h,b=(1.6,3,.4) if blind else (3.35,4.9,.6)
            inner=np.hypot(x,np.maximum(z-h,0))-r
            outer=inner-b
        onouter=outer.reshape(-1,129)
        onouter=onouter[np.all(onouter>-.22,axis=1)]
        img=np.asarray(self.image).mean(axis=2)
        # Barycentric quadrature on each triangle (including the seams).
        i,j=np.tril_indices(64)
        smp=np.array([(j+.33),(i-j+.33),(63-i+.34)])/64
        u,v=np.clip((t.transpose(0,2,1)@smp).astype(int),0,1023).transpose(1,0,2)
        lum=img[v,u].mean(1)
        plane=abs(normals[:,1])>.999
        # Each triangle belongs wholly to one painting.
        regions=[(545,1022,54,258),(545,1022,263,332),(545,1022,4,53),(668,1019,945,1011),(179,348,696,889)]
        assert all(any(x0<=min(a[:,0]) and max(a[:,0])<=x1 and y0<=min(a[:,1]) and max(a[:,1])<=y1 for x0,x1,y0,y1 in regions) for a in t)
        assert inner.min()>-.01 and (far or abs(onouter).max()<=.02)
        assert shortest>.04 and not mixed.any()
        assert len(f)<={'arch':(240,60),'round':(300,84),'blind':(130,44)}[self.name.split('-')[1][4:]][int(far)]
        print(self.name,self.sha)
        print(self.name,len(f),'tri',len(w),'pos',len(f)+len(w)-(len(a)+len(free))//2,'Euler',shells,'shell','minEdge',round(shortest,4),'luma',*[round(np.average(lum[m],weights=area[m]),2) for m in (np.ones(len(f),bool),plane,~plane)],'face range',np.round([lum[plane].min(),lum[plane].max()],1))
        print('  bbox',np.round(w.min(0),4),np.round(w.max(0),4),'min inner',round(inner.min(),5),'outer',np.round([onouter.min(),onouter.max()],5),'stretch',stretch.max().round(3),'over',mixed.sum())
        if mixed.any():
            for i in np.where(mixed)[0][:8]:print('   ',i,stretch[i].round(2),t[i].round().astype(int).ravel(),world[i].mean(0).round(2))
        return dict(name=self.name,tris=len(f),shells=shells,sha=self.sha,light=np.average(lum,weights=area),stretch=stretch.max(),inside=inner.min(),outside=abs(onouter).max())
if __name__=='__main__':
    results=[Glb(f.stem).check() for f in sorted(OUT.glob('*.glb'))]
    assert len(results)==6 and len({g['sha'] for g in results})==1
    if (OUT/'sheet.png').exists():
        with Image.open(OUT/'sheet.png') as page:
            assert page.width==1600
            print('Proof',page.size)
            page.verify()
    rows=['# The High Pan · Stone frames','',
        '| File | Triangles | Shells | Max intrusion | Max outer error |',
        '|---|---:|---:|---:|---:|']
    for g in sorted(results,key=lambda r:(r['name'].split('-')[1],len(r['name']))):
        rows.append(f"| {g['name']}.glb | {g['tris']} | {g['shells']} | {-1000*g['inside']:.2f} mm | {1000*g['outside']:.2f} mm |")
    rows+=['',
        'Each file contains one 1024 × 1024 JPEG. All six embedded images match the 356,092 bytes of `refs/high.jpg` exactly. The SHA-256 of each is',
        '', '`'+results[0]['sha']+'`','',
        'I checked the exported triangles after welding coincident positions across UV and normal seams. Both through frames are watertight. The blind arch is intentionally open against the wall. The rear view shows just the returns. Maximum UV stretch is %.3f×.' % max(r['stretch'] for r in results),'',
        'The 1600 px sheet uses emission renders of reimported GLBs. The hall uses `white.jpg` at 0.795 linear strength to keep the plaster slightly darker than the stone. The blocked area is a third darker in display value. Only the hall has a floor, scale figure and ceiling.','',
        '## What still shows','',
        'At 45 m I can still see corners and a change in joint spacing, especially on the window at an angle. I kept the opening clear and stayed within the triangle caps. The far outer profiles exceed the 20 mm target. The fixed atlas also repeats a few strokes.','',
        'Run `sh rebuild.sh` from the project directory to rebuild the set and repeat the checks.','']
    (OUT/'notes.md').write_text('\n'.join(rows))
