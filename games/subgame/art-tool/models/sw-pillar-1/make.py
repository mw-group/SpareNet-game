"""Run from the project root via node blender.mjs make.py ."""
from pathlib import Path
import os,sys,struct,json,math
from math import sin,cos,pi,tau,sqrt
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
from layout import uv,T,bowls,B
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
dest=root/'out'
dest.mkdir(exist_ok=True)
paint=(root/'paint/set.jpg').read_bytes()
mat=bpy.data.materials.new("set")
mat.use_nodes=True
nt=mat.node_tree
nt.nodes.clear()
out=nt.nodes.new("ShaderNodeOutputMaterial")
em=nt.nodes.new('ShaderNodeEmission')
im=nt.nodes.new('ShaderNodeTexImage')
im.image=bpy.data.images.load(str(root/'paint/set.jpg'))
nt.links.new(im.outputs[0],em.inputs[0])
nt.links.new(em.outputs[0],out.inputs[0])
up=(0,0,1); down=(0,0,-1); front=(0,-1,0); back=(0,1,0)
def rect(l=0,t=0,r=1,b=1):
    return [(l,b),(r,b),(r,t),(l,t)]
def corners(a,b,z):
    return [(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)]
def circ(n,r,z,phase=0):
    return [(r*cos(phase+i*tau/n),r*sin(phase+i*tau/n),z) for i in range(n)]
def pairs(p):
    return zip(p,p[1:]+p[:1])
def maps(ps,i,j):
    bounds=[(min(p[k] for p in ps),max(p[k] for p in ps)) for k in (i,j)]
    def norm(p,d,k):
        l,h=bounds[d]
        return (p[k]-l)/(h-l)
    return [(norm(p,0,i),1-norm(p,1,j)) for p in ps]
class Form:
    def __init__(self):
        self.points={};self.faces=[];self.uv=[]
    def f(self,ps,key,tex=None,n=None):
        ps=list(ps)
        d=sum((Vector(a).cross(Vector(b)) for a,b in pairs(ps)),Vector())
        assert d.length>1e-7,ps
        if tex is None:
            i,j=sorted(sorted(range(3),key=lambda i:abs(d[i]))[:2])
            tex=maps(ps,i,j)
        tex=list(tex)
        if len(ps)!=len(tex):raise ValueError((ps,key,tex))
        if n and d.dot(Vector(n))<0:
            ps.reverse();tex.reverse()
        vi=[self.points.setdefault(tuple(round(x,7) for x in p),len(self.points)) for p in ps]
        assert len(set(vi))==len(ps),ps
        self.faces.append(vi)
        self.uv.extend(uv(key,*q) for q in tex)
    def strip(self,lo,hi,key,ran=None):
        for i,((a,b),(d,c)) in enumerate(zip(pairs(lo),pairs(hi))):
            self.f([a,b,c,d],key[i] if isinstance(key,list) else key,ran(i) if ran else rect())
    def build(self,name):
        m=bpy.data.meshes.new("hard")
        m.from_pydata(list(self.points),[],self.faces)
        m.materials.append(mat)
        attr=m.uv_layers.new(name='UVMap')
        for p,(u,v) in zip(attr.data,self.uv):p.uv=(u,1-v)
        m.update()
        if m.validate():raise ValueError(name+' invalid')
        m.calc_loop_triangles()
        ob=bpy.data.objects.new(name,m)
        bpy.context.collection.objects.link(ob)
        return ob

