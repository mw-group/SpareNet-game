"""Suncap Meadow   /   Snowball Fight
Run node blender.mjs make.py to rebuild all ten assets and the review sheet.
Add -- audit to check the geometry and atlas without exporting.
Add -- inspect to also render multiple sides and game-distance previews into tmp/.
This script and paint.py are the only source files needed by the launcher.
"""
import os,sys,bpy,math,struct,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
sys.dont_write_bytecode=True
from paint import (
    np, pi, tau, sin, cos, sqrt, abs, exp, dot, unit, sat, mix, mod, gauss, smooth,
    frame, glove_frame, glove_outline, leaf_frame, leaf_outline, roll_dist, mallows,
    snow, found, wood, pail, cacao, wool,
)
out=base/'out'
out.mkdir(exist_ok=True)
tmp=base/'tmp'
tmp.mkdir(exist_ok=True)
argv=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.quality=98
N=1024
models={}
groups={}


def chart(x,y,w,h=None):
    h=h or w
    return lambda u,v: (x+6+(w-12)*u,y+6+(h-12)*v)


def cap_uv(box,d):
    x,y,z=d
    f=0.5/sqrt(1+abs(y))
    return box(.5+x*f,.5+z*f)


class Model:
    def __init__(self,name,limit):
        self.name=name
        self.limit=limit
        self.v=[]
        self.fs=[]
        self.attrs=[]
        models[name]=self
    def pt(self,p,a=None):
        self.v.append(np.array(p,dtype=float))
        self.attrs.append(np.array(a if a is not None else p,dtype=float))
        return len(self.v)-1
    def face(self,ix,uv,key=None,params=None):
        if callable(uv): uv=[uv(i) for i in ix]
        for j in range(2,len(ix)):
            k=[0,j-1,j]
            self.fs.append(([ix[t] for t in k],[uv[t] for t in k]))
            if key:
                groups.setdefault(key,[]).append((self,len(self.fs)-1,
                    [params[t] for t in k] if params is not None else [self.attrs[ix[t]] for t in k]))
    def resize(self,extent,axis=0,floor=True,allaxes=False):
        v=np.array(self.v)
        v*=extent/(np.ptp(v,axis=0) if allaxes else np.ptp(v[:,axis]))
        v-=(v.min(0)+v.max(0))/2
        if floor: v[:,2]-=v[:,2].min()
        self.v=list(v)
    def build(self):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v,[],[f[0] for f in self.fs])
        assert not mesh.validate()
        mesh.update()
        layer=mesh.uv_layers.new(name="Wool and sugar")
        for i,(ids,uv) in enumerate(self.fs):
            mesh.polygons[i].use_smooth=True
            for j in range(3): layer.data[i*3+j].uv=np.array(uv[j])/N
        self.ob=bpy.data.objects.new(self.name,mesh)
        scene.collection.objects.link(self.ob)
        self.norm=np.array([v.normal[:] for v in mesh.vertices])
        self.validate()
    def validate(self):
        links=[set() for _ in self.v]
        edges=set()
        for f,u in self.fs:
            for a,b in zip(f,f[1:]+f[:1]):
                assert (a,b) not in edges,(self.name,a,b)
                edges.add((a,b))
                links[a].add(b)
                links[b].add(a)
        open_edges=[(a,b) for a,b in edges if (b,a) not in edges]
        assert all(abs(self.v[a][2]+.10)<.0001 for a,b in open_edges),(self.name,open_edges[:8])
        seen=set()
        self.shells=0
        for i in range(len(links)):
            if i in seen: continue
            self.shells+=1
            q={i}
            while q:
                v=q.pop()
                seen.add(v)
                q|=links[v]-seen
        self.dims=np.ptp(self.v,axis=0)
        print(self.name,len(self.fs),'/',self.limit,'shells',self.shells,'size',self.dims.round(4),'open',len(open_edges),flush=True)
        assert len(self.fs)<=self.limit

# Raster the low mesh's charts in batches, shading in local sculpt coordinates.


