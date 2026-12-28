import bpy, math, json,struct
import numpy as np
from model import *
import glb
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
# Reconcile winding across all shared edges including the inserts.
def orient():
    ed=defaultdict(list)
    for i,(f,*_) in enumerate(faces):
        for a,b in zip(f,f[1:]+f[:1]):
            ed[tuple(sorted((a,b)))].append((i,a<b))
    nbr=defaultdict(list)
    for e,links in ed.items():
        assert len(links)<=2
        if len(links)==2:
            (a,u),(b,v)=links
            nbr[a].append((b,u==v));nbr[b].append((a,u==v))
    seen={};parts=[]
    for i in range(len(faces)):
        if i in seen:continue
        q=[i];seen[i]=False
        for a in q:
            for b,flip in nbr[a]:
                k=seen[a]^flip
                if b not in seen:seen[b]=k;q.append(b)
                assert seen[b]==k
        vol=0
        cen=sum((V(verts[k]) for k in faces[i][0]),V())/3
        for t in q:
            a,b,c=[V(verts[k])-cen for k in faces[t][0]]
            vol+=a.cross(b).dot(c)*(-1 if seen[t] else 1)
        for t in q:
            if seen[t]^(vol<0):
                f,c,tag,u,v,b=faces[t]
                faces[t]=(f[::-1],c,tag,u[::-1],v[::-1],b)
        parts.append(q)
    print('components',[(faces[q[0]][2],len(q)) for q in parts])
    return parts
def diagnostics(parts):
    tree=BVHTree.FromPolygons(verts,[f[0] for f in faces],all_triangles=True)
    inter=set()
    for a,b in tree.overlap(tree):
        if a<b and not set(faces[a][0])&set(faces[b][0]):inter.add((a,b))
    print('intersections',len(inter),Counter((faces[a][2],faces[b][2]) for a,b in inter))
    with open('tmp/cross.txt','w') as f:
        for a,b in sorted(inter):
            for k in [a,b]:
                idx,c,t,u,v,_=faces[k]
                print(t,c,np.mean(v,0).round(1),np.mean([verts[i] for i in idx],axis=0).round(3),end=' ',file=f)
            print(file=f)
    return tree
# Maximal empty rectangles, allow rotation. 12 texel gutters.
def layout():
    sz=1024
    def pack(scale):
        rs=[(0,0,sz,sz)]
        out={}
        for i,(_,ww,hh) in sorted(enumerate(charts),key=lambda z:-max(z[1][1:])):
            w,h=round(ww*scale)+12,round(hh*scale)+12
            opts=[(min(W-a,H-b),max(W-a,H-b),x,y,a,b,r) for x,y,W,H in rs for a,b,r in [(w,h,0),(h,w,1)] if a<=W and b<=H]
            if not opts:return
            _,_,x,y,a,b,r=min(opts)
            out[i]=(x+6,y+6,a-12,b-12,r)
            tmp=set()
            for X,Y,W,H in rs:
                if X>=x+a or Y>=y+b or X+W<=x or Y+H<=y:tmp.add((X,Y,W,H));continue
                if X<x:tmp.add((X,Y,x-X,H))
                if Y<y:tmp.add((X,Y,W,y-Y))
                if X+W>x+a:tmp.add((x+a,Y,X+W-x-a,H))
                if Y+H>y+b:tmp.add((X,y+b,W,Y+H-y-b))
            rs=[(l,t,w,h) for l,t,w,h in sorted(tmp) if min(w,h)>12 and not any((l,t,w,h)!=(L,T,W,H) and l>=L and t>=T and l+w<=L+W and t+h<=T+H for L,T,W,H in tmp)]
        return out
    scale=math.sqrt(1024**2/sum((w+12)*(h+12) for _,w,h in charts))
    while not (rects:=pack(scale)):scale-=.006
    print('atlas',len(charts),round(scale,3),sum(w*h for x,y,w,h,r in rects.values())/1024**2)
    atlas=[]
    for f,c,tag,u,v,lit in faces:
        x,y,w,h,r=rects[c]
        atlas.append([(x+(1-b)*w,y+a*h) if r else (x+a*w,y+b*h) for a,b in u])
    return np.array(atlas)
def buildmesh(rig):
    ob=bpy.data.objects['frame']
    for o in list(bpy.context.scene.objects):
        if o.type=='MESH' and o.name not in ('frame','frame-light'):bpy.data.objects.remove(o,do_unlink=True)
    m=bpy.data.meshes.new('windbend')
    m.from_pydata(verts,[],[f[0] for f in faces]);m.update()
    norms=np.array([v.normal[:] for v in m.vertices])
    return norms