# Deterministic single primitive binary GLB, read from Blender's evaluated
# split corner data. Keep the exact same compressed JPEG in every file.
def xyz(v):return (v.x,v.z,-v.y)
def write(ob,limit):
    m=ob.data
    verts={};ind=[]; edges={};groups=[]
    for t in m.loop_triangles:
        assert t.area>1e-8,(ob.name,t.vertices[:])
        face=set(t.vertices)
        for g in list(groups):
            if face.intersection(g):
                face.update(g);groups.remove(g)
        groups.append(face)
        for a,b in pairs(list(t.vertices)):
            edges[(a,b)]=edges.get((a,b),0)+1
        for j,i in zip(t.loops,t.vertices):
            u,v=m.uv_layers.active.data[j].uv
            vert=xyz(m.vertices[i].co)+xyz(t.normal)+(u,1-v)
            ind.append(verts.setdefault(vert,len(verts)))
    openedges=[k for k in edges if (k[1],k[0]) not in edges]
    ntri=len(ind)//3
    print(ob.name,ntri,'/',limit,'parts',len(groups),'border',len(openedges))
    if max(edges.values())!=1 or (openedges and ob.name.split('-')[1] not in ('shaft','needle','cord','nought')):
        raise ValueError((ob.name,[(tuple(m.vertices[i].co),tuple(m.vertices[j].co)) for i,j in openedges][:15]))
    assert ntri<=limit
    blob=bytearray(); views=[];acc=[]
    def insert(raw,target=0):
        v={'buffer':0,'byteOffset':len(blob),'byteLength':len(raw)}
        if target:v['target']=target
        views.append(v);blob.extend(raw);blob.extend(bytes(-len(blob)%4))
    for j,(offset,k) in enumerate(((0,3),(3,3),(6,2))):
        vs=[v[offset:offset+k] for v in verts]
        insert(b''.join(struct.pack('<'+'f'*k,*v) for v in vs),34962)
        acc.append(dict(bufferView=j,componentType=5126,count=len(vs),type='VEC'+str(k),
                        min=list(map(min,zip(*vs))),max=list(map(max,zip(*vs)))))
    insert(struct.pack('<%dH'%len(ind),*ind),34963)
    acc.append(dict(bufferView=3,componentType=5123,count=len(ind),type='SCALAR'))
    insert(paint)
    doc=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' | Pillar'),scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(mesh=0,name=ob.name)],meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
        accessors=acc,buffers=[dict(byteLength=len(blob))],bufferViews=views,
        extensionsUsed=['KHR_materials_unlit'],materials=[dict(name='set',extensions={'KHR_materials_unlit':{}},
        pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))],
        textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
        images=[dict(bufferView=4,mimeType='image/jpeg',name='set')])
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    (dest/(ob.name+'.glb')).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(header)+len(blob),len(header),0x4e4f534a)+header+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
    return [ntri,len(groups),len(openedges)]

def window(x,z0,z1,y,y1=None):
    if y1 is None:y1=y
    return [(-x,y,z0),(x,y,z0),(x,y1,z1),(-x,y1,z1)]
def shaft(m,far,niche=False):
    # Matched end rails on both tiles. The bed joint is a short splayed return.
    profile=[(0,0),(4.8,.038),(6,0)]
    def panel(ps):m.f(ps,'wall',[((x+2)/4,1-z/6) for x,y,z in ps],front)
    for (z,y),(z1,y1) in zip(profile,profile[1:]):
        if niche and z1<=(4.8):continue
        panel(window(2,z,z1,y,y1))
    if not niche:return
    ext=window(2,0,4.8,0,.038)
    inner=window(.6,1.2,3.6,.259,.278) if far else window(.6,1.2,3.6,.009,.028)
    for i,((a,b),(d,c)) in enumerate(zip(pairs(ext),pairs(inner))):
        ps=[a,b,c,d]
        panel(ps)
    if not far:
        for k,r in enumerate([window(.55,1.275,3.55,.074,.09),window(.55,1.30,3.55,.259,.278)]):
            for i,((a,b),(d,c)) in enumerate(zip(pairs(inner),pairs(r))):
                key=['ledge','dressed','shade','dressed'][i]
                if i in (1,3):
                    tx=rect(.1,.14 if k else .69,.38,.34 if k else .77)
                elif i==2:tx=rect(.04,.2,.38,.62)
                else:tx=rect(.16,.09,.79,.57 if k else .28)
                m.f([a,b,c,d],key,tx)
            inner=r
    m.f(inner,'infill',rect(),front)

def slit(m,far):
    # Each rail is a four-corner contour, including the splay of the sill.
    outer=window(1.60,-.50,8.60,-.15 if far else -.095)
    inner=window(1.20,-.15,8,-.15 if far else -.095)
    rear=window(1.40,-.235,8.24,1.10)
    outside=window(1.60,-.50,8.60,1.10)
    def band(a,b,keys,t0=0,t1=1,drop=False):
        for i,((v,w),(z,y)) in enumerate(zip(pairs(a),pairs(b))):
            key=keys if type(keys)==str else keys[i]
            s,e=(.13,.50) if i%2==0 else (0,1)
            if key=='ledge':s,e=0,1
            tex=rect(s,t1,e,t0)
            if i==3:tex=rect(e,t1,s,t0)
            if i in (1,3):tex=[((8.60-p[2])/9.1,r) for p,(_,r) in zip([v,w,y,z],tex)]
            m.f([v,w,y,z],key,tex)
    if far:
        band(outer,inner,'dressed',.04,.48)
        band(inner,outside,'lit')
        band(outside,outer,'dressed')
    else:
        a=window(1.545,-.445,8.545,-.15)
        b=window(1.255,-.211,8.055,-.15)
        band(outer,a,'dressed',.915,.99)
        band(a,b,'dressed',0,.36)
        band(b,inner,['ledge','lit','dressed','lit'],.12,.238)
        band(inner,rear,'lit')
        band(rear,outside,'dressed',.0,.33)
        band(outside,outer,'dressed')
