"""Export the Blender mesh in the source rig's glTF joint space.
Leave sampled motion accessors bit-for-bit intact to avoid another conversion of rotations."""
import bpy, os, json, struct
import numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree
from preview import snapshot
from math import pi
from pathlib import Path
src='refs/man4a.glb'
dst='out/lh-ebbcourt-man4a.glb'
def read(fn):
    data=Path(fn).read_bytes()
    magic,ver,length,n,typ=struct.unpack('<4sIII4s',data[:20])
    assert magic==b'glTF' and typ==b'JSON' and length==len(data) and ver==2
    return json.loads(data[20:20+n]),data[28+n:]
def write(g,blob):
    g['buffers']=[dict(byteLength=len(blob))]
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*((-len(s))%4)
    Path(dst).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(s)+len(blob)+28,len(s),b'JSON')+s+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
def export(ob):
    mesh=ob.data
    g,old=read(src)
    assert len(g['meshes'])==1 and g['skins'][0]['inverseBindMatrices']==5
    jointNames=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    vs=[];normals=[];UV=[];joints=[];weights=[];indices=[];table={}
    def vec(q):return q.x,q.z,-q.y
    mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        for loop in tri.loops:
            vi=mesh.loops[loop].vertex_index
            u,v=mesh.uv_layers.active.data[loop].uv
            index=(vi,u,v)
            if index not in table:
                table[index]=len(vs)
                vertex=mesh.vertices[vi]
                vs.append(vec(vertex.co));normals.append(vec(vertex.normal));UV.append((u,1-v))
                inf=sorted([(s.weight,jointNames.index(ob.vertex_groups[s.group].name)) for s in vertex.groups],reverse=True)
                assert 0<len(inf)<=4
                inf+=[(0,0)]*(4-len(inf))
                weights.append([w for w,j in inf]);joints.append([j for w,j in inf])
            indices.append(table[index])
    # Replace the original geometry buffers. The new UV accessor follows the motion data.
    first=g['bufferViews'][5]['byteOffset']
    blob=bytearray(old[first:])
    assert len(blob)%4==0
    for bv in g['bufferViews'][5:]:bv['byteOffset']-=first
    def insert(raw,target=None,at=None):
        bv=dict(buffer=0,byteOffset=len(blob),byteLength=len(raw))
        if target is not None:bv['target']=target
        blob.extend(raw);blob.extend(bytes(-len(blob)%4))
        if at is None:
            at=len(g['bufferViews']);g['bufferViews'].append(bv)
        else:g['bufferViews'][at]=bv
        return at
    def geometry(data,form,atype,at=None):
        a=np.asarray(data,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[atype])
        bv=insert(a.tobytes(),34963 if form=='SCALAR' else 34962,at)
        accessor=dict(bufferView=bv,componentType=atype,count=len(data),type=form)
        if at==0:
            accessor.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if at is None:
            at=len(g['accessors']);g['accessors'].append(accessor)
        else:g['accessors'][at]=accessor
        return at
    prim=g['meshes'][0]['primitives'][0]
    prim['attributes']=dict(POSITION=geometry(vs,'VEC3',5126,0),NORMAL=geometry(normals,'VEC3',5126,1),JOINTS_0=geometry(joints,'VEC4',5121,2),WEIGHTS_0=geometry(weights,'VEC4',5126,3),TEXCOORD_0=geometry(UV,'VEC2',5126))
    prim['indices']=geometry(indices,'SCALAR',5123,4)
    g['images']=[dict(bufferView=insert(Path('tmp/court.jpg').read_bytes()),mimeType='image/jpeg',name='Court')];g['textures']=[dict(source=0)]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
    g['asset']=dict(version='2.0',generator='Blender 5.1 / Ebbcourt')
    # Required glTF animation input bounds, including tracks that begin at frame 1.
    for animation in g['animations']:
        for sampler in animation['samplers']:
            i=sampler['input']
            values=acc(g,blob,i)
            g['accessors'][i].update(min=[float(values.min())],max=[float(values.max())])
    write(g,blob)