def bakeao(tree,norms):
    vals=[]
    directions=[V((math.cos(i*2.39996)*math.sqrt(1-z*z),math.sin(i*2.39996)*math.sqrt(1-z*z),z)) for i in range(112) for z in [(i+.5)/56-1]]
    for p,n in zip(verts,norms):
        N=V(n);P=V(p)+.004*N
        total=oc=0
        for D in directions:
            a=N.dot(D)
            if a<=0:continue
            w=a*(1.32+D.z*.63)
            total+=w
            d=tree.ray_cast(P,D,.46)[3]
            if d is not None:oc+=w*max(0,1-d/.46)**1.6
        vals.append(1-.62*oc/max(1,total))
    return np.array(vals)
def bake(uv,norms,ao):
    import paint
    S=2
    P=np.array(verts); resolution=1024*S
    pixels=np.zeros((resolution,resolution,3),np.float32)
    data=np.column_stack((P,norms,ao))
    sets=defaultdict(list)
    for t,(ids,c,tag,u,v,lit) in enumerate(faces):sets[tag].append(t)
    im=bpy.data.images.load(basepath('concept.png'))
    rgba=np.asarray(im.pixels[:],dtype=np.float32).reshape(im.size[1],im.size[0],4)[::-1,:,:3]
    paint.ref=255*np.maximum(0,np.where(rgba<.0031308,12.92*rgba,1.055*rgba**(1/2.4)-.055))
    for tag,group in sets.items():
        pix=[];attrs=[]
        for t in group:
            ids,c,_,u,v,lit=faces[t]
            xy=uv[t]*S-.5
            (x1,y1),(x2,y2)=np.floor(xy.min(0)).astype(int),np.ceil(xy.max(0)).astype(int)
            yy,xx=np.mgrid[y1:y2+1,x1:x2+1]
            bc=np.stack((xx.ravel(),yy.ravel(),np.ones(xx.size)),axis=1)@np.linalg.inv(np.column_stack((xy,np.ones(3))))
            valid=np.all(bc>=-1e-5,axis=1)
            pix.append((yy*resolution+xx).ravel()[valid])
            attrs.append(bc[valid]@np.column_stack((data[list(ids)],v,u)))
        ids=np.concatenate(pix);A=np.concatenate(attrs)
        col=paint.color(tag,*A.T)
        pixels.reshape(-1,3)[ids]=np.clip(col,1,255)
    coverage=(pixels[:,:,0]>0).reshape(1024,S,1024,S).sum(axis=(1,3))
    pixels=pixels.reshape(1024,S,1024,S,3).sum(axis=(1,3))/np.maximum(coverage[:,:,None],1)
    mask=pixels[:,:,0]>0
    print('used area',np.mean(mask))
    # recover coverage of partly filled pixels bordering caps
    for i in range(10):
        for dim,d in ((0,1),(1,-1),(0,-1),(1,1)):
            inds=~mask&np.roll(mask,d,axis=dim)
            pixels[inds]=np.roll(pixels,d,axis=dim)[inds]
            mask[inds]=True
    savejpeg(pixels)
import os
def basepath(f):return os.path.abspath(f)
def savejpeg(p):
    # generated byte image contains sRGB bytes
    img=bpy.data.images.new('paint',1024,1024,alpha=False,float_buffer=False)
    img.colorspace_settings.name='sRGB'
    a=np.ones((1024,1024,4),dtype='f');a[:,:,:3]=p[::-1]/255
    img.pixels.foreach_set(a.ravel())
    img.filepath_raw=basepath('tmp/paint.jpg')
    img.file_format='JPEG';img.save(quality=99)
    return img
def bind(rig,uv,norms):
    image=bpy.data.images.load(basepath('tmp/paint.jpg'))
    meshes=[]
    for lit,name,mat in [(False,'frame','solid'),(True,'frame-light','lit_shine')]:
        ob=bpy.data.objects[name]
        m=bpy.data.meshes.new(name+'_surface')
        ids=[i for i,f in enumerate(faces) if bool(f[-1])==lit]
        src=np.array([faces[i][0] for i in ids]).ravel()
        sel,inv=np.unique(src,return_inverse=True)
        m.from_pydata([verts[i] for i in sel],[],inv.reshape(-1,3).tolist())
        m.update();m.shade_smooth()
        m.normals_split_custom_set_from_vertices(norms[sel].tolist())
        ob.data=m;ob.vertex_groups.clear()
        for b in rig.data.bones:ob.vertex_groups.new(name=b.name)
        for i,j in enumerate(sel):
            for k,w in weights[j].items():ob.vertex_groups[k].add([i],w,'REPLACE')
        layer=m.uv_layers.new(name='Paint')
        uvv=(uv[ids].reshape(-1,2)/1024)*[1,-1]+[0,1]
        layer.data.foreach_set('uv',uvv.astype('f').ravel())
        material=bpy.data.materials[mat];m.materials.append(material)
        nt=material.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image
        shader=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        nt.links.new(tex.outputs[0],shader.inputs[0])
        meshes.append(ob)
    bpy.context.view_layer.update()
    return meshes
