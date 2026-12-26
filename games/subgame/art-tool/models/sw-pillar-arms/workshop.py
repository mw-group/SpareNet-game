"""Construction in millimetres along the three game axes. UV coordinates in atlas pixels, top down."""
import numpy as np, bpy, bmesh, math, json, struct
from mathutils import Vector,Matrix
from math import pi,sin,cos,sqrt,atan2
from pathlib import Path
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
def xyz(p):return (p[0],-p[2],p[1])
def rest_grip():
    data=Path('refs/sw-hero.glb').read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+size])
    skin=g['skins'][0]
    i=next(i for i,k in enumerate(skin['joints']) if g['nodes'][k]['name']=='gripR')
    a=g['accessors'][skin['inverseBindMatrices']]
    v=g['bufferViews'][a['bufferView']]
    p=28+size+v.get('byteOffset',0)+a.get('byteOffset',0)+i*v.get('byteStride',64)
    mat=Matrix(np.frombuffer(data,offset=p,dtype='<f4',count=16).reshape(4,4).T)
    return mat.inverted().translation

class Surface:
    def __init__(self,name):
        self.name=name
        self.v=[]; self.f=[]; self.uv=[]; self.w=[]
    def point(self,p,joint=None):
        self.v.append(tuple(p)); self.w.append(joint)
        return len(self.v)-1
    def poly(self,vertices,tex):
        self.f.append(tuple(vertices));self.uv.append(tex)
    def grid(self,a,b,uv1,uv2):
        for i in range(len(a)):
            j=(i+1)%len(a)
            self.poly((a[i],a[j],b[j],b[i]),(uv1[i],uv1[i+1],uv2[i+1],uv2[i]))
    def build(self,mat,arm=None,seam=0):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata([tuple(q*.001 for q in xyz(p)) for p in self.v],[],self.f)
        mesh.update()
        uv=mesh.uv_layers.new(name='Ink')
        for p,coords in zip(mesh.polygons,self.uv):
            for l,(u,v) in zip(p.loop_indices,coords):
                assert 0<=u<=512 and 0<=v<=512,(u,v)
                uv.data[l].uv=(u/512,1-v/512)
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert sum(not e.is_manifold for e in bm.edges)==seam,self.name
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(mesh);bm.free();mesh.update()
        mesh.calc_loop_triangles()
        print(self.name,'V',len(mesh.vertices),'T',len(mesh.loop_triangles),flush=True)
        o=bpy.data.objects.new(self.name,mesh);bpy.context.collection.objects.link(o)
        mesh.materials.append(mat)
        if arm:
            o.parent=arm
            o.modifiers.new('Rig','ARMATURE').object=arm
            for name in set(self.w):
                o.vertex_groups.new(name=name).add([i for i,w in enumerate(self.w) if w==name],1,'REPLACE')
        return o

def material(name,grey):
    # Keep the paper highlights neutral. Warm graphite in the half-tones.
    g=np.clip(grey,7,253)
    tone=(1-np.abs(g-128)/128)**.55
    rgb=np.stack((g+tone*2.9,g+tone*.35,g-tone*3.1,g*0+255),-1)/255
    im=bpy.data.images.new(name,512,512,alpha=False,float_buffer=True)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.ascontiguousarray(rgb[::-1],dtype='f').ravel())
    settings=bpy.context.scene.render.image_settings
    settings.file_format='JPEG';settings.color_mode='RGB';settings.quality=98
    path=str(Path('tmp',name+'.jpg').absolute())
    im.file_format='JPEG';im.filepath_raw=path
    im.save(quality=98)
    tex=bpy.data.images.load(path,check_existing=False)
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    t=mat.node_tree;t.nodes.clear()
    output=t.nodes.new('ShaderNodeOutputMaterial')
    brush=t.nodes.new('ShaderNodeTexImage');brush.image=tex
    em=t.nodes.new('ShaderNodeEmission')
    t.links.new(brush.outputs[0],em.inputs['Color'])
    t.links.new(em.outputs[0],output.inputs[0])
    t.nodes.active=brush
    return mat

