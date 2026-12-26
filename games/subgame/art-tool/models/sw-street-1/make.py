"""node blender.mjs make.py [-- build | sheet | proof].  World coordinates are Blender metres."""
import bpy,sys,os,math,json,struct,time,subprocess,collections
from pathlib import Path
from math import cos,sin,pi,radians
import numpy as np
from mathutils import Vector,Matrix,geometry
start=time.time()
root=Path(__file__).resolve().parent
os.chdir(root)
Path("tmp").mkdir(exist_ok=True)
Path("out").mkdir(exist_ok=True)
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
mode=next((s for s in sys.argv if s in ['build','sheet','proof','street','models','all']),'all')
def host(script):
    subprocess.run(['/opt/homebrew/bin/python3','-B',script],cwd=root,check=True)
if mode in ['all','build']:
    host('atlas.py')
uvs=json.loads(Path('trim.json').read_text())
jpg=Path('trim.jpg').read_bytes()
bpy.ops.wm.read_factory_settings(use_empty=True)
def tile(key,u,v):
    x,y,w,h=uvs[key]
    assert -.001<=u<=1.001 and -.001<=v<=1.001,(key,u,v)
    return ((x+u*w)/1024.,1.-(y+v*h)/1024.)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
NX,NY,NZ=(-1,0,0),(0,-1,0),(0,0,-1)
def turn(q):return q[1:]+q[:1]
def trim(key,u0=0,v0=0,u1=1,v1=1):
    return [tile(key,u0,v1),tile(key,u1,v1),tile(key,u1,v0),tile(key,u0,v0)]
def strip(k,a=0,b=1,c=0,d=1):
    return [tile(k,d,a),tile(k,d,b),tile(k,c,b),tile(k,c,a)]
class Part:
    def __init__(self,name,budget):
        self.name='sw-'+name
        self.vi={};self.fs=[];self.ts=[]
        self.budget=budget
    def add(self,p,uv,n=None):
        p=[tuple(round(float(a),6) for a in v) for v in p]
        if isinstance(uv,str):uv=trim(uv)
        assert len(p)==len(uv)
        if n is not None and geometry.normal([Vector(a) for a in p]).dot(Vector(n))<0:
            p=p[::-1];uv=uv[::-1]
        idx=[self.vi.setdefault(q,len(self.vi)) for q in p]
        assert len(set(idx))==len(idx),(self.name,p)
        self.fs.append(idx);self.ts.extend(uv)
    def save(self):
        mesh=bpy.data.meshes.new('hard')
        mesh.from_pydata(list(self.vi),[],self.fs)
        mesh.update()
        assert not mesh.validate(verbose=True)
        layer=mesh.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',np.array(self.ts,np.float32).ravel())
        mesh.calc_loop_triangles()
        obj=bpy.data.objects.new('hard',mesh)
        bpy.context.collection.objects.link(obj)
        nt=len(mesh.loop_triangles)
        print(self.name,nt,'/',self.budget,flush=True)
        assert nt<=self.budget
        from mathutils.bvhtree import BVHTree
        ts=[tuple(t.vertices) for t in mesh.loop_triangles]
        bvh=BVHTree.FromPolygons([v.co for v in mesh.vertices],ts,all_triangles=True)
        ix=[(a,b) for a,b in bvh.overlap(bvh) if a<b and not set(ts[a]).intersection(ts[b])]
        assert not ix,(self.name,ix)
        export(mesh,layer,self.name)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)