# Retain exact sampled animation keys (including STEP interpolation), skin,
# nodes and inverse bind matrices from the imported source GLB.
result='out/lh-windbend-rider-kit.glb'
def export(meshes):
    src=glb.GLB('refs/rider-kit.glb')
    j=src.j
    j['asset']={'version':'2.0','generator':'Blender 5.1 / Windbend'}
    data=bytearray()
    def add(blob):
        while len(data)%4:data.append(0)
        i=len(views)
        views.append(dict(byteOffset=len(data),byteLength=len(blob),buffer=0))
        data.extend(blob)
        return i
    old=j['bufferViews'];views=j['bufferViews']=[]
    maps={}
    for i,v in enumerate(old[10:],10):
        l=v.get('byteOffset',0);maps[i]=add(src.d[l:l+v['byteLength']])
    old=j['accessors'];ac=j['accessors']=[]
    for a in old[10:]:
        a['bufferView']=maps[a['bufferView']];ac.append(a)
    j['skins'][0]['inverseBindMatrices']-=10
    for a in j['animations']:
        for s in a['samplers']:
            s['input']-=10;s['output']-=10
            t=ac[s['input']]
            arr=np.frombuffer(data,dtype='<f4',count=t['count'],offset=views[t['bufferView']]['byteOffset']).copy()
            t.update(min=[float(arr.min())],max=[float(arr.max())])
    def attribute(a,kind=5126,mm=False):
        ar=np.asarray(a,dtype={5126:'<f4',5121:'B',5123:'<u2'}[kind])
        v=add(ar.tobytes())
        ac.append(dict(bufferView=v,count=len(a),componentType=kind,type='VEC%d'%ar.shape[1] if ar.ndim==2 else 'SCALAR'))
        if mm:ac[-1].update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        return len(ac)-1
    bones=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    for i,o in enumerate(meshes):
        m=o.data
        # split only chart borders
        d={};p=[];n=[];u=[];w=[];b=[];idx=[]
        for loop,k in zip(m.loops,m.uv_layers.active.data):
            key=(loop.vertex_index,*k.uv)
            if key not in d:
                v=m.vertices[loop.vertex_index]
                d[key]=len(p);p.append((v.co.x,v.co.z,-v.co.y))
                N=m.corner_normals[loop.index].vector
                n.append((N.x,N.z,-N.y));u.append([k.uv.x,1-k.uv.y])
                groups=sorted([(g.weight,bones.index(o.vertex_groups[g.group].name)) for g in v.groups],reverse=True)
                assert 0<len(groups)<=4
                ww,bb=zip(*(groups+[(0,0)]*(4-len(groups))))
                w.append(ww);b.append(bb)
            idx.append(d[key])
        j['meshes'][i]['primitives'][0]=dict(attributes=dict(POSITION=attribute(p,mm=True),NORMAL=attribute(n),TEXCOORD_0=attribute(u),JOINTS_0=attribute(b,5121),WEIGHTS_0=attribute(w)),indices=attribute(idx,5123),material=i)
    j['images']=[dict(mimeType='image/jpeg',bufferView=add(open('tmp/paint.jpg','rb').read()))]
    j['textures']=[dict(source=0)]
    j['materials']=j['materials'][:2]
    j['extensionsUsed']=['KHR_materials_unlit']
    for mat in j['materials']:
        mat.pop('emissiveFactor',None)
        mat.pop('doubleSided',None)
        mat['extensions']={'KHR_materials_unlit':{}}
        mat['pbrMetallicRoughness']={'baseColorTexture':dict(index=0)}
    j['buffers']=[dict(byteLength=len(data))]
    while len(data)%4:data.append(0)
    raw=json.dumps(j,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    open(result,'wb').write(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(data)+28,len(raw),b'JSON')+raw+struct.pack('<I4s',len(data),b'BIN\0')+data)
def run(rig):
    parts=orient()
    import skin;skin.refine(rig)
    tree=diagnostics(parts)
    uv=layout()
    norms=buildmesh(rig)
    ao=bakeao(tree,norms)
    bake(uv,norms,ao)
    meshes=bind(rig,uv,norms)
    export(meshes)
    return parts