def glb(path,objects,mat,arm=None):
    # Write the evaluated Blender topology directly. Retain coincident UV splits,
    # a single base-colour sampler, exact joint names and the bind matrices.
    g={'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Office of Measures'},
       'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],
       'extensionsUsed':['KHR_materials_unlit'],'materials':[{'name':mat.name,
       'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1},
       'extensions':{'KHR_materials_unlit':{}}}], 'textures':[{'source':0}]}
    data=bytearray()
    def view(blob,target=None):
        data.extend(b'\0'*(-len(data)%4))
        v={'buffer':0,'byteOffset':len(data),'byteLength':len(blob)}
        if target:v['target']=target
        g['bufferViews'].append(v);data.extend(blob);return len(g['bufferViews'])-1
    def acc(arr,typ,dtype='<f4',target=34962,bounds=False):
        a=np.asarray(arr,dtype=dtype)
        o={'bufferView':view(a.tobytes(),target),'componentType':5126 if dtype=='<f4' else 5123,
           'type':typ,'count':len(a)}
        if bounds:o.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        g['accessors'].append(o);return len(g['accessors'])-1
    roots=g['scenes'][0]['nodes'];nodes=g['nodes']
    if arm:
        bones=list(arm.data.bones)
        roots.append(0); nodes.append(dict(name=arm.name,children=[1]))
        order={b.name:i for i,b in enumerate(bones)}
        iv=[]
        for bone in bones:
            world=C @ bone.matrix_local
            iv.append(list(world.inverted().transposed()))
            loc=world if not bone.parent else bone.parent.matrix_local.inverted()@bone.matrix_local
            q=loc.to_quaternion().normalized()
            node=dict(name=bone.name,translation=list(loc.translation))
            if abs(q.w)<.999999:node['rotation']=[q.x,q.y,q.z,q.w]
            if bone.children:node['children']=[order[b.name]+1 for b in bone.children]
            nodes.append(node)
        g['skins']=[dict(name=arm.name,inverseBindMatrices=acc(iv,'MAT4',target=None),
                         joints=list(range(1,len(bones)+1)),skeleton=1)]
    for ob in objects:
        m=ob.data;m.calc_loop_triangles()
        idx=[];keys={};ps=[];ns=[];uv=[];j=[];w=[]
        for tri in m.loop_triangles:
            for l in tri.loops:
                i=m.loops[l].vertex_index
                v=m.vertices[i]
                co=m.uv_layers.active.data[l].uv
                k=(i,co.x,co.y)
                if k not in keys:
                    keys[k]=len(ps)
                    ps.append(tuple(C.to_3x3()@v.co));ns.append(tuple(C.to_3x3()@v.normal))
                    uv.append((co.x,1-co.y))
                    if ob.parent:
                        group=ob.vertex_groups[v.groups[0].group]
                        j.append([order[group.name],0,0,0]);w.append([1,0,0,0])
                idx.append(keys[k])
        attrs=dict(POSITION=acc(ps,'VEC3',bounds=True),NORMAL=acc(ns,'VEC3'),TEXCOORD_0=acc(uv,'VEC2'))
        node=dict(name=ob.name,mesh=len(g['meshes']))
        if ob.parent:
            attrs.update(JOINTS_0=acc(j,'VEC4','<u2'),WEIGHTS_0=acc(w,'VEC4'))
            node['skin']=0
        roots.append(len(nodes));nodes.append(node)
        g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attrs,indices=acc(idx,'SCALAR','<u2',34963),material=0)]))
    name=mat.name
    g['images']=[dict(name=name,bufferView=view(Path('tmp',name+'.jpg').read_bytes()),mimeType='image/jpeg')]
    data.extend(b'\0'*(-len(data)%4));g['buffers']=[dict(byteLength=len(data))]
    meta=json.dumps(g,separators=(',',':')).encode();meta+=b' '*(-len(meta)%4)
    Path('out',path+'.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(meta)+len(data),len(meta),0x4e4f534a)+meta+struct.pack('<II',len(data),0x004e4942)+data)

# Marks made in local coordinates so light, turning striations, burrs and cast shadows
# follow the corresponding piece of metal and continue through the unwrap cuts.
def sat(v):return np.clip(v,0.,1.)
def mix(a,b,t):return a+(b-a)*sat(t)
def band(d,w=1,soft=.5):return sat(.5+(w-abs(d))/soft)
def pulse(d,a,b,s=.5):return sat(.5+(d-a)/s)*sat(.5+(b-d)/s)
def fog(d,r):return np.exp(-(d/r)**2)
rng=np.random.default_rng(4237)
pool=rng.normal(0,1,(512,512)).astype('f')
def wash(x,y,seed=0):
    x=x+seed*37.6;y=y-seed*21.1
    ix=np.floor(x).astype('i');iy=np.floor(y).astype('i')
    sx=x-ix;sy=y-iy
    i=ix%512;j=iy%512;k=(ix+1)%512;l=(iy+1)%512
    return ((pool[j,i]*(1-sx)+pool[j,k]*sx)*(1-sy)+(pool[l,i]*(1-sx)+pool[l,k]*sx)*sy)
def grain(x,y):
    return 5*wash(x*.57,y*.57,1)+9*wash(x*.18,y*.18,2)+10*wash(x*.08,y*.06,3)+8*wash(x*.032,y*.019,4)
def seal(g,x,y,size,ink=28):
    x=x/size;y=y/size
    d=abs(x)+abs(y)
    h=x-.29*y
    mark=band(d-.94,.085,.07)+sat((.20*(1-abs(y)/.65)-abs(h))/.06+.5)*(1-band(y+.34*x,.065,.05))
    return mix(g,ink,mark)
def pin(g,x,y,r):
    d=np.hypot(x,y)
    g=mix(g,18,fog(np.hypot(x-r*.28,y+r*.4),r*1.35)*1.5)
    g=mix(g,94+64*(y-x)/r+70*fog(d-r*.8,r*.09),sat(.5+(r-d)))
    return mix(g,246,fog(np.hypot(x+r*.32,y-r*.46),r*.25)*1.3)
def wrap(u,v,width,step):
    t=v/step+.64*u
    s=t%1
    oc=wash(u*17,v*.1,66)*6+grain(u*180,v)*.54
    lit=16+47*fog(u-.23,.135)+17*fog(u-.74,.2)
    g=lit+oc+21*(1-s)-31*fog(s-.945,.16)+32*fog(s-.08,.075)
    g+=44*band(s-.055,.017,.034)*sat(oc/16+.54)
    g+=20*pulse(s,.13,.18,.035)*sat(oc/13)
    return g

def swipe(x,y,x1,y1,x2,y2,r,seed):
    """One dragged brush. Shorter bristles skip near the end of the stroke."""
    dx=x2-x1;dy=y2-y1
    L=math.hypot(dx,dy)
    t=((x-x1)*dx+(y-y1)*dy)/L**2
    n=((x-x1)*dy-(y-y1)*dx)/L
    n=n+r*.14*wash(t*3,n/r,seed)+.42*wash(x*.32,y*.32,seed)
    bristle=wash(n*1.06,t*1.7,seed+1)
    skip=wash(x*.51,y*.51,seed+2)
    pressure=sat(1.24-.68*t+bristle*.25+skip*.15)
    width=r*(1.05-.81*t+.20*bristle)
    mask=band(n,width,r*.25+.21)
    return pressure*mask*pulse(t,.03+bristle*.05,.93+bristle*.16,.065)
