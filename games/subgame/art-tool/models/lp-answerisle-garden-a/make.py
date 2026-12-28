"""Build the garden set in Blender 5.1 with node blender.mjs make.py.
Optional arguments after make.py
    refs                    render the original GLBs
    view check audit close  inspect the exports without writing to them
    flowers castle large    iterate on just the named props
    fast                    reuse the current texture for geometry tests
Rebuild the whole set after artwork changes so every file has the same atlas.
"""
import bpy,sys,os,json,math,struct,collections
from mathutils import Vector, Matrix
import numpy as np
from math import sin,cos,pi,tau
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
Path("out").mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
keys='birdbath castle flowers garland hammock parasol'.split()
budgets=dict(zip(keys,[790,880,2060,1210,770,2680]))
def unpack(path):
    b=Path(path).read_bytes()
    l=struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:l+20])
    binary=b[28+l:]
    def buf(i):
        v=j['bufferViews'][i]
        off=v.get('byteOffset',0)
        return binary[off:off+v['byteLength']]
    def arr(i):
        a=j['accessors'][i]
        t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        ar=np.frombuffer(buf(a['bufferView']),t,offset=a.get('byteOffset',0),count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]).reshape(a['count'],-1)
        if a.get('normalized',False):ar=ar.astype(float)/np.iinfo(t).max
        return ar
    r={}
    for n in j['nodes']:
        m=j['meshes'][n['mesh']]
        p,=m['primitives']
        a={k:arr(v) for k,v in p['attributes'].items()}
        a['mat']=j['materials'][p['material']]['name']
        a['faces']=arr(p['indices']).reshape(-1,3)
        a['mesh']=m['name']
        a['pos']=a['POSITION'][:,[0,2,1]]*[1,-1,1]
        r[n['name']]=a
    return r,j,buf
refs={key:unpack('refs/x-'+key+'.glb')[0] for key in keys}
def lin(c):
    return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c):
    return np.where(c<.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055)
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def place(name,pos,faces):
    me=bpy.data.meshes.new(name)
    me.from_pydata(pos,[],faces)
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    return ob
def emit(name,clr=None):
    m=bpy.data.materials.new(name)
    if not m.node_tree:m.use_nodes=True
    tr=m.node_tree
    tr.nodes.clear()
    e=tr.nodes.new('ShaderNodeEmission')
    if clr is not None:e.inputs[0].default_value=(*lin(np.array(clr)/255),1)
    tr.links.new(e.outputs[0],tr.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m,tr,e
def render(w,h,path,bg=(246,241,225),samples=4):
    sc=bpy.context.scene
    ca=bpy.data.cameras.new('Camera')
    ob=bpy.data.objects.new('Camera',ca)
    sc.collection.objects.link(ob)
    ob.location=(0,0,5000)
    ca.type='ORTHO'; ca.ortho_scale=max(w,h); ca.clip_end=15000
    sc.camera=ob
    sc.world=bpy.data.worlds.new('World')
    sc.world.color=lin(np.array(bg)/255)
    if sc.world.node_tree: sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(*lin(np.array(bg)/255),1)
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'; sc.cycles.samples=samples
    sc.cycles.max_bounces=1;sc.cycles.use_denoising=False
    sc.cycles.pixel_filter_type='BOX'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)
def proj(az,el):
    a=math.radians(az);b=math.radians(el)
    return np.array([[cos(a),sin(a),0],[-sin(a)*sin(b),cos(a)*sin(b),cos(b)],[sin(a)*cos(b),-cos(a)*cos(b),sin(b)]])