def acc(g,b,i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    return np.frombuffer(b,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]).reshape(a['count'],-1)
def verify():
    a,b=read(src);c,d=read(dst)
    def names(g,k):return [item['name'] for item in g[k]]
    def bones(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    assert bones(a)==bones(c) and a['nodes']==c['nodes'] and a['skins']==c['skins']
    assert np.array_equal(acc(a,b,5),acc(c,d,5))
    assert names(a,'meshes')==names(c,'meshes') and names(a,'materials')==names(c,'materials')
    assert a['animations']==c['animations']
    def times(g,blob,item):
        t=[acc(g,blob,s['input']) for s in item['samplers']]
        return float(min(z.min() for z in t)),float(max(z.max() for z in t))
    rows=[]
    for act,other in zip(a['animations'],c['animations']):
        for s in act['samplers']:
            for i in (s['input'],s['output']):assert np.array_equal(acc(a,b,i),acc(c,d,i))
        t0,t1=times(a,b,act);v0,v1=times(c,d,other)
        assert (t0,t1)==(v0,v1)
        rows.append(f"| {act['name']} | {t0:.6f} | {t1:.6f} | {t1-t0:.6f} | {v1-v0:.6f} |")
    prim=c['meshes'][0]['primitives'][0]
    attr={k:acc(c,d,i) for k,i in prim['attributes'].items()}
    assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=1e-5)
    assert np.allclose(attr['WEIGHTS_0'].sum(1),1) and attr['JOINTS_0'].max()<len(bones(c))
    oldh=np.ptp(acc(a,b,0)[:,1]);newh=np.ptp(attr['POSITION'][:,1])
    assert abs(oldh-newh)<.00001 and attr['POSITION'][:,1].min()==0
    p,rev=np.unique(attr['POSITION'],axis=0,return_inverse=True)
    index=acc(c,d,prim['indices']).reshape(-1,3);tri=rev.reshape(-1)[index]
    assert len(tri)<=5600
    edges=Counter((int(x),int(y)) for t in tri for x,y in zip(t,np.roll(t,1)))
    assert all(n==1 and edges[(j,i)]==1 for (i,j),n in edges.items())
    def components(n,pairs):
        parent=list(range(n))
        def root(x):
            while x!=parent[x]:x=parent[x]
            return x
        for i,j in pairs:parent[root(i)]=root(j)
        return [root(i) for i in range(n)]
    shells=len(set(components(len(p),edges)))
    assert shells==1
    # Check the final render triangulation, including pairs of faces across UV cuts
    sets=[set(t) for t in tri]
    tree=BVHTree.FromPolygons(p,tri,all_triangles=True)
    assert not [(a,b) for a,b in tree.overlap(tree) if a<b and sets[a].isdisjoint(sets[b])]
    uv=attr['TEXCOORD_0']*1024
    roots=np.array(components(len(uv),((i,j) for t in index for i,j in zip(t,np.roll(t,1)))))
    boxes=[]
    for root in set(roots):
        q=uv[roots==root];boxes.append([q.min(0),q.max(0)])
    least=min(np.max(np.maximum(x[0]-y[1],y[0]-x[1])) for i,x in enumerate(boxes) for y in boxes[:i])
    print('UV islands',len(boxes),'min gutter',least)
    assert least>=8
    e,f,h=uv[index.T];l=f-e;r=h-e
    areas=abs(l[:,0]*r[:,1]-r[:,0]*l[:,1])/2
    assert areas.min()>.01
    v=c['bufferViews'][c['images'][0]['bufferView']]
    jpeg=d[v['byteOffset']:v['byteOffset']+v['byteLength']]
    assert len(c['images'])==1 and jpeg[:2]==b'\xff\xd8' and jpeg==Path('tmp/court.jpg').read_bytes()
    assert list(bpy.data.images.load(os.path.abspath('tmp/court.jpg')).size)==[1024,1024]
    notes=f"""# Ebbcourt · man4a

{len(tri):,} triangles, {len(p):,} welded vertices, {shells} closed shell. Standing height {newh:.6f} m, matching the original {oldh:.6f} m. The soles start at ground level.

One 1024 × 1024 JPEG, quality 98. Base color only. The {len(boxes)} UV islands cover {areas.sum()/1024**2:.1%} of the image with a minimum gutter of {least:.0f} px. No vertex colors. At most {max(np.count_nonzero(attr['WEIGHTS_0'],axis=1))} joint weights per corner.

## Comparison of the two GLBs

Mesh `{names(c,'meshes')[0]}` and material `{names(c,'materials')[0]}` match. All {len(bones(c))} bone names, parent links, rest transforms and inverse bind matrices match.

{', '.join('`'+b+'`' for b in bones(c))}

All {len(rows)} action names and lengths match. Every sampled time and value is identical. Times below are in seconds from the start of each clip's timeline.

| Action | First key | Last key | Original length | Export length |
|---|---:|---:|---:|---:|
"""+'\n'.join(rows)+"""

## Art review

The shoulders fold into themselves on high reaches. There is brief hand and forearm clipping near the head in serve, spike and glad, and the shorts pinch at the knees and hips during the dive. The painted smile stays fixed during sad.
"""
    Path('out/notes.md').write_text(notes)
    print(notes)
