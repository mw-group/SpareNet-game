"""Write just the Blender mesh, in metres, with an unchanged embedded JPEG.
Read it back independently for validation and for the final presentation."""
from pathlib import Path
import numpy as np
import json, struct, hashlib
import bpy
from studio import glb, scene, make_emission, names
from design import panels
from mathutils.bvhtree import BVHTree

def publish(name,m,texture):
    # Mesh loops carry UVs. Only split glTF vertices on a seam.
    vertices={}; data=[];indices=[]
    for loop in m.loops:
        v=m.vertices[loop.vertex_index]
        u,t=m.uv_layers.active.data[loop.index].uv
        a,b,c=m.corner_normals[loop.index].vector
        key=(v.index,u,t,a,b,c)
        if key not in vertices:
            vertices[key]=len(data)
            x,y,z=v.co
            data.append([x,z,-y,a,c,-b,u,1-t])
        indices.append(vertices[key])
    data=np.asarray(data,dtype='<f4')
    views=[];access=[];binary=bytearray()
    def block(b,target=None):
        item={'buffer':0,'byteOffset':len(binary),'byteLength':len(b)}
        if target:item['target']=target
        views.append(item);binary.extend(b);binary.extend(bytes(-len(binary)%4))
        return len(views)-1
    for a in [data[:,:3],data[:,3:6],data[:,6:],np.asarray(indices,dtype='<u2')[:,None]]:
        scalar=a.shape[1]==1
        view=block(a.tobytes(),34963 if scalar else 34962)
        access.append(dict(bufferView=view,componentType=5123 if scalar else 5126,count=len(a),
                           type='SCALAR' if scalar else 'VEC'+str(a.shape[1]),min=a.min(0).tolist(),max=a.max(0).tolist()))
    jpeg=block(texture)
    unlit='KHR_materials_unlit'
    j=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' | Saltwind'),scene=0,
           scenes=[dict(nodes=[0])],nodes=[dict(name='hull',mesh=0)],
           meshes=[dict(name='hull',primitives=[dict(attributes={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},
                                          indices=3,material=0,mode=4)])],
           materials=[dict(name='solid',extensions={unlit:{}},pbrMetallicRoughness=dict(
               baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))],
           extensionsUsed=[unlit],textures=[dict(source=0)],images=[dict(name='Enamel',mimeType='image/jpeg',bufferView=jpeg)],
           accessors=access,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    js=json.dumps(j,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    header=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(binary),len(js),0x4e4f534a)
    Path('out',name+'.glb').write_bytes(header+js+struct.pack('<I4s',len(binary),b'BIN\0')+binary)

def build():
    import paint, airframes
    scene(1600,2400)
    image=paint.enamel(3)
    texture=Path(image.filepath).read_bytes()
    mat=make_emission(image)
    for b in airframes.generate():
        m=b.finish(mat)
        publish(b.name,m,texture)
        bpy.data.meshes.remove(m)

def details(path):
    j,access,data=glb(path)
    obj=j['nodes']
    meshes=j['meshes']
    assert len(obj)==len(meshes)==len(j['materials'])==1
    assert obj[0]['mesh']==0 and j['scenes'][0]['nodes']==[0]
    labels=(obj[0]['name'],meshes[0]['name'],j['materials'][0]['name'])
    orig=(obj[0].get('translation',[0,0,0]),obj[0].get('rotation',[0,0,0,1]),obj[0].get('scale',[1,1,1]))
    assert 'matrix' not in obj[0]
    assert len(meshes[0]['primitives'])==1
    p=meshes[0]['primitives'][0]
    pos=access(p['attributes']['POSITION'])
    return j,access,data,labels,orig,p,pos

def triangles(pos,faces):
    pts,inv=np.unique(pos,axis=0,return_inverse=True)
    f=inv.ravel()[faces]
    # Test incidence & opposite winding, including all UV splits.
    edges=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    directed={tuple(a) for a in edges}
    assert len(directed)==len(edges) and all((y,x) in directed for x,y in directed)
    mindist=np.linalg.norm(pts[edges[:,1]]-pts[edges[:,0]],axis=1).min()
    assert mindist>=.01
    a,b,c=[pts[f[:,i]].astype('d') for i in range(3)]
    normals=np.cross(b-a,c-a)
    assert np.min(np.linalg.norm(normals,axis=1))>1e-8
    assert (normals*a).sum()>0
    adj=[set() for _ in pts]
    for i,j in directed:adj[i].add(j)
    shells=0; unseen=set(range(len(pts)))
    while unseen:
        shells+=1; fringe=[unseen.pop()]
        while fringe:
            more=adj[fringe.pop()]&unseen
            unseen-=more;fringe.extend(more)
    assert shells==1 and len(pts)-len(directed)//2+len(f)==2
    tree=BVHTree.FromPolygons(pts.tolist(),f.tolist(),all_triangles=True)
    assert not any(i<j and not set(f[i]).intersection(f[j]) for i,j in tree.overlap(tree))
    from testmesh import clearance
    assert clearance(pts,f)>=.010
    return shells,mindist