def reference():
    clear()
    m,tr,e=emit('reference')
    vc=tr.nodes.new('ShaderNodeAttribute');vc.attribute_name='dye'
    tr.links.new(vc.outputs[0],e.inputs[0])
    for i,key in enumerate(keys):
        for k,a in refs[key].items():
            pos=a['pos']
            cc=(srgb(a['COLOR_0'])*255).round().astype(int)
            print(key,k)
            for c,n in collections.Counter(map(tuple,cc.tolist())).most_common(22):
                subset=pos[(cc==c).all(axis=1)]
                print('%02x%02x%02x'%c,n,subset.min(0).round(3), subset.max(0).round(3))
        for j,view in enumerate([(17,24),(-153,41)]):
            mat=proj(*view)
            p=np.vstack([a['pos'] for a in refs[key].values()])@mat.T
            s=min(388/np.ptp(p[:,0]),360/np.ptp(p[:,1]))
            mid=(p.max(0)+p.min(0))/2
            for a in refs[key].values():
                ob=place(key,(a['pos']@mat.T-mid)*s+[(i%2*2+j-1.5)*400,(1-i//2)*380,0],a['faces'])
                ca=ob.data.color_attributes.new('dye','FLOAT_COLOR','POINT')
                ob.data.update();ca.data.foreach_set('color',np.column_stack((a['COLOR_0'],np.ones(len(a['pos'])))).astype('f').ravel())
                ob.data.materials.append(m)
    render(1600,1140,'reference.png')
if 'refs' in args:reference()

# Every parameter domain has its own gutter. Coordinates start at the lower left.
rects={
'bath':(0,0,288,256), 'robin':(288,0,192,128),'bluebird':(288,128,192,128),
'water':(480,0,176,176),'rope':(480,176,176,80),'sling':(656,0,368,256),
'post':(0,256,128,256), 'timber':(128,256,96,256),
'sun':(224,256,176,128),'melon':(224,384,176,128),'mint':(400,256,176,128),'pillow':(400,384,176,128),
'box':(576,256,448,110),'soil':(576,366,448,78),'edging':(576,444,448,68),
**{f'bloom{i}':(128*i,512,128,128) for i in range(4)},
'leaf':(0,640,108,128),'end':(108,640,134,128),'pail':(242,640,160,128),'flag':(402,640,110,128),
'coral':(512,512,166,256),'milk':(678,512,166,256),'lining':(844,512,180,256),
'lagoon':(0,768,144,256),'lemon':(144,768,144,256),'slats':(288,768,152,256),
'keep':(440,768,188,256),'tower':(628,768,184,156),'gate':(812,768,212,156),
'sand':(628,924,183,100),'deck':(811,924,107,100),'shell':(918,924,106,100)}
def uv(tile,u,v):
    assert -.00001<=u<=1.00001 and -.00001<=v<=1.00001,(tile,u,v)
    x,y,w,h=rects[tile]
    return ((x+5+(w-10)*u)/1024, (y+5+(h-10)*v)/1024)
def unit(p):
    return np.array(p)/np.linalg.norm(p)
def interp(p,q,r):
    return np.array(p)*(1-r)+np.array(q)*r
def arc(i,n,phase=0):
    return np.array((cos(phase+tau*i/n),sin(phase+tau*i/n)))
def pt(p,z):
    return (*p,z)
class Surface:
    def __init__(self):
        self.pos=[];self.faces=[];self.tex=[]
    def v(self,p):
        self.pos.append(np.array(p,dtype=float));return len(self.pos)-1
    def line(self,vs):
        return [self.v(p) for p in vs]
    def ring(self,n,r,z,c=(0.,0.),phase=0):
        return self.line([pt(np.array(c)+r*arc(i,n,phase),z) for i in range(n)])
    def f(self,inds,tile,coords,flip=False):
        points=[uv(tile,*p) for p in coords]
        order=list(range(len(inds)))
        if len(order)==4:
            # triangulate along shortest diagonal
            a,b,c,d=[self.pos[i] for i in inds]
            if np.linalg.norm(c-a)>np.linalg.norm(d-b)+1e-6:order=[1,2,3,0]
        for i in range(1,len(order)-1):
            k=[order[0],order[i],order[i+1]]
            if flip:k.reverse()
            self.faces.append([inds[j] for j in k])
            self.tex.extend(points[j] for j in k)
    def band(self,b,t,tile,y0,y1,reps=1,offset=0,flip=False,span=(0,1),loop=True):
        # join equal rings, or transition between different resolutions
        m,n=len(b)-int(not loop),len(t)-int(not loop)
        i=j=0
        while i<m or j<n:
            l=(i+1)*n;r=(j+1)*m
            I=i+(l<=r);J=j+(r<=l)
            start=math.floor((i/m+j/n)*.5*reps+offset+1e-7)
            def u(x):return span[0]+(span[1]-span[0])*(x*reps+offset-start)
            p=[b[i%len(b)]];q=[(u(i/m),y0)]
            if i!=I:p.append(b[I%len(b)]);q.append((u(I/m),y0))
            if j!=J:p.append(t[J%len(t)]);q.append((u(J/n),y1))
            p.append(t[j%len(t)]);q.append((u(j/n),y1))
            self.f(p,tile,q,flip)
            i,j=I,J
    def strip(self,rings,tile,ts,**kwargs):
        for i in range(len(rings)-1):self.band(rings[i],rings[i+1],tile,ts[i],ts[i+1],**kwargs)
    def disk(self,b,cen,tile,y0,y1,reps=1,flip=False):
        n=len(b)
        for i in range(n):
            x=(i*reps/n+1e-7)%1
            self.f([b[i],b[(i+1)%n],cen],tile,[(x,y0),(x+reps/n,y0),(x+reps/(2*n),y1)],flip)
    def build(self,name,ref):
        pos=np.array(self.pos);lo=ref['pos'].min(0);hi=ref['pos'].max(0)
        self.scale=(hi-lo)/np.ptp(pos,axis=0)
        pos=lo+(pos-pos.min(0))*self.scale
        print(name,len(pos),len(self.faces),self.scale.round(3))
        ob=place(name,pos.tolist(),self.faces)
        me=ob.data
        assert not me.validate()
        u=me.uv_layers.new(name='Island')
        u.data.foreach_set('uv',np.array(self.tex,dtype='f').ravel())
        for p in me.polygons:p.use_smooth=True
        me.update()
        return ob
def export(key,obs):
    # Pack the evaluated Blender triangles, splitting only UV seams.
    data=bytearray(); j={'asset':{'version':'2.0','generator':'Blender 5.1 / Island garden'},'scene':0,
      'scenes':[{'nodes':list(range(len(obs)))}],'nodes':[],'meshes':[],'materials':[],
      'textures':[{'sampler':0,'source':0}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
      'extensionsUsed':['KHR_materials_unlit'],'bufferViews':[],'accessors':[]}
    def buf(b,**kwargs):
        k=len(j['bufferViews'])
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(b),**kwargs))
        data.extend(b);data.extend(b'\0'*(-len(data)%4));return k
    def arr(t,a):
        a=np.array(a,dtype='<u2' if t=='SCALAR' else '<f4')
        v=buf(a.tobytes(),target=34963 if t=='SCALAR' else 34962)
        j['accessors'].append(dict(bufferView=v,count=len(a),type=t,componentType=5123 if t=='SCALAR' else 5126,min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist()))
        return len(j['accessors'])-1
    for i,(name,ob) in enumerate(obs.items()):
        me=ob.data
        def yup(v):return v.x,v.z,-v.y
        inds=[];pos=[];norm=[];tex=[];seen={}
        for l in me.loops:
            idx=l.vertex_index
            x,y=me.uv_layers.active.data[l.index].uv
            id=(idx,round(x,7),round(y,7))
            if id not in seen:
                seen[id]=len(pos)
                pos.append(yup(me.vertices[idx].co));norm.append(yup(me.vertices[idx].normal));tex.append((x,1-y))
            inds.append(seen[id])
        attr={'POSITION':arr('VEC3',pos),'NORMAL':arr('VEC3',norm),'TEXCOORD_0':arr('VEC2',tex)}
        j['nodes'].append(dict(mesh=i,name=name))
        j['meshes'].append(dict(name=name,primitives=[dict(attributes=attr,material=i,indices=arr('SCALAR',inds))]))
        j['materials'].append(dict(name=refs[key][name]['mat'],doubleSided=True,extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=1)))
    j['images']=[{'bufferView':buf(Path('atlas.jpg').read_bytes()),'mimeType':'image/jpeg','name':'Island'}]
    j['buffers']=[{'byteLength':len(data)}]
    h=json.dumps(j,separators=(',',':')).encode()
    h+=b' '*(-len(h)%4)
    Path('out/x-'+key+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,len(h)+len(data)+28,len(h),0x4e4f534a)+h+struct.pack('<I4s',len(data),b'BIN\0')+data)