def sheet(rig,ob,camera):
    # Workbench flat color pass. Keep the neutral paper and soft contact shadows off the model.
    ob.hide_render=True
    w,h=1600,1340
    objs=[];shadows=[]
    def actor(x,bottom,scale,ang,tilt=0,act=None,t=0,width=400,shadow=80):
        objs.append(snapshot(rig,ob,act,t,az=ang,elev=tilt,x=(x-800)/450,z=(670-bottom)/450,size=scale/450,width=width/450,align=True))
        shadows.append((x,854 if not act else 1290,shadow,12 if not act else 8,.16 if bottom>=851 and (not act or bottom>=1278) else .075))
    for x,a in [(210,0),(608,-pi/2),(983,pi),(1388,-.73)]:actor(x,853,462,a,.026,shadow=117)
    actor(114,1288,177,.44,.055,'ready',13,203,62)
    actor(415,1252,177,-1.30,.064,'dive',13,385,132)
    actor(745,1287,179,1.01,.04,'run',3,237,63)
    actor(980,1289,171,-.52,.046,'set',10,205,67)
    actor(1222,1248,170,.48,.065,'spike',10,235,69)
    actor(1471,1287,166,-.36,.06,'cheer',11,211,63)
    camera('tmp/flat',w*2,h*2,w/450,(0,0,0))
    for obj in objs:bpy.data.objects.remove(obj,do_unlink=True)
    image=bpy.data.images.load(os.path.abspath('tmp/flat.png'))
    rgba=np.empty(w*h*4*4,np.float32)
    image.pixels.foreach_get(rgba)
    rgba=rgba.reshape(h*2,w*2,4)[::-1]
    rgba[:,:,:3]*=rgba[:,:,3:]
    rgba=rgba.reshape(h,2,w,2,4).mean(axis=(1,3))
    x=np.arange(w,dtype=np.float32)[None,:];y=np.arange(h,dtype=np.float32)[:,None]
    paper=np.array([.958,.967,.935],dtype='f')+(.015*np.cos((x-799)*.003)-.017*np.cos(y*.0031))[:,:,None]
    paper[905:]=np.array([.797,.899,.883],dtype='f')+(.035*np.exp(-((x-799)/696)**2)+.026*(y[905:]-905)/435)[:,:,None]
    for px,py,rx,ry,opacity in shadows:
        strength=np.exp(-((x-px)/rx)**2-((y-py)/ry)**2)
        paper-=strength[:,:,None]*opacity*np.array([.98,.84,.77],'f')
    rgba[:,:,:3]+=paper*(1-rgba[:,:,3:])
    rgba[:,:,3]=1
    img=bpy.data.images.new('Turnaround',width=w,height=h,alpha=False)
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.file_format='PNG';img.filepath_raw=os.path.abspath('out/sheet.png');img.save()
def reopen():
    # Render the actual delivered asset after a full re-import.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dst))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    ob=next(o for o in scene.objects if o.type=='MESH')
    assert len(rig.data.bones)==14 and len(bpy.data.actions)==13
    assert ob.name=='soft'
    nt=ob.data.materials[0].node_tree
    nt.nodes.active=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    return scene,rig,ob
def distance(rig,ob,camera):
    ob.hide_render=True
    objs=[]
    for x,angle,act,frame,dist in [(-4.55,pi,'idle',12,8),(-3.15,pi-.28,'run',6,6),(-1.44,pi+.14,'block',12,5),(.6,-pi+.54,'pass',11,6),(3.6,-.29,'glad',7,3)]:
        objs.append(snapshot(rig,ob,act,frame,angle,.147,x=x,z=-1.73,size=6/dist,align=True))
    camera('tmp/distance',1470,622,11.8,(0,0,.21))
    for obj in objs:bpy.data.objects.remove(obj,do_unlink=True)