def bake():
    image=np.zeros((N,N,3),float)
    filled=np.zeros((N,N),bool)
    for (func,tag),faces in groups.items():
        samples=[]
        for m,j,p in faces:
            ids,uv=m.fs[j]
            a,b,c=np.array(uv)
            mat=np.stack([b-a,c-a],axis=1)
            if abs(np.linalg.det(mat))<1e-7:
                raise ValueError((m.name,ids,uv))
            x,y=np.floor(np.min(uv,axis=0)).astype(int)
            w,h=np.ceil(np.max(uv,axis=0)).astype(int)
            yy,xx=np.mgrid[y:h,x:w]
            s,t=np.linalg.inv(mat)@np.stack([xx.ravel()+.5-a[0],yy.ravel()+.5-a[1]])
            valid=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)
            if not valid.any(): continue
            weights=np.stack([1-s-t,s,t],axis=1)[valid]
            samples.append((xx.ravel()[valid],yy.ravel()[valid],weights@p,weights@m.norm[ids]))
        xx,yy,attr,n=[np.concatenate(c) for c in zip(*samples)]
        assert not filled[yy,xx].any(), (func.__name__,tag,'unexpected atlas overlap')
        rgb=func(attr,unit(n),tag)
        image[yy,xx]=np.clip(rgb,0,255)
        filled[yy,xx]=True
    print('UV coverage',filled.mean())
    # Twelve steps of edge extension for mip generation.
    for j in range(12):
        src=image.copy()
        mask=filled.copy()
        for i,k in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)):
            use=np.roll(mask,(i,k),(0,1))&~filled
            image[use]=np.roll(src,(i,k),(0,1))[use]
            filled|=use
    image[~filled]=[174,166,206]
    im=bpy.data.images.new("Suncap",N,N,alpha=False,float_buffer=False)
    im.pixels.foreach_set(
        np.concatenate([image/255,np.ones((N,N,1))],axis=2).astype('f').ravel())
    im.filepath_raw=str(tmp/'suncap.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
    return bpy.data.images.load(im.filepath_raw,check_existing=False)


def turn(a):
    return np.array([sin(a),-cos(a),0])
Z=np.array([0.,0.,1.])


def around(n,j=0):
    for i in range(n): yield i,(i+1)%n,(i+j)*tau/n


def ziprings(m,A,B,uv,key):
    # Join unequal section counts with a ring of triangles.
    i=j=0
    while i<len(A) or j<len(B):
        if (i+1)/len(A)<=(j+1)/len(B):
            ix=[A[i%len(A)],A[(i+1)%len(A)],B[j%len(B)]]
            i+=1
        else:
            ix=[A[i%len(A)],B[(j+1)%len(B)],B[j%len(B)]]
            j+=1
        m.face(ix,uv,key)


def snowbody(name,limit,n,L,size,rect,mode):
    m=Model(name,limit)
    # Two equal-area hemisphere charts joined at the silhouette.
    def pos(d):
        x,y,z=d
        r=1+.026*sin(4*x+3*y+1)*cos(z*5-x)+.021*sin(6*y-4*z+2)*cos(3*x+y)+.012*sin(z*8+5*x)
        v=d*r
        if name=='ball-giant':
            dist=roll_dist(d[None])[0]
            v=d*(r+.067*exp(-(dist/.123)**2)-.018*exp(-((dist-.21)/.07)**2))
        if name.startswith('lump'):
            j=1 if name=='lump-1' else -1
            v=v*(1+.087*cos(x*6+j*2*z)*sin(y*7+1.7))
            v[2]=min(.43+.26*j*x-.12*y,v[2]) if j>0 else min(.62-.34*y,v[2])
            if j<0:
                v[0]=min(.71+.087*y+.161*z,v[0])
                v[2]*=.815
                v[1]*=.843
            else:
                v[2]-=.167*gauss(x+.07,.39)*gauss(y-.25,.46)*smooth(.3,.8,z)
            v*=np.array([1,.8 if j==1 else .96,.95 if j==1 else 1.09])
        return v
    bottom=m.pt(pos(-Z),-Z)
    rows=[]
    for j in range(L):
        lat=pi*((j+1)/(L+1)-.5)
        row=[]
        for i,_,a in around(n,-n/4):
            d=cos(lat)*turn(a)+sin(lat)*Z
            row.append(m.pt(pos(d),d))
        rows.append(row)
    top=m.pt(pos(Z),Z)
    x0,y0,w=rect
    maps=[chart(x0+h*w,y0,w) for h in range(2)]
    key=(snow,mode)
    def uv(i): return cap_uv(maps[half],m.attrs[i])
    skip=set()
    if name=='ball-big': skip={(4,4),(4,5),(1,3),(2,3),(1,4),(2,4)}
    if name=='ball-giant': skip={(i,j) for i in range(4,7) for j in range(5,9)}
    for i,h,_ in around(n):
        half=int(i>=n/2)
        m.face([bottom,rows[0][h],rows[0][i]],uv,key)
        for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
            if (i,j) in skip: continue
            ix=[lo[i],lo[h],hi[h],hi[i]]
            if (i+j)%2: ix=ix[1:]+ix[:1]
            m.face(ix,uv,key)
        m.face([top,rows[-1][i],rows[-1][h]],uv,key)
    half=0
    if name=='ball-giant':
        embedded(m,rows,uv,key)
    if name=='ball-big':
        autumn(m,rows,uv,key)
    # excise unused interior vertices before baking normals
    compact(m)
    m.resize(size,allaxes=not name.startswith('lump'))
    return m


def compact(m):
    used=sorted(set(i for f,u in m.fs for i in f))
    lut={i:j for j,i in enumerate(used)}
    m.v=[m.v[i] for i in used]
    m.attrs=[m.attrs[i] for i in used]
    m.fs=[([lut[i] for i in f],u) for f,u in m.fs]


def border(rows,x0,y0,w,h):
    return ([rows[y0][x0+i] for i in range(w)]+[rows[y0+i][x0+w] for i in range(h)]+
            [rows[y0+h][x0+w-i] for i in range(w)]+[rows[y0+h-i][x0] for i in range(h)])


def polar(F,p):
    n,u,v=F
    return n*sqrt(1-np.dot(p,p))+u*p[0]+v*p[1]


def fill_loops(m,loops,uv,key):
    from mathutils.geometry import delaunay_2d_cdt
    ids=sum(loops,[])
    verts=[Vector(uv(i)) for i in ids]
    edges=[]
    start=0
    for loop in loops:
        edges.extend((start+i,start+j) for i,j,_ in around(len(loop)))
        start+=len(loop)
    v,e,faces,src,*_=delaunay_2d_cdt(verts,edges,[],0,1.e-5)
    assert len(v)==len(ids), (m.name,len(v),len(ids))
    def inside(x,y,loop):
        parity=0
        for i,j in zip(loop,loop[1:]+loop[:1]):
            a,b=uv(i)
            c,d=uv(j)
            if (b>y)!=(d>y) and x<a+(y-b)*(c-a)/(d-b):
                parity+=1
        return parity%2
    for f in faces:
        x,y=np.mean([v[i][:] for i in f],axis=0)
        if not sum(inside(x,y,l) for l in loops)%2:continue
        m.face([ids[src[i][0]] for i in f],uv,key)


def bridge(m,A,B,uv,key):
    fill_loops(m,[A,B],uv,key)


def in_tri(p,a,b,c):
    s,t=np.linalg.solve(np.array([np.subtract(b,a),np.subtract(c,a)]).T,np.subtract(p,a))
    return min(s,t,1-s-t)>=0


def embedded(m,rows,uv,key):
    A=border(rows,4,5,3,4)
    outer=[]
    inner=[]
    for x,y in glove_outline:
        d=polar(glove_frame,(x,y))
        outer.append(m.pt(d*(1.018+.014*cos(x*17+y*31)),d))
        p=polar(glove_frame,(x*.80,y*.83+.036 if .2<x and y<0 else y*.85))
        inner.append(m.pt(p*(1.088+.015*sin(y*38)),p))
    bridge(m,A,outer,uv,key)
    bridge(m,outer,inner,uv,(found,'knit'))
    # An extra support ridge over the thumb and rolled cuff.
    for ix in [[5,6,7,8,9,10],[11,12,13,14,15,16,17,18,19,20],[5,10,11,20,21,22,23,0,1,2,3,4]]:
        v=unit(np.mean([m.attrs[inner[i]] for i in ix],axis=0))
        c=m.pt(v*(1.135 if len(ix)>7 else 1.11),v)
        fill_loops(m,[[inner[i] for i in ix]],uv,(found,'knit'))
        fi=next(j for j,(f,_) in enumerate(m.fs) if all(i in [inner[k] for k in ix] for i in f) and in_tri(uv(c),*[uv(i) for i in f]))
        a,b,e=m.fs[fi][0]
        m.fs[fi]=([a,b,c],[uv(i) for i in [a,b,c]])
        gp=groups[(found,'knit')]
        for l,(mesh,j,params) in enumerate(gp):
            if j==fi:gp[l]=(m,j,[m.attrs[i] for i in [a,b,c]])
        m.face([b,e,c],uv,(found,'knit'))
        m.face([e,a,c],uv,(found,'knit'))


def autumn(m,rows,uv,key):
    A=border(rows,1,3,2,2)
    outer=[]
    for j,p in enumerate(leaf_outline):
        d=polar(leaf_frame,p)
        outer.append(m.pt(d*(1.046+.023*sin(j*2.5)+.067*max(0,-p[1]*3)),d))
    bridge(m,A,outer,uv,key)
    mid=polar(leaf_frame,(0,.049))
    center=m.pt(mid*1.083,mid)
    for i,j,_ in around(len(outer)): m.face([outer[i],outer[j],center],uv,(found,'leaf'))
    A=border(rows,4,4,1,2)
    B=[]
    T,X,Y=frame(.766,.78)
    for i,j,a in around(6,-1.5):
        d=unit(T+.065*(X*cos(a)+Y*sin(a)))
        B.append(m.pt(1.023*d,d))
    bridge(m,A,B,uv,key)
    # Forked twig, growing through the packed snow. Split the six-sided loop.
    def stick(A,o,r,sa,sb,start=0):
        B=[]
        for i,j,a in around(len(A),start):
            B.append(m.pt(o+r*(X*cos(a)+Y*sin(a))))
        for i,j,a in around(len(A)):
            us=[i/len(A),(i+1)/len(A)]
            p=[(sa,us[0],0),(sa,us[1],0),(sb,us[1],0),(sb,us[0],0)]
            m.face([A[i],A[j],B[j],B[i]],[twig_map(u,v) for u,v,_ in p],(wood,0),p)
        return B
    twig_map=chart(560,232,270,48)
    o=T*1.175+.102*X+.016*Y
    C=stick(B,o,.051,0,.34,-1.5)
    D=[C[3],C[4],C[5],C[0]]
    F=stick(D,T*1.40+.166*X+.101*Y,.034,.34,1,.5)
    def end(ids):
        us=[(.96+.026*sin(a),.5+.26*cos(a),1) for _,_,a in around(len(ids))]
        m.face(ids,[chart(830+24*int(ids is F),232,24,48)((u-.93)/.06,v) for u,v,w in us],(wood,1),us)
    end(F)
    twig_map=chart(878,232,146,48)
    tip=T*1.284+.365*X-.041*Y
    X=unit(X*.43-T*.90)
    G=stick(C[:4],tip,.032,0,1,-1.5)
    end(G)


def make_snow():
    snowbody('ball',120,10,6,.16,(0,280,184),'ball')
    snowbody('ball-big',260,12,7,.6,(560,0,232),'big')
    snowbody('ball-giant',500,18,11,1.4,(0,0,280),'giant')
    snowbody('lump-1',60,10,3,.07,(0,902,90),'lump1')
    snowbody('lump-2',60,8,3,.05,(180,902,90),'lump2')


def emission(im):
    mat=bpy.data.materials.new('Suncap')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    nodes.clear()
    output=nodes.new('ShaderNodeOutputMaterial')
    em=nodes.new('ShaderNodeEmission')
    tx=nodes.new('ShaderNodeTexImage')
    tx.image=im
    mat.node_tree.links.new(tx.outputs[0],em.inputs[0])
    mat.node_tree.links.new(em.outputs[0],output.inputs[0])
    return mat


def stage():
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=4
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.render.dither_intensity=0
    c=bpy.data.cameras.new('Review')
    c.type='ORTHO'
    c.clip_end=10000
    scene.camera=bpy.data.objects.new('Review',c)
    scene.camera.location.z=3000
    scene.collection.objects.link(scene.camera)
    for m in models.values():m.ob.hide_render=True


def instance(m,x,y,w,h,yaw,pitch,scale=None):
    ob=bpy.data.objects.new(m.name+' view',m.ob.data)
    scene.collection.objects.link(ob)
    R=Matrix.Rotation(math.radians(pitch-90),4,'X')@Matrix.Rotation(math.radians(-yaw),4,'Z')
    coords=np.array(m.v)@np.array(R)[:3,:3].T
    span=np.ptp(coords,axis=0)
    if scale is None:scale=min(w/span[0],h/span[1])
    cx,cy,cz=(coords.max(0)+coords.min(0))/2*scale
    ob.matrix_world=Matrix.Translation((x-cx,y-cy,-cz))@R@Matrix.Scale(float(scale),4)
    return ob,span*scale


def render_views(name,W,H):
    scene.render.resolution_x=W
    scene.render.resolution_y=H
    scene.camera.data.ortho_scale=max(W,H)
    file=tmp/(name+'.png')
    scene.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
    render=bpy.data.images.load(str(file),check_existing=False)
    px=np.empty(W*H*4,dtype='f')
    render.pixels.foreach_get(px)
    return px.reshape(H,W,4)


def save_png(rgb,path):
    h,w,_=rgb.shape
    im=bpy.data.images.new(path.stem,w,h,alpha=False)
    im.pixels.foreach_set(np.concatenate([np.clip(rgb,0,255)/255,np.ones((h,w,1))],axis=2).astype('f').ravel())
    im.filepath_raw=str(path)
    im.file_format='PNG'
    im.save()
    bpy.data.images.remove(im)


def inspect_set(names,views,path,step=300):
    W,H=len(views)*step,len(names)*step
    obs=[]
    for j,name in enumerate(names):
        for i,(a,b) in enumerate(views):
            ob,sz=instance(models[name],(i+.5)*step-W*.5,H*.5-(j+.5)*step,step*.92,step*.92,a,b)
            obs.append(ob)
    fg=render_views('pass',W,H)
    save_png(mix([94,112,154],fg[:,:,:3]*255,fg[:,:,3]),tmp/(path+'.png'))
    for ob in obs: bpy.data.objects.remove(ob,do_unlink=True)



# Ground fixtures


def make_pile():
    m=Model('pile',500)
    # A tetrahedral stack of ten individually throwable balls.
    for layer in range(3):
        n=3-layer
        mode='base' if layer==0 else 'top'
        for j in range(n):
            for k in range(n-j):
                origin=np.array([.267*(k-.5*(n-j-1)),.267*sqrt(.75)*(j+layer/3-1),.067+layer*.2048])
                rings=[]
                levels=[(-.96,.68),(0,1),(.689,.731)] if not layer else [(-.811,.589),(-.313,.951),(.31,.951),(.809,.587)]
                def place(d):
                    x,y,z=d
                    r=.133*(1+.017*cos(5*x+2*y)*sin(4*y+1.1*z))
                    p=origin+d*[r,r,.125]
                    if not layer and z<-.9:p[2]=-.10
                    return m.pt(p,d)
                for z,rad in levels:
                    rings.append([place(rad*turn(a)+z*Z) for i,j,a in around(8,-2)])
                t=place(Z)
                if layer:b=place(-Z)
                for i,h,_ in around(8):
                    box=chart(772+(i//4)*126,730 if layer else 862,126,132 if layer else 162)
                    def uv(v):
                        d=m.attrs[v]
                        if not layer:
                            return box(.5+.5*d[0]/sqrt(1+abs(d[1])),(1+d[2])*.5)
                        return cap_uv(box,d)
                    key=(snow,mode) if not (j+k+layer) or (layer==1 and j+k==0) else None
                    for lo,hi in zip(rings,rings[1:]):
                        m.face([lo[i],lo[h],hi[h],hi[i]],uv,key)
                    m.face([rings[-1][i],rings[-1][h],t],uv,key)
                    if layer:m.face([rings[0][h],rings[0][i],b],uv,key)


def make_heap():
    m=Model('heap',300)
    # Offset shoulders and a scooped-out hollow on the near slope.
    N=19
    rows=[]
    for j,(r,z) in enumerate([(1,-.25),(1.025,.025),(.94,.187),(.812,.30),(.735,.56),(.515,.733),(.34,.91),(.185,.996)]):
        row=[]
        for i,h,a in around(N,-N//2):
            rim=.065*cos(5*a+.21*j)+.035*sin(8*a-j*.66)+.054*sin(3*a-.5*j)
            v=r*(1+rim)*turn(a)+np.array([-.183,.094,0])*(1-r)
            d=gauss(v[0]-.223,.335)*gauss(v[1]+.39,.318)
            zz=z+(.087*cos(5*a-j*.27)+.046*sin(8*a+j*.8)+.075*sin(3*a+.59))*sin(pi*sat(z))
            zz+=.27*gauss(v[0]-.619,.222)*gauss(v[1]-.07,.293)
            zz-=.474*d
            zz+=.103*gauss(r-.73,.148)*cos(a*5.1+.12*j)
            zz+=.166*gauss(v[0]+.552,.231)*gauss(v[1]-.206,.218)
            if j==0:zz=-.25
            if j==1:zz=.028+.013*sin(6*a)
            v[2]=zz
            row.append(m.pt(v*[.6,.468,.4],v))
        rows.append(row)
    top=m.pt([-.117,.044,.4],[-.195,.094,1])
    box=chart(368,280,656,184)
    ys=[0,.092,.21,.31,.49,.66,.794,.91,1]
    for i,h,a in around(N):
        for j,lo in enumerate(rows):
            if j+1<len(rows):ids=[lo[i],lo[h],rows[j+1][h],rows[j+1][i]]
            else:ids=[lo[i],lo[h],top]
            u=(i+.5)/N
            uv=[box(i/N,ys[j]),box((i+1)/N,ys[j]),box((i+1)/N if len(ids)==4 else u,ys[j+1]),box(i/N,ys[j+1])]
            m.face(ids,uv,(snow,'heap'))
    v=np.array(m.v)
    v[:,0]*=1.2/np.ptp(v[:,0])
    v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))/2
    v[v[:,2]>0,2]*=.4/v[:,2].max()
    m.v=list(v)


def settle(m):
    # Rest upper tiers on their actual faceted supports.
    from mathutils.bvhtree import BVHTree
    faces=[f for f,u in m.fs]
    for k,(s,t) in enumerate([(240,304),(304,368),(368,432),(432,496)]):
        ids=sorted({i for f in faces[s:t] for i in f})
        cen=np.mean([m.v[i] for i in ids],axis=0)
        angle=[-.73,1.2,2.56,.032][k]
        Q=np.array(Matrix.Rotation(angle,3,'Z')@Matrix.Rotation([.13,.22,-.14,-.135][k],3,'X'))
        v=np.array(m.v)
        v[ids]=(v[ids]-cen)@Q.T+cen
        vv=v.copy()
        limit=240 if k<3 else 432
        P=BVHTree.FromPolygons(v.tolist(),faces[:limit],all_triangles=True)
        lo,hi=-.009,.03
        for j in range(16):
            z=(lo+hi)/2
            vv[ids,2]=v[ids,2]-z
            Q=BVHTree.FromPolygons(vv.tolist(),faces[s:t],all_triangles=True)
            if len(Q.overlap(P)):hi=z
            else:lo=z
        v[ids,2]-=lo-.00014
        m.v=list(v)
    raise_by=.6-max(v[2] for v in m.v)
    for v in m.v:
        if v[2]>-.099:v[2]+=raise_by



# Wearables and pickups


def make_mitts():
    m=Model('mitts',400)
    box=chart(0,464,400,266)
    thumb_box=chart(360,922,140,102)
    for side in [1,-1]:
        def place(p):
            x,y,z=p
            a=-.195
            u=x*cos(a)-y*sin(a)
            v=y*cos(a)+x*sin(a)
            return m.pt([side*(.787+u),v-.057*side,z+.021*y],p)
        rows=[]
        profile=[(-.871,.325,.135),(-1.016,.421,.223),(-.954,.538,.325),(-.64,.551,.339),
                 (-.519,.484,.281),(-.45,.43,.219),(-.11,.56,.29),(.31,.589,.345),(.691,.492,.302),(.92,.291,.187)]
        for z,r,b in profile:
            row=[]
            for i,h,a in around(8,-4):
                row.append(place([sin(a)*r-.061*max(z,0),z,cos(a)*b+.036*max(z,0)]))
            rows.append(row)
        t=place([-.083,1.032,.031])
        bottom=place([0,-.821,0])
        def face(ids,pars,thumb=False):
            if side<0:ids=ids[::-1];pars=pars[::-1]
            u=thumb_box if thumb else box
            m.face(ids,[u(a,b) for a,b in pars],(wool,int(thumb)) if side>0 else None,
                [(a,b,*m.attrs[i]) for i,(a,b) in zip(ids,pars)])
        vs=[.071,.133,.208,.337,.393,.422,.559,.724,.862,.949]
        for i,h,a in around(8):
            u,v=i/8,(i+1)/8
            face([bottom,rows[0][h],rows[0][i]],[((u+v)/2,0),(v,vs[0]),(u,vs[0])])
            for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
                if i in (5,6) and j in (5,6):continue
                face([lo[i],lo[h],hi[h],hi[i]],[(u,vs[j]),(v,vs[j]),(v,vs[j+1]),(u,vs[j+1])])
            face([rows[-1][i],rows[-1][h],t],[(u,vs[-1]),(v,vs[-1]),((u+v)/2,1)])
        th=[border(rows,5,5,2,2)]
        # Thumb cross sections follow the angled opening around the palm.
        for cx,cy,w,b in [(.668,.012,.237,.192),(.838,.222,.171,.155)]:
            th.append([place([cx-.74*w*cos(a),cy+.675*w*cos(a),-.016+b*sin(a)]) for i,h,a in around(8,3)])
        tip=place([.926,.349,-.018])
        for i,h,a in around(8):
            u,v=i/8,(i+1)/8
            for j,(lo,hi) in enumerate(zip(th,th[1:])):
                face([lo[i],lo[h],hi[h],hi[i]],[(u,j*.373),(v,j*.373),(v,(j+1)*.373),(u,(j+1)*.373)],True)
            face([th[-1][i],th[-1][h],tip],[(u,.746),(v,.746),((u+v)/2,1)],True)
    compact(m)
    m.resize(.6)


def make_bucket():
    m=Model('bucket',350)
    # Profile from the dark interior, around the rolled brass rim, up the enamel.
    N=16
    profile=[(.176,.343),(.248,.12),(.264,.009),(.276,0),(.277,.028),(.269,.04),
            (.259,.114),(.226,.304),(.218,.361),(.225,.379)]
    rows=[]
    for j,(r,z) in enumerate(profile):
        row=[]
        for i,k,a in around(N,-8):
            dent=(gauss(a+.77,.38)+.54*gauss(a-2.25,.39))*gauss(z-.30,.063)
            rim=sin(5*a+.28)+.44*cos(a*3)
            rr=r-.027*dent+(.00035 if j in (1,2) else .0021)*rim+.002*sin(a+2*z)*z
            p=turn(a)*rr+Z*(z+.0042*rim+.003*sin(a*3)*z)
            if j==9:
                p[2]+=.006+.015*gauss(a+.5,.39)+.011*gauss(a-2,.66)
            row.append(m.pt(p))
        rows.append(row)
    inner=m.pt([0,0,.342])
    crown=m.pt([-.039,-.026,.418])
    # inset crown ring for the curved snowy cap
    rows.append([m.pt(turn(a)*.179+Z*(.401+.012*cos(3*a+1))) for i,k,a in around(8,-4)])
    side=chart(400,464,624,216)
    inside=chart(400,680,624,50)
    lid=chart(584,730,188,192)
    def topuv(i):
        x,y,z=m.v[i]
        return lid(.5+x/.468,.5+y/.468)
    for i,k,a in around(N):
        u,v=i/N,(i+1)/N
        for j in range(-1,9):
            if j==-1:ids=[inner,rows[0][k],rows[0][i]]
            else:ids=[rows[j][i],rows[j][k],rows[j+1][k],rows[j+1][i]]
            if j<2:
                box=inside
                lo,hi=[0,.265,.72,1][j+1:j+3]
                key=(pail,'inside')
            else:
                box=side
                lo,hi=[0,.042,.115,.144,.304,.746,.907,1][j-2:j]
                key=(pail,'outside')
            uv=[(u,lo),(v,lo),(v,hi),(u,hi)] if j>=0 else [((u+v)/2,lo),(v,hi),(u,hi)]
            m.face(ids,[box(x,y) for x,y in uv],key,[(x,y,*(m.v[w])) for (x,y),w in zip(uv,ids)])
    ziprings(m,rows[9],rows[-1],topuv,(pail,'lid'))
    for i,k,a in around(8):
        m.face([rows[-1][i],rows[-1][k],crown],topuv,(pail,'lid'))
    m.resize(.55)


def make_cocoa():
    m=Model('cocoa',350)
    N=14
    body=chart(0,730,392,172)
    foot=chart(664,922,108,102)
    disk=chart(392,730,192,192)
    handle=chart(500,922,164,102)
    R=[]
    for r,z in [(.112,0),(.167,.042),(.193,.118),(.187,.181),(.167,.239),(.17,.291),(.154,.311),(.134,.283)]:
        R.append([m.pt(turn(a)*(r+.0023*sin(3*a+13*z))+Z*(z+.002*cos(2*a+1))) for i,k,a in around(N,-7)])
    def flat(i):
        x,y,z=m.v[i]
        for cx,cy,r,h in mallows:
            if z>.30 and (x-cx)**2+(y-cy)**2 < r**2:
                x=cx+(x-cx)*.758
                y=cy+(y-cy)*.758
        return disk(.5+x/.318,.5+y/.318)
    def bottom(i):
        x,y,z=m.v[i]
        return foot(.5+x/.232,.5+y/.232)
    m.face(R[0][::-1],bottom,(cacao,'base'))
    height=[0,.157,.37,.547,.719,.857,.943,1]
    for i,k,a in around(N):
        u,v=i/N,(i+1)/N

        for j,(lo,hi) in enumerate(zip(R,R[1:])):
            if i==10 and j in [1,3]:continue
            ids=[lo[i],lo[k],hi[k],hi[i]]
            q=[(u,height[j]),(v,height[j]),(v,height[j+1]),(u,height[j+1])]
            m.face(ids,[body(x,y) for x,y in q],(cacao,'glaze'),[(x,y,*m.v[l]) for (x,y),l in zip(q,ids)])
    H=[[R[1][10],R[1][11],R[2][11],R[2][10]]]
    for x,z,a in [(.222,.069,.073),(.261,.085,.718),(.286,.125,1.309),(.286,.174,1.881),(.258,.212,2.56),(.215,.225,3.098)]:
        H.append([m.pt([x-s*.025*sin(a),y*.026,z+s*.025*cos(a)]) for y,s in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    H.append([R[4][10],R[4][11],R[3][11],R[3][10]])
    for j,(lo,hi) in enumerate(zip(H,H[1:])):
        for i,k,a in around(4):
            m.face([lo[i],lo[k],hi[k],hi[i]],
                [handle(t/7,y/4) for t,y in [(j,i),(j,i+1),(j+1,i+1),(j+1,i)]],(cacao,'handle'))
    loops=[R[-1]]
    for idx,(x,y,r,z) in enumerate(mallows):
        A=[];B=[]
        for i,k,a in around(6,.284+idx*.53):
            d=turn(a)
            A.append(m.pt(np.array([x,y,.284])+d*r))
            B.append(m.pt(np.array([x+.002,y+.001,z-.009])+d*r*.83+Z*.005*sin(a+idx*2.4)))
        top=m.pt([x+.003,y,z])
        for i,k,a in around(6):
            m.face([A[i],A[k],B[k],B[i]],flat,(cacao,'mallow'))
            m.face([B[i],B[k],top],flat,(cacao,'mallow'))
        loops.append(A)
    fill_loops(m,loops,flat,(cacao,'drink'))
    m.resize(.35,2)



# Geometry and atlas preflight


def audit(m):
    from mathutils.bvhtree import BVHTree
    faces=[tuple(f) for f,u in m.fs]
    V=[Vector(v) for v in m.v]
    tree=BVHTree.FromPolygons(V,faces,all_triangles=True)
    bad=[(faces[i],faces[j]) for i,j in tree.overlap(tree) if i<j and not (set(faces[i])&set(faces[j]))]
    assert not bad,(m.name,bad)
    edges={tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1])}
    short=min((V[i]-V[j]).length for i,j in edges)
    assert short>=.01,(m.name,short)
    volume=sum(V[a].dot(V[b].cross(V[c])) for a,b,c in faces)/6
    assert volume>0,(m.name,'reversed winding')
    assert np.isfinite(m.norm).all() and np.min(np.linalg.norm(m.norm,axis=1))>.999
    print('Mesh check',m.name,'shortest edge (mm)',round(1000*short,2), 'volume',round(volume,7))
    if m.name=='bucket':
        radius=tree.find_nearest((0,0,.015))[3]
        print('Helmet fit radius',radius)
        assert radius>.25


def check_islands():
    # Count coincident uses of the same charts just once (mittens and stacked balls).
    faces=set()
    for m in models.values():
        for ix,uv in m.fs:
            f=tuple(sorted(tuple(round(float(z),5) for z in q) for q in uv[:3]))
            faces.add(f)
    links={}
    for f in faces:
        for a in f:links.setdefault(a,set()).update(f)
    charts=[]
    seen=set()
    for a in links:
        if a in seen:continue
        q={a}
        island=set()
        while q:
            v=q.pop()
            island.add(v)
            q|=links[v]-island
        seen|=island
        charts.append(island)
    # Test every island vertex against all edges on each other island.
    minimum=N
    for group in charts:
        A=np.array(list(group))
        assert A.min()>=0 and A.max()<=N
        edges=set()
        for a in links:
            if a in group:continue
            for b in links[a]:
                if a<b:edges.add((a,b))
        a,b=np.array(list(edges)).transpose(1,0,2)
        select=np.all((np.maximum(a,b)>=A.min(0)-20)&(np.minimum(a,b)<=A.max(0)+20),axis=1)
        if not select.any():continue
        d=b[select]-a[select]
        u=A[:,None,:]-a[select]
        t=sat(dot(u,d)/dot(d,d))
        minimum=min(minimum,np.linalg.norm(u-t[...,None]*d,axis=-1).min())
    print(len(charts),'unique charts, minimum gap',minimum,'pixels')
    assert minimum>=8



# GLB verification, export and sheet layout


def inspect_glb(m):
    blob=(out/(m.name+'.glb')).read_bytes()
    magic,version,size,length,kind=struct.unpack('<4sIIII',blob[:20])
    assert magic==b'glTF' and version==2 and size==len(blob)
    doc=json.loads(blob[20:20+length])
    data=blob[28+length:]
    def view(i):
        v=doc['bufferViews'][i]
        pos=v.get('byteOffset',0)
        return data[pos:pos+v['byteLength']]
    assert len(doc['nodes'])==len(doc['meshes'])==len(doc['images'])==len(doc['materials'])==1
    assert not set(doc['nodes'][0]).intersection(['scale','rotation','translation','matrix','camera','skin'])
    assert not set(doc).intersection(['cameras','animations','skins'])
    p,=doc['meshes'][0]['primitives']
    assert set(p['attributes'])=={'NORMAL','POSITION','TEXCOORD_0'} and 'targets' not in p
    assert doc['accessors'][p['indices']]['count']==len(m.fs)*3
    att=doc['accessors'][p['attributes']['POSITION']]
    assert np.allclose(np.subtract(att['max'],att['min']),m.dims[[0,2,1]],atol=1e-5)
    assert 'baseColorTexture' in doc['materials'][0]['pbrMetallicRoughness']
    assert doc['images'][0]['mimeType']=='image/jpeg'
    img=view(doc['images'][0]['bufferView'])
    assert img==(tmp/'suncap.jpg').read_bytes()
    print('Verified',m.name,len(blob),hashlib.sha256(img).hexdigest()[:12])


def export_all(im):
    mat=bpy.data.materials.new('Suncap')
    mat.use_backface_culling=True
    mat.use_nodes=True
    t=mat.node_tree.nodes.new('ShaderNodeTexImage')
    t.image=im
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=1
    mat.node_tree.links.new(t.outputs[0],bs.inputs['Base Color'])
    for name,m in models.items():
        m.ob.data.materials.append(mat)
        bpy.ops.object.select_all(action='DESELECT')
        m.ob.select_set(True)
        bpy.context.view_layer.objects.active=m.ob
        bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_selection=True,export_apply=True,
            export_image_format='AUTO',export_yup=True,export_texcoords=True,export_normals=True,
            export_tangents=False,export_animations=False,export_cameras=False,export_lights=False,export_morph=False,
            export_draco_mesh_compression_enable=False)
        m.ob.data.materials.clear()
        inspect_glb(m)
    (out/'notes.md').write_text("""# Snowball Fight

One 1024 × 1024 sRGB JPEG is embedded byte for byte in each GLB. The models use one solid Base Color material and share the same UV layout. The lighting is painted for an unlit renderer.

| Model | Triangles | Limit | Loose shells |
| --- | ---: | ---: | ---: |
"""+''.join(f'| {m.name} | {len(m.fs)} | {m.limit} | {m.shells} |\n' for m in models.values())+"""
The open skirts of the pile and heap reach 10 cm below ground. Their visible heights are 60 and 40 cm. Each of the ten stacked balls is separate, as are the two mittens. The helmet is hollow. Pickups and flying pieces sit at Z = 0 in Blender. The sheet fits each prop independently.

I would still soften the angular mug handle and the tips of the broken chunks. The lost mitten and leaf have shallow relief, so they flatten at grazing angles.
""")


def prepare_ground():
    import bmesh
    for name in ('heap','pile'):
        m=models[name]
        me=m.ob.data
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-6,plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
        bm.to_mesh(me)
        bm.free()
        m.v=[np.array(v.co[:]) for v in me.vertices]


def flat_mat(col):
    mat=bpy.data.materials.new('Lettering')
    mat.use_nodes=True
    nt=mat.node_tree
    em=nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=[*((np.array(col)/255+.055)/1.055)**2.4,1]
    nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
    return mat


def sheet():
    W,H=1600,2080
    obs=[]
    cream=flat_mat([255,245,222])
    gold=flat_mat([255,205,115])
    pale=flat_mat([210,228,251])
    def label(x,y,txt,sz,mat=cream,sp=1,align='LEFT',bold=0):
        curve=bpy.data.curves.new('Type','FONT')
        curve.body=txt
        curve.size=sz
        curve.align_x=align
        curve.align_y='CENTER'
        curve.space_character=sp
        curve.offset=bold
        ob=bpy.data.objects.new(txt,curve)
        ob.location=(x-W/2,H/2-y,50)
        ob.data.materials.append(mat)
        scene.collection.objects.link(ob)
        obs.append(ob)
    label(54,70,'Snowball Fight',72,cream,1,'LEFT',.55)
    label(1544,76,'UNLIT    /    10 PROPS    /    ONE 1024 × 1024 ATLAS',23,gold,1.16,'RIGHT')
    details=[
    ('ball-giant','140 cm',(-8,7),(139,22),292),
    ('ball-big','60 cm',(-4,9),(-151,15),277),
    ('bucket','55 cm',(22,11),(-150,-22),282),
    ('cocoa','35 cm tall',(8,23),(152,42),272),
    ('mitts','60 cm',(-8,59),(158,43),276),
    ('pile','80 cm',(-10,15),(141,27),265),
    ('heap','120 cm',(14,29),(-146,18),250),
    ('ball','16 cm',(7,7),(-134,17),230),
    ('lump-1','7 cm',(-37,14),(122,27),173),
    ('lump-2','5 cm',(20,24),(-123,6),173)]
    # Background and small soft catalog shadows, kept separate from the game texture.
    Y,X=np.ogrid[H-1:-1:-1,0:W]
    yrow=((Y-134)%386)/386
    bg=mix(np.float32([73,88,129]),np.float32([110,137,174]),(.5-.5*cos(tau*yrow)).astype('f'))
    bg=np.broadcast_to(bg,(H,W,3)).copy()
    bg+=np.float32([5,6,6])*np.cos((X-400)*tau/800).astype('f')[...,None]
    bg[Y[:,0]<133]=[57,73,111]
    for j,(name,dim,a,b,h) in enumerate(details):
        left=800*(j%2)
        y=134+j//2*386
        label(left+53,y+40,'%02d'%(j+1),23,gold,1.1)
        label(left+103,y+38,name,36,cream,1.04,'LEFT',.38)
        label(left+747,y+40,dim,24,pale,1.05,'RIGHT')
        for i,(yaw,pitch) in enumerate([a,b]):
            m=models[name]
            cx=left+[219,581][i]
            cy=y+209
            ob,span=instance(m,cx-W/2,H/2-cy,341 if name not in ['lump-1','lump-2'] else 219,h,yaw,pitch)
            obs.append(ob)
            w=span[0]
            sy=cy+.47*span[1]
            dx=X-cx-5
            dy=Y-sy
            if name in ('mitts','pile','heap'):
                sy-=span[1]*(.095 if name=='pile' else .139)
                dy=Y-sy
                shadow=1.22*gauss(dx,w*.47)*gauss(dy,36)
            else:
                shadow=gauss(dx,w*.37)*gauss(dy,14)+.49*gauss(dx,w*.26)*gauss(dy,6.4)
            bg-=mod(np.float32([48,56,59]),shadow.astype('f'))
    bg[134:H-134,799:801]=[129,150,184]
    for y in range(134,H,386):bg[H-y-1:H-y+1,46:-46]=[129,150,184]
    scene.cycles.samples=36
    scene.cycles.use_adaptive_sampling=False
    fg=render_views('catalog',W,H)
    scene.cycles.samples=5
    # Contact under wide low fixtures follows their actual footprint
    alpha=fg[:,:,3]
    footprint=np.zeros_like(alpha)
    for step in range(-24,25,3):
        footprint+=np.roll(alpha,(-10,step+6),axis=(0,1))*gauss(step,13.)/7.68
    soft=np.zeros_like(alpha)
    for step in range(-20,21,2):
        soft+=np.roll(footprint,step,axis=0)*gauss(step,11.)/9.68
    bg-=mod([38,41,49],soft*smooth(155,275,(Y-134)%386)*(Y>=906)*(Y<1678)*((X<800)|(Y<1292)))
    save_png(mix(bg,fg[:,:,:3]*255,fg[:,:,3]),out/'sheet.png')
    for ob in obs:bpy.data.objects.remove(ob,do_unlink=True)


def distance_check():
    # Calibrate pixel sizes to the centre of a 720p, 53-degree vertical field of view.
    W,H=1740,1100
    obs=[]
    for distance,items,sx in [(1,['ball','lump-1','lump-2','cocoa','mitts','bucket'],150),
                              (5,['ball','ball-big','ball-giant','heap','pile','bucket','mitts','cocoa','lump-1','lump-2'],-191),
                              (15,list(models),-417)]:
        scale=720/distance
        left=-W/2+25
        for i,key in enumerate(items):
            m=models[key]
            w=scale*m.dims[0]
            ob,span=instance(m,left+w/2,sx,1,1,6,34 if key=='mitts' else 19,scale)
            obs.append(ob)
            left+=w+(24 if distance==1 else 66 if distance==5 else 132)
    scene.cycles.samples=16
    fg=render_views('pass',W,H)
    save_png(mix([98,113,149],fg[:,:,:3]*255,fg[:,:,3]),tmp/'distance.png')
    for ob in obs:bpy.data.objects.remove(ob,do_unlink=True)


def main():
    make_snow()
    make_pile()
    settle(models['pile'])
    make_heap()
    make_mitts()
    make_bucket()
    make_cocoa()
    for m in models.values():m.build()
    for m in models.values():audit(m)
    check_islands()
    for name,size in zip(['ball','ball-big','ball-giant','pile','heap','lump-1','lump-2','mitts','bucket'],
                         [.16,.60,1.4,.8,1.2,.07,.05,.6,.55]):
        assert abs(models[name].dims[0]/size-1)<.05
    for name,height in [('pile',.6),('heap',.4),('cocoa',.35)]:
        assert abs(max(v[2] for v in models[name].v)/height-1)<.05
    if 'audit' in argv:return
    im=bake()
    export_all(im)
    # Clip the buried skirts only for the presentation renders.
    prepare_ground()
    mat=emission(im)
    for m in models.values():m.ob.data.materials.append(mat)
    stage()
    sheet()
    if 'inspect' in argv:
        for j,items in enumerate([['ball','ball-big','ball-giant','pile','heap'],['bucket','cocoa','mitts','lump-1','lump-2']]):
            inspect_set(items,[(0,0),(90,5),(180,10),(-90,5),(39,39),(-137,-24)],'sides'+str(j),257)
        distance_check()
        inspect_set(list(models),[(0,18),(119,30),(-69,13)],'small',83)


if __name__=='__main__':main()