# A shallow ridge is forged into the centre of the first octagonal face.
section=[(-.14,-.321),(-.056,-.321),(0,-.36),(.056,-.321),(.14,-.321),(.348,-.14),(.348,.14),(.14,.35),(-.14,.35),(-.348,.14),(-.348,-.14)]
stripes=[(.36,.51),(.185,.12),(.063,0),(.56,.68),(.56,.80),(.86,.58),(.39,.15),(.96,.72),(.28,.525),(.35,.12),(.77,1.)]
def needle(m,far,tip=False):
    s=section
    t=stripes
    if far:
        s=[(-.185,-.334),(.185,-.334),(.36,0),(.185,.343),(-.185,.343),(-.36,0)]
        t=[(.36,.685),(.54,.865),(.41,.08),(.995,.68),(.205,.53),(.66,1)]
    def ring(z):return [(x*(z/8 if tip else 1),y*(z/8 if tip else 1),z) for x,y in s]
    b=ring(8)
    a=ring(.50 if tip else 0)
    for i,((x,y),(w,v)) in enumerate(zip(pairs(a),pairs(b))):
        p,q=t[i]
        if tip:
            p0=(p+q)*.5+(p-q)*.04
            q0=(p+q)*.5+(q-p)*.04
            if i==4:p0,q0=.643,.665
            if far:
                m.f([(0,0,0),v,w],'steel',[(1,(p0+q0)/2),(0,q),(0,p)])
            else:
                m.f([x,y,v,w],'steel',[(.936,p0),(.936,q0),(0,q),(0,p)])
                m.f([(0,0,0),y,x],'lit' if i in (2,4,6,9) else 'lead',[(.12,.72),(.29,.45),(.29,.29)])
        else:m.f([x,y,v,w],'steel',[(1,p),(1,q),(0,q),(0,p)])

def hollow(m,far):
    n=7 if far else 12
    top=circ(n,1.3,.03,pi*.17857 if far else 0)
    def surface(ps):m.f(ps,'disk',[(.5+x/(2.6 if z>.02 and x*x+y*y>1 else 2.55),.5-y/(2.6 if z>.02 and x*x+y*y>1 else 2.55)) for x,y,z in ps],up)
    if far:
        low=circ(7,1.3,-.108,pi*.17857)
        m.strip(low,top,'lead',lambda i:rect(.08,.0,.59,.8))
        surface(top);m.f(low,'dressed',[(.50+x*.31,.5-y*.36) for x,y,z in low],down)
    else:
        lip=circ(8,.4,.03)
        low=circ(10,1.3,-.1)
        def between(outer,inner,draw):
            i=j=0
            while i<len(outer) or j<len(inner):
                a,b=outer[i%len(outer)],inner[j%len(inner)]
                if (i+1)*len(inner)<=(j+1)*len(outer):
                    i+=1
                    draw([a,outer[i%len(outer)],b])
                else:
                    j+=1
                    draw([a,inner[j%len(inner)],b])
        between(top,lip,surface)
        for c,d in pairs(lip):surface([c,d,(0,0,-.11)])
        def rim(ps):
            a,b,c=ps
            mid=Vector((a[0]+b[0]+c[0],a[1]+b[1]+c[1],0)).normalized()
            m.f(ps,'lead',[(.5+(x*mid.y-y*mid.x)*.52,.05 if z>0 else .87) for x,y,z in ps],mid)
        between(top,low,rim)
        for a,b in pairs(low):
            ps=[b,a,(0,0,-.14)]
            m.f(ps,'dressed',[(.50+x*.31,.5-y*.36) for x,y,z in ps])
from joinery import prop,frame,table
from signs import marks,cord
spec={'shaft':(shaft,40,4),'shaft-b':(lambda m,f:shaft(m,f,True),64,12),'slit':(slit,90,24),'needle':(needle,56,12),'needle-tip':(lambda m,f:needle(m,f,True),70,12),'hollow':(hollow,60,24),'prop':(prop,60,12),'frame':(frame,110,24),'cord':(cord,40,10),'nought':(marks,14,8),'nought-new':(lambda m,f:marks(m,f,True),60,16),
         "table-level":(table,130,20)}
def create():
    stats={}
    for name,(fn,near,far) in spec.items():
        for f in (False,True):
            part=Form()
            fn(part,f)
            nm='sw-'+name+('-far' if f else '')
            stats[nm]=write(part.build(nm),far if f else near)
    (root/'tmp/stats.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__' and 'validate' in args:
    import reimport
    reimport.run()
elif __name__=='__main__':
    create()
    if "proof" in args:
        import show
        show.proof([x for x in spec if len(args)==1 or x in args])
    full=not args or 'all' in args
    if full or "scene" in args:
        import stage
        for j in (1,2):
            if str(3-j) not in args:stage.view(j,'test' in args)
    if full or 'index' in args or 'distance' in args:
        import show
        if full or 'index' in args:show.index()
        if 'distance' in args:show.distance()