def audit():
    caps=[250,370,170,250,370,170,250,440,170,290,360,490,490]
    expected=Path('tmp/enamel.jpg').read_bytes()
    digest=hashlib.sha256(expected).hexdigest()
    size=bpy.data.images.load(str(Path('tmp/enamel.jpg').resolve()),check_existing=True).size[:]
    assert size==(1024,1024)
    assert expected.startswith(b'\xff\xd8') and expected.endswith(b'\xff\xd9')
    gap=1024
    for k,(x,y,w,h) in panels.items():
        for l,(px,py,pw,ph) in panels.items():
            if l==k:continue
            gap=min(gap,max(px-x-w,x-px-pw,py-y-h,y-py-ph))
    assert gap>=8
    out=['# Island Air Mail', '',
         'All 13 GLBs share one embedded 1024 × 1024 sRGB JPEG at quality 100. Each uses one opaque `solid` material with the image on Base Color and `KHR_materials_unlit`. Distinct atlas panels have at least '+str(gap)+' px between them. Symmetric faces and repeating parts reuse the same paint.',
         '', '## Export checks','',
         'The builder reread each GLB and its namesake in `refs/`. Boxes below are measured from vertices in glTF X, Y, Z order, in metres. The error is the largest difference across the six box faces. Origin checks include the local translation, rotation and scale. “Names” covers the object, mesh and material (`hull`, `hull`, `solid`).','',
         '| File | Tris / limit | Shells | Box from min to max | Max error (mm) | Origin | Names |',
         '|---|---:|---:|---|---:|---|---|']
    lowest=1
    for name,cap in zip(names,caps):
        ref=details(Path('refs',name+'.glb'))
        j,access,data,labels,origin,prim,pos=details(Path('out',name+'.glb'))
        assert labels==ref[3]==('hull','hull','solid')
        assert origin==ref[4]==([0,0,0],[0,0,0,1],[1,1,1])
        assert not ('cameras' in j or 'animations' in j or 'targets' in prim)
        assert j['extensionsUsed']==['KHR_materials_unlit']
        assert prim['material']==0 and prim['mode']==4
        assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
        view=j['bufferViews'][j['images'][0]['bufferView']];start=view['byteOffset']
        assert data[start:start+view['byteLength']]==expected
        normals=access(prim['attributes']['NORMAL'])
        coords=access(prim['attributes']['TEXCOORD_0'])
        f=access(prim['indices']).reshape(-1,3)
        assert len(f)<=cap and np.allclose(np.linalg.norm(normals,axis=1),1,atol=1e-5)
        assert (coords>=0).all() and (coords<=1).all()
        UV=coords[f]*1024
        assert np.min(abs(np.linalg.det(UV[:,1:]-UV[:,:1])))>.0001
        allocated=np.zeros(len(f),bool)
        for x,y,w,h in panels.values():
            allocated|=((UV>=[x-.001,y-.001])&(UV<=[x+w+.001,y+h+.001])).all(axis=(1,2))
        assert allocated.all()
        shells,mindist=triangles(pos,f)
        lowest=min(lowest,mindist)
        def box(a):return np.stack((a.min(0),a.max(0)))
        bounds=box(pos);old=box(ref[-1]);error=np.abs(bounds-old).max()*1000
        assert error<.01
        if name.startswith('prop'):
            for sign in (-1,1):
                centre=pos[(pos[:,2]*sign).argmax(),2]
                assert np.min(np.linalg.norm(pos-[0,0,centre],axis=1))<1e-6
        def point(v):return '('+', '.join('%.4f'%i for i in v)+')'
        out.append(f'| {name}.glb | {len(f)} / {cap} | {shells} | {point(bounds[0])} → {point(bounds[1])} | {error:.4f} | match | match |')
    out+=['',f'After joining identical positions across UV seams, each model has one closed shell, consistent winding and no intersections between disjoint triangles. The shortest mesh edge in the set is {lowest*1000:.2f} mm. Disjoint triangles also passed a 10 mm clearance test. All files have normals and UVs. None contains vertex colours, lights, cameras, morphs or Draco compression.',
          '', 'The three propellers have their shaft centres at the local origin. The reference for `prop4` has three blades and ivory tips. This version keeps both.',
          '', '## Limitations','',
          'The intake recesses and bolt heads lose depth when viewed edge-on. The finest tread marks and rivets soften at a distance. The wheel and strut are a fixed crash fragment.',
          '', '## Rebuild','',
          'Run `node blender.mjs make.py` here. The script generates the paint, builds the meshes, writes the files, checks them and renders the sheet. Use `node blender.mjs make.py -- refs` to see the originals. The `-- verify` option tests reimport in Blender.',
          '', 'Shared JPEG SHA-256', '', '`'+digest+'`','']
    Path('out/notes.md').write_text('\n'.join(out))
    print('Verified all 13 GLBs, shared image',digest)