# Preserve exact embedded JPEG bytes, explicit split normals and one top-origin UV channel.
def export(mesh,layer,name):
    remap={};pts=[];norm=[];uv=[];idx=[]
    for t in mesh.loop_triangles:
        assert t.area>1.e-7,(name,t.index,t.area)
        for i in t.loops:
            x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co
            u,v=layer.data[i].uv
            a,b,c=t.normal
            k=(x,z,-y,a,c,-b,u,1-v)
            if k not in remap:
                remap[k]=len(pts);pts.append(k[:3]);norm.append(k[3:6]);uv.append(k[6:])
            idx.append(remap[k])
    data=bytearray();views=[];acc=[]
    def block(buf,target=None):
        d=dict(buffer=0,byteOffset=len(data),byteLength=len(buf))
        if target:d['target']=target
        views.append(d)
        data.extend(buf)
        data.extend(bytes((-len(data))%4))
        return len(views)-1
    for value,typ in ((pts,'VEC3'),(norm,'VEC3'),(uv,'VEC2'),(idx,'SCALAR')):
        index=typ=='SCALAR'
        ar=np.asarray(value,dtype='<u2' if index else '<f4')
        a=dict(bufferView=block(ar.tobytes(),34963 if index else 34962),componentType=5123 if index else 5126,count=len(value),type=typ)
        if value is pts:a.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        acc.append(a)
    ib=block(jpg)
    doc={'asset':{'version':'2.0','generator':'Morning Scale / Blender '+bpy.app.version_string},'scene':0,'scenes':[{'nodes':[0]}],
         'nodes':[dict(name='hard',mesh=0)],'meshes':[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
         'accessors':acc,'bufferViews':views,'buffers':[dict(byteLength=len(data))],
         'images':[dict(bufferView=ib,mimeType='image/jpeg',name='morning')],'textures':[dict(source=0)],
         'materials':[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))]}
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*((-len(j))%4)
    Path('out/'+name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
def beams(far):
    f='-far' if far else ''
    m=Part('post'+f,8 if far else 16)
    r=.16;s=.14
    q=[(-r,-r),(r,-r),(r,r),(-r,r)] if far else [(-s,-r),(s,-r),(r,-s),(r,s),(s,r),(-s,r),(-r,s),(-r,-s)]
    for i,(a,b) in enumerate(zip(q,turn(q))):
        k=i if far else i//2
        uv=trim(['post','oak','post','oak'][k],0 if k<2 else 1,0,1 if k<2 else 0,1)
        if not far and i%2:uv=trim('ash',.14,0,.29,1)
        m.add([(*a,0),(*b,0),(*b,3),(*a,3)],uv)
    m.save()
    m=Part('tie'+f,6 if far else 16)
    yz=[(0,0),(-.07,0),(-.07,.24),(0,.24)] if far else [(0,0),(-.061,0),(-.07,.012),(-.07,.228),(-.061,.24),(0,.24)]
    for j,(a,b) in enumerate(zip(yz,yz[1:])):
        u=['side','oak','ash'][j] if far else ['side','side','oak','ash','ash'][j]
        v=(0,.9) if u=='oak' else (.25,.49)
        m.add([(-1.5,*a),(1.5,*a),(1.5,*b),(-1.5,*b)],strip(u,0,1,*v))
    m.save()

# Surface builder for a recessed joinery panel. One manifold skin runs
# from the rear wall contact over the cap, jambs, reveals and recessed leaf.
def frame(k,far=False):
    door=k in ['new','old'];shop=k=='shop'
    name={'new':'housedoor-new','old':'housedoor','shop':'shopwindow'}.get(k,'window-'+k)
    m=Part(name+('-far' if far else ''),(18 if door else 14 if shop else 10) if far else (110 if door else 100 if shop else 50 if k=='dark' else 60))
    if door:a,h,z,i,b,t,j,d,g,e=.75,2.4,0,.5,.08,2.18,.675,.1,.12,.03
    elif shop:a,h,z,i,b,t,j,d,g,e=.9,1,0,.702,24/131,112/131,.83,.12,.35,.02
    else:a,h,z,i,b,t,j,d,g,e=.75,1.5,.85,88/236*1.5,24/236*1.5,212/236*1.5,.687,.10,.12,.05 if k=='dark' else .03
    def p(x,v,l):return (x,-l,v+z)
    def front(q,func=None):
        m.add(q,[(func(x,-y,v-z) if func else tile(k,.5+x/(2*a),1-(v-z)/h)) for x,y,v in q],NY)
    def rim(o):
        for A,B in zip(o,turn(o)):
            x,y,v=A;u,l,w=B
            aa=(x,0,v);bb=(u,0,w)
            long=math.hypot(x-u,v-w)
            n=(w-v,0,x-u)
            if abs(x-u)>abs(v-w):
                mat='ash' if n[2]>0 else 'side'
                if door and n[2]<0:mat='side'
                uv=strip(mat,.13,.13+long*.32,.21,.21+max(-y,-l)*1.9)
            else:
                mat='side' if x>0 else 'oak'
                uv=trim(mat,.13,.18,.13+max(-y,-l)*1.6,.18+long*.335)
            m.add([A,B,bb,aa],uv,n)
    if far:
        dep=.12
        w=a if shop else .732
        if not shop:
            q=[p(-w,0,dep),p(w,0,dep),p(w,h,dep),p(-w,h,dep)]
            m.add(q,trim(k),NY);rim(q)
        else:
            path=[(0,0),(.35,.025),(.12,b+.012),(.12,h),(0,h)]
            for idx,((u,v),(w,o)) in enumerate(zip(path,path[1:])):
                q=[p(-a,v,u),p(a,v,u),p(a,o,w),p(-a,o,w)]
                if idx==0:m.add(q,strip('side',.17,.68,.16,.86),NZ)
                elif idx==3:m.add(q,strip('ash',.17,.68,.21,.47),Z)
                else:m.add(q,trim(k,0,0 if idx==2 else 107/131,1,107/131 if idx==2 else 1),NY)
            for sign in (-1,1):
                m.add([p(a*sign,v,u) for u,v in path],[tile('side',u/.36,1-v*.4) for u,v in path],(sign,0,0))
        if door:balance(m,k=='new',True)
        m.save()
        return
    # corners rise to the lintel. small shoulders are part of the perimeter.
    cap=.14 if shop else .12
    foot=.12 if not shop else .35
    A=p(-a,0,foot);B=p(a,0,foot)
    C=p(j,b,d);D=p(j,t,d);E=p(a,h,cap);F=p(-a,h,cap);G=p(-j,t,d);H=p(-j,b,d)
    I=p(-i,b,d);J=p(i,b,d);K=p(i,t,d);L=p(-i,t,d)
    ii=p(-i,b,e);jj=p(i,b,e);kk=p(i,t,e);ll=p(-i,t,e)
    # side stiles and the two dark reveals
    for sign,lo,up,il,iu,rl,ru in [(-1,H,G,I,L,ii,ll),(1,C,D,J,K,jj,kk)]:
        front([lo,il,iu,up])
        m.add([il,rl,ru,iu],trim('side',.25,.045,.25+(d-e)*2,.045+(t-b)*.37),(-sign,0,0))
    if door:
        U,V=p(-a,t,cap),p(a,t,cap)
        rim([A,B,C,D,V,E,F,U,G,H])
        front([V,E,F,U])
        m.add([U,G,L,K,D,V],[tile('side',.07+(cap+y)*3,.45+x*.25) for x,y,v in [U,G,L,K,D,V]],NZ)
    else:
        # true ears at jambs
        U,V=p(-a,t,cap),p(a,t,cap)
        front([V,E,F,U])
        m.add([U,G,L,K,D,V],[tile('side',.07+(cap+y)*3,.45+x*.25) for x,y,v in [U,G,L,K,D,V]],NZ)
        if shop:
            W,Q=p(-a,b,g),p(a,b,g)
            u0=p(-a,b,d);u1=p(a,b,d)

        else:
            W,Q=p(-a,b,g),p(a,b,g)
            rim([A,B,Q,C,D,V,E,F,U,G,H,W])
            front([A,B,Q,W])
            m.add([W,Q,C,J,I,H],[tile('ash',.07+(g+y)*3,.5+x*.28) for x,y,v in [W,Q,C,J,I,H]],Z)
    if door:
        inner=[I,J] if k=='new' else [I,p(-.033,.045,d),J]
        def sill(x,l,v):
            return tile(k,.5+x/1.5,1 if v==0 else 391/404)
        if k=='old':
            front([A,B,inner[1]],sill)
            front([A,inner[1],I,H],sill)
            front([B,C,J,inner[1]],sill)
        else:front([A,B,C,J,I,H],sill)
        q=inner+[jj,ii]
        m.add(q,[tile('step',.5+x*.95,(l+d)/(d-e)) for x,l,v in q],Z)
    elif not shop:
        m.add([I,J,jj,ii],strip('ash',.29,.62,.15,.36),Z)
    else:
        # sculpted dip along front arris; uncut high back, four changes in plane
        def run(x):
            r=abs(x)
            return (b-.041 if r<=.25 else b-.016 if r<=.53 else b)
        line=[p(x,run(x),g) for x in [-a,-.53,-.25,.25,.53,a]]
        front([A,B]+line[::-1],lambda x,l,v:tile(k,.5+x/(2*a),1 if v==0 else 107/131))
        rest=[u0,H,I,p(-.25,b,d),p(.25,b,d),J,C,u1]
        def counter(q):
            m.add(q,[tile('plain',.26+(-y-d)*2.02,.1+(.9+x)*.43) for x,y,v in q],Z)
        counter([line[0],line[1],I,H,u0])
        counter([line[1],line[2],rest[3],I])
        counter([line[2],line[3],rest[4],rest[3]])
        counter([line[3],line[4],J,rest[4]])
        counter([line[4],line[5],u1,C,J])
        counter([I,*rest[3:5],J,jj,ii])
        for q,sign in (([B,Q,u1],1),([A,W,u0],-1)):
            a0,a1,a2=q
            m.add(q+[(a2[0],0,a2[2]),(a0[0],0,0)],
                  [tile('oak',u,v) for u,v in [(1,.48),(1,.41),(.34,.41),(0,.41),(0,.48)]],(sign,0,0))
        # remaining returns meet the same outer contour
        for aa,bb in zip([u1,C,D,V,E,F,U,G,H,B],[C,D,V,E,F,U,G,H,u0,A]):
            dx=bb[0]-aa[0];dz=bb[2]-aa[2]
            n=(dz,0,-dx) if aa!=B else NZ
            m.add([aa,bb,(bb[0],0,bb[2]),(aa[0],0,aa[2])],
                  strip('side' if n[2]<=0 else 'ash',.07,.07+.36*math.hypot(dx,dz),.1,.1+max(-aa[1],-bb[1])*2),n)
    if not shop:
        m.add([L,K,kk,ll],strip('side',.18,.53,.3,.5),NZ)
        front([ii,jj,kk,ll])
    else:
        # shutter sits forward of the dark hand opening
        a0,a1=p(-i,84/131,.08),p(i,84/131,.08)
        a2,a3=p(-i,84/131,e),p(i,84/131,e)
        b0,b1=p(-i,t,.08),p(i,t,.08)

        # replace deep side reveals at the shutter stops
        for pos,sg,base,top,low,stop,tip,head in [(3,1,J,K,jj,a3,a1,b1),(1,-1,I,L,ii,a2,a0,b0)]:
            start=sum(len(f) for f in m.fs[:pos])
            del m.ts[start:start+4]
            del m.fs[pos]
            q=[base,low,stop,tip,head,top]
            m.add(q,[tile('side',.1+(-y)*2,.55-v*.44) for x,y,v in q],(-sg,0,0))
        m.add([L,K,b1,b0],strip('side',.15,.64,.1,.21),NZ)
        m.add([a0,a1,a3,a2],strip('side',.11,.52,.2,.36),NZ)
        front([a0,a1,b1,b0]);front([ii,jj,a3,a2])
        # no unused vertices reach the render buffers
    if door:balance(m,k=='new',False)
    m.save()
def balance(m,new,far):
    # silhouette of a cast weight mark hung beside the jamb
    l,r=(0,0) if new else (0,.145)
    a,b=(.406,.406) if new else (.345,.49)
    h=(a+b)/2
    def xyz(q,d):return [(.85+x,-d,1.35+v) for x,v in q]
    if far:
        ring=[(0,0),(.5,0),(.5,b+.018),(.25,.6),(0,a+.018)]
        q=xyz(ring[:2],.051)+xyz(ring[2:],0)
        m.add(q,[tile('even' if new else 'weigh',x*2,1-v/.6) for x,v in ring],NY)
        A,B=xyz([(0,0),(.5,0)],0)
        m.add([A,B,q[1],q[0]],trim('iron',.23,.16,.48,.62),NZ)
        for j,pt,sign in [(0,A,-1),(1,B,1)]:
            m.add([pt,q[j],q[4 if j==0 else 2]],trim('iron',.34,.12,.41,.88)[:3],(sign,0,0))
        return
    out=[(.083,a+.022),(.222,h+.022),(.222,.60),(.278,.60),(.278,h+.022),(.417,b+.022),
         (.5,r+.071),(.452,r),(.336,r),(.288,r+.071),(.36,b-.022),(.14,a-.022),(.212,l+.071),(.164,l),(.048,l),(0,l+.071)]
    holes=[[(x-.06,z+.071),(x+.06,z+.071),(x,t-.079)] for x,z,t in [(.106,l,a),(.394,r,b)]]
    loops=[out]+holes
    vv=sum(loops,[])
    tris=geometry.tessellate_polygon([[Vector((x,z,0)) for x,z in q] for q in loops])
    for tri in tris:
        pts=[vv[j] if isinstance(j,int) else (j.x,j.y) for j in tri]
        uv=[tile('even' if new else 'weigh',x*2,1-z/.6) for x,z in pts]
        m.add(xyz(pts,.066),uv,NY)
    # The returns at the two cast pan lips taper into the backing wall.
    for q in loops:
        def rear(pt):
            return {out[7]:(.5,r+.026),out[6]:(.5,r+.026),out[8]:(.288,r+.026),out[9]:(.288,r+.026),out[13]:(.212,l+.026),out[12]:(.212,l+.026),out[14]:(0,l+.026),out[15]:(0,l+.026)}.get(pt,pt)
        for A,B in zip(q,turn(q)):
            dx=B[0]-A[0];dz=B[1]-A[1]
            shadow=[rear(B)] if rear(A)==rear(B) else [rear(B),rear(A)]
            vs=xyz([A,B],.066)+xyz(shadow,0)
            m.add(vs,trim('iron',.56,.2,.56+math.hypot(dx,dz)*.6,.74)[:len(vs)],(-dz,0,dx))

exec(Path("kit.py").read_text())
def build():
    for far in (False,True):
        beams(far)
        for k in ['lit','head','dark','old','new','shop']:frame(k,far)
        steps(far)
        ropes(far)
        roof(far)
        under(far)
if mode in ['all','models','build']:build()
if mode in ['all','sheet','street','proof']:
    import show
    show.render(mode)
print('ELAPSED',time.time()-start)