def art_material():
    m,t,e=emit('Island')
    node=t.nodes.new('ShaderNodeTexImage')
    node.image=bpy.data.images.load(str(ROOT/'atlas.jpg'))
    t.links.new(node.outputs[0],e.inputs[0]);return m
def draw(key,view,x,y,w,h,m,scale=None):
    assets=unpack('out/x-'+key+'.glb')[0]
    rot=proj(*view)
    p=np.vstack([a['pos'] for a in assets.values()])@rot.T
    if scale is None:scale=min(w/np.ptp(p[:,0]),h/np.ptp(p[:,1]))
    mid=(p.max(0)+p.min(0))/2
    for a in assets.values():
        ob=place(key,((a['pos']@rot.T-mid)*scale+[x,y,0]).tolist(),a['faces'].tolist())
        u=ob.data.uv_layers.new()
        u.data.foreach_set('uv',np.array(a['TEXCOORD_0'][a['faces'].ravel()]*[1,-1]+[0,1],dtype='f').ravel())
        ob.data.materials.append(m)
def review(which,views=None,size=390,path='check.png'):
    clear();m=art_material()
    if views is None:views=[(0,6),(28,32),(90,6),(180,10),(-90,6),(-146,46),(18,40)]
    w=len(views)*size;h=size*len(which)
    for i,key in enumerate(which):
        for j,view in enumerate(views):
            draw(key,view,(j+.5)*size-w/2,h/2-(i+.5)*size,size*.952,size*.93,m,scale=67 if j==6 else None)
    render(w,h,path,samples=5)

def include(name):
    exec(compile(Path(name).read_text(),name,'exec'),globals())
if 'refs' not in args:
    include('models.py');include('paint.py');include('deliver.py')
    targets=[key for key in keys if key in args] or keys
    if 'view' not in args:
        clear()
        if 'fast' not in args:atlas()
        for key in targets:
            clear()
            print('Building',key)
            pieces=globals()[key]()
            if not isinstance(pieces,tuple):pieces=(pieces,)
            obs={name:s.build(name,ref) for (name,ref),s in zip(refs[key].items(),pieces)}
            export(key,obs)
    if 'check' in args:review(targets)
    if 'sheet' in args:sheet()
    if 'large' in args:review(targets,[(22,25),(-151,36),(0,0)],560,'large.png')
    if not args or 'finish' in args:finish()
if 'audit' in args or 'close' in args:include('audit.py')
