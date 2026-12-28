"""One side of the joinery is built in world coordinates, then turned 180 degrees.
All profiles below use metres. No hidden closed primitives."""
import bpy,math,json,os
from math import pi,cos,sin,sqrt,tau
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
uvs=json.load(open('tmp/charts.json'))
class Model:
    def __init__(self,k):
        self.idx={};self.verts=[];self.faces=[];self.tex=[];self.k=k;self.count=0
    def vid(self,p):
        p=tuple(round(s*t,6) for t,s in zip(p,(R,R,1)))
        if p not in self.idx:
            self.idx[p]=len(self.verts)
            self.verts.append(p)
        return self.idx[p]
    def emit(self,co,chart,uv,rev=False):
        a,b,w,h,k=uvs[chart]
        assert k==self.k
        f=[self.vid(q) for q in co]
        assert len(set(f))==len(f),(chart,co)
        if rev:f=f[::-1];uv=uv[::-1]
        W,H=[(2048,2048),(1024,512)][k]
        self.tex.extend(((a+w*max(0,min(1,x)))/W,1-(b+h*(1-max(0,min(1,y))))/H) for x,y in uv)
        self.faces.append(f)
        self.count+=len(f)-2
    def join_seams(self):
        # Split any through edge at the matching T joints of the adjacent panel,
        # interpolating in each panel's own chart. No snapping between close pieces.
        import numpy as np
        from collections import Counter
        def edges(f):
            return [tuple(sorted((a,b))) for a,b in zip(f,f[1:]+f[:1])]
        counts=Counter(e for f in self.faces for e in edges(f))
        co=np.array(self.verts)
        active=[e for e,n in counts.items() if n==1]
        knots={}
        for a,b in active:
            start=co[a];d=co[b]-start
            idx=np.where(np.all((co>=np.minimum(start,co[b])-1e-6)&(co<=np.maximum(start,co[b])+1e-6),axis=1))[0]
            delta=co[idx]-start
            t=(delta@d)/(d@d)
            hit=np.where((t>1.e-5)&(t<.99999)&(np.linalg.norm(delta-t[:,None]*d,axis=1)<.000001))[0]
            if len(hit):
                pts=sorted((t[i],int(idx[i])) for i in hit)
                knots[a,b]=pts
                knots[b,a]=[(1-r,i) for r,i in pts[::-1]]
        faces,tex=[],[]
        def split(tri,uv):
            for k,(a,b) in enumerate(zip(tri,tri[1:]+tri[:1])):
                if (a,b) not in knots:continue
                x,y,z=uv[k],uv[k-2],uv[k-1]
                pts=[(a,x)]+[(j,tuple(np.array(x)*(1-t)+np.array(y)*t)) for t,j in knots[a,b]]+[(b,y)]
                for (i0,t0),(i1,t1) in zip(pts,pts[1:]):
                    split([i0,i1,tri[k-1]],[t0,t1,z])
                return
            faces.append(tri);tex.extend(uv)
        offset=0
        for f in self.faces:
            uv=self.tex[offset:offset+len(f)];offset+=len(f)
            if not any(e in knots for e in edges(f)):
                faces.append(f);tex.extend(uv);continue
            for i in range(1,len(f)-1):
                split([f[0],f[i],f[i+1]],[uv[0],uv[i],uv[i+1]])
        self.faces,self.tex=faces,tex
        self.count=sum(len(f)-2 for f in faces)
    def finish(self):
        self.join_seams()
        nm,mn,ma=[('hard','hard','solid'),('hard-light','hard.001','lit_shine')][self.k]
        me=bpy.data.meshes.new(mn)
        me.from_pydata(self.verts,[],self.faces)
        me.update()
        assert not me.validate(verbose=True)
        layer=me.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',[x for xy in self.tex for x in xy])
        mat=bpy.data.materials.new(ma)
        mat.use_nodes=True
        nt=mat.node_tree
        img=nt.nodes.new('ShaderNodeTexImage')
        img.image=bpy.data.images.load(os.path.abspath('tmp/onsen%d.jpg'%self.k))
        img.location=(-530,330)
        shader=nt.nodes.get('Principled BSDF')
        shader.inputs['Roughness'].default_value=.75
        nt.links.new(img.outputs['Color'],shader.inputs['Base Color'])
        me.materials.append(mat)
        ob=bpy.data.objects.new(nm,me)
        bpy.context.collection.objects.link(ob)
        print(nm,len(me.vertices),'vertices,',self.count,'triangles')
        return ob
solid=Model(0); shine=Model(1);R=1
def face(p,key,uv=((0,0),(1,0),(1,1),(0,1)),rev=False):
    (solid,shine)[uvs[key][4]].emit(p,key,uv,rev)
def rect(x,y,w,h,z,r=0,n=1):
    # CCW, starting on the front edge
    a=w*.5;b=h*.5
    if r==0:return [(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z)]
    assert min(a,b)>r,(x,y,w,h,z,r)
    p=[]
    for i,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
        for j in range(n+1):
            t=(i-1+j/n)*pi/2
            p.append((x+sx*(a-r)+r*cos(t),y+sy*(b-r)+r*sin(t),z))
    return p[-1:]+p[:-1]
def circle(x,y,z,r,N,st=0):
    return [(x+r*cos(k*tau/N+st),y+r*sin(k*tau/N+st),z) for k in range(N)]
def texpos(p,dim=(0,1)):
    xs,ys=zip(*[(a[dim[0]],a[dim[1]]) for a in p])
    a,b=min(xs),min(ys);w,h=max(xs)-a,max(ys)-b
    return lambda q:((q[dim[0]]-a)/w,(q[dim[1]]-b)/h)
def area(p):
    return .5*sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))
def cap(p,key,holes=(),uv=None,rev=False):
    src=[p]+[h[::-1] if area(h)>0 else h for h in holes]
    if uv==None:uv=texpos(p)
    if not holes and len(p)==4:face(p,key,[uv(a) for a in p],rev);return
    coords=sum(src,[])
    ts=tessellate_polygon([[Vector(a[:2]) for a in s] for s in src])
    expected=abs(area(p))-sum(abs(area(h)) for h in holes)
    for ids in ts:
        q=[coords[i] for i in ids]
        ar=area(q)
        if abs(ar)<1e-9:continue
        expected-=abs(ar)
        face(q,key,[uv(a) for a in q],(ar<0)!=rev)
    assert abs(expected)<.00003,(key,expected)
def ring(p,q,key,c=0,d=1,bevel=None,rot=False,skip=(),uvmap=None):
    assert len(p)==len(q)
    n=len(p);m=n//4
    for i in range(n):
        if i in skip:continue
        j=(i+1)%n
        k=key if type(key)==str else key[i//m]
        if bevel and i%m!=0:k=bevel
        quad=[p[i],p[j],q[j],q[i]]
        uv=[(0,c),(1,c),(1,d),(0,d)]
        if uvmap:uv=[uvmap(a) for a in quad]
        elif rot:uv=[(v,u) for u,v in uv]
        face(quad,k,uv)
def turned(x,y,n,profile,st=0):
    # radius, elevation, material of band below, V range, repetitions
    first=last=None
    for r,z,*details in profile:
        p=circle(x,y,z,r,n,st)
        if last:
            key,*details=details
            a,b,k=(details+[0,1,1][len(details):])[:3]
            for i in range(n):
                j=(i+1)%n
                s=(i%(n//k))*k/n;t=s+k/n
                face([last[i],last[j],p[j],p[i]],key,[(s,a),(t,a),(t,b),(s,b)])
        else:first=p
        last=p
    return first,last
def sq(x,y,rows,n=1):
    # horizontal swept rounded rectangle. Each change of section is a true shared ring
    last=None
    for w,h,z,r,*args in rows:
        p=rect(x,y,w,h,z,r,n)
        if last:ring(last,p,*args)
        else:first=p
        last=p
    return first,last
def floor():
    # half a floor. Leave out all footprints, including the inlaid runner.
    p=[(-2.55,0,0),(-1.5,0,0),(-1.5,3.5,0),(1.5,3.5,0),(1.5,0,0),(2.55,0,0),(2.55,4.5,0),(4.48,4.5,0),(4.48,7.596,0),(-4.48,7.596,0),(-4.48,4.5,0),(-2.55,4.5,0)]
    holes=[rect(1.95,6.30,1.064,.464,0,.026),rect(-3,4.7,.35,.35,0,.028)]
    for s in (-1,1):
        holes+=[rect(2.72*s,6.2,.24,.24,0,.026),rect(-1.95+.5*s,6.2,.070,.36,0,.017)]
    cap(p,'floor',holes,lambda q:(q[0]/8.96+.5,q[1]/7.596))
    for k in (7,8,9):
        a,b=p[k:k+2]
        face([(*a[:2],-.10),(*b[:2],-.10),b,a],'rimwood')
    for s in (-1,1):
        a=rect(.75*s,1.75,1.5,3.5,.020)
        cap(a,'rug',uv=lambda q:(abs(q[0])/1.5,q[1]/3.5))
    a,b=rect(0,0,3,7,0),rect(0,0,3,7,.020)
    ring(a,b,'rugedge',skip=[0,3])
def deck():
    # finished tatami field with cutouts for through tenons and andon
    x=-3.55
    field=rect(-3.536,0,1.848,8.84,.27)
    holes=[rect(-2.72,y,.194,.194,.27,.015) for y in (-3.1,0,3.1)]
    holes.extend([rect(-3,1.6,.35,.35,.27,.028),rect(-3.6,3.1,.496,.496,.27,.052,2)])
    cap(field,'tatami',holes)
    # base rail, including revealed sides and back
    a=rect(x,0,2,9,0);b=rect(x,0,2,9,.218);c=rect(x-.0025,0,1.975,8.97,.24)
    lower=[(-4.48,4.5),(-4.55,4.5),(-4.55,1.5),(-4.55,-1.5),(-4.55,-4.5),(-4.48,-4.5)]
    for u,v in zip(lower,lower[1:]):
        face([(*u,-.10),(*v,-.10),(*v,0),(*u,0)],'rimwood')
    for i in range(4):
        j=(i+1)%4
        n=3 if i%2 else 1
        def vtx(p,t):return tuple((1-t)*A+t*B for A,B in zip(p[i],p[j]))
        for k in range(n):
            face([vtx(a,k/n),vtx(a,(k+1)/n),vtx(b,(k+1)/n),vtx(b,k/n)],'step',[(0,0),(0,1),(1,1),(1,0)])
            face([vtx(b,k/n),vtx(b,(k+1)/n),vtx(c,(k+1)/n),vtx(c,k/n)],'cedar',[(.58,0),(.58,1),(.9,1),(.9,0)])
    f=rect(-3.536,0,1.848,8.84,.24)
    for i in [0,1,2]:
        j=i+1
        p=[c[i],c[j],f[j],f[i]]
        if i==0:p[0]=(-4.46,-4.485,.24)
        if i==2:p[1]=(-4.46,4.485,.24)
        face(p,'rimwood')
        face([f[i],f[j],field[j],field[i]],'ink')
    # Frame and panel screen at back, narrow top rail
    wall=-4.5
    # back of the sill tucks into the screen rebate
    a=rect(wall,0,.08,8.97,.24)
    b=rect(wall,0,.08,8.97,1.065)
    ring(a,b,'shadow',skip=[1,3])
    for side in (1,-1):
        for i in (-1,0,1):
            xw=wall+side*.04
            lo=i*2.99-1.495;hi=lo+2.99
            cuts=[lo,hi]
            if side==1 and i<0:cuts.insert(1,-4.42)
            if side==1 and i>0:cuts.insert(1,4.42)
            for l,h in zip(cuts,cuts[1:]):
                bottom=.27 if side==1 and abs((h+l)/2)<4.42 else .24
                pts=[(xw,l,bottom),(xw,h,bottom),(xw,h,1.065),(xw,l,1.065)]
                face(pts,'panels',[((z-.24)/.825,(y-lo)/2.99) for _,y,z in pts],side==-1)
    _,q=sq(wall,0,[(.08,8.97,1.065,0),(.10,9,1.08,0,'shadow',.1,.36,None,True),(.10,9,1.135,0,'rimwood'),(.073,8.973,1.15,0,'rim')])
    cap(q,'cedar')
def column(y,i):
    x=-2.72
    last=None
    def level(w,z,r,key,*args,skip=()):
        nonlocal last
        q=rect(x,y,w,w,z,r)
        if last:ring(last,q,key,*args,skip=skip)
        last=q
    if abs(y)>4:
        level(.24,0,.026,'stone')
        level(.24,.078,.026,'stone',0,.79)
        level(.22,.10,.020,'stone',.79,1)
        z=.10
    else:z=.27
    level(.194,z,.015,'shadow')
    level(.204,z+.032,.019,'char')
    level(.186,z+.186,.018,'foot',0,1,'shadow')
    level(.17,z+.199,.014,'rimwood')
    level(.19,z+.215,.014,'shadow')
    level(.19,z+.264,.014,'gold')
    level(.17,z+.275,.013,'rim')
    level(.17,2.656,.013,['post'+str((i%2)+1),'post'+str(2*(i%2)),'post1','post3'],0,1,'edge')
    level(.202,2.681,.014,'shadow')
    level(.202,2.733,.014,'gold')
    level(.18,2.746,.015,'rim')
    level(.196,2.797,.016,'shadow')
    level(.233,2.848,.019,'leg',.3,.7,'shadow')
    level(.282,2.89,.028,'edge')
    # open the bearing where each long beam enters the capital
    level(.282,3.11,.028,'kiku',0,1,'shadow',skip=(0,4))
    level(.23,3.136,.018,'rimwood')
    level(.20,3.178,.015,'leg',.44,.77,'edge')
    level(.174,3.2,.013,'edge')
    cap(last,'end')
    for sign in (-1,1):
        yy=y+sign*.141
        for dr in (-1,1):
            a=dr*.113;b=dr*.075
            face([(x+a,yy,2.89),(x+b,yy,2.89),(x+b,yy,3.11),(x+a,yy,3.11)],'shadow',rev=dr*sign<0)
        if abs(y+sign)>6.2:
            # upswept exposed rafter ends
            p=None
            for dst,w,lo,hi in [(.141,.15,2.89,3.11),(.221,.16,2.924,3.115),(.272,.16,2.98,3.127),(.306,.164,3.064,3.14),(.311,.136,3.103,3.13)]:
                yy=y+sign*dst
                q=[(x+sign*a*w*.5,yy,z) for a,z in [(-1,lo),(-1,hi),(1,hi),(1,lo)]]
                if p:ring(p,q,['rimwood','cedar','rimwood','shadow'])
                p=q
            face(q,'end')
def rafters():
    x=-2.72
    for i,y in enumerate([-6.2,-3.1,0,3.1,6.2]):column(y,i)
    for y in [-6.2,-3.1,0,3.1]:
        a,b=y+.141,y+3.1-.141
        for s in (-1,1):
            pts=[(x+.075*s,a,2.89),(x+.075*s,b,2.89),(x+.075*s,b,3.11),(x+.075*s,a,3.11)]
            face(pts,'beam0' if s==1 else 'beam2',[(0,0),(0,1),(1,1),(1,0)],s==-1)
        perch=[rect(x,-5.6,.112,.112,3.11)] if y==-6.2 else []
        cap(rect(x,(a+b)/2,.15,b-a,3.11),'cedar',perch)
        cutouts=[]
        for p in hems:
            if a<p[0][1]<b:cutouts.append(p)
        cap(rect(x,(a+b)/2,.15,b-a,2.89),'beam1',cutouts,rev=True)
hems=[]
def flags():
    hems.clear()
    for s in [-1,1]:
        for i in range(5):
            cy=s*(.47+.54*i)
            N=6
            p=[]
            for j in range(N+1):
                t=j/N
                x=-2.72+.016*sin(8*t+i*.81)+.008*cos(t*pi)
                y=cy+.51*(t-.5)
                z=(2.41 if i%2==0 else 2.395)+.014*sin(tau*t+i)*.59-.013*sin(t*pi)
                p.append((x,y,z))
            tex='flag'+str([1,2,0,3,1][i])
            for j in range(N):
                def seg(k,h,d):
                    x,y,z=p[k]
                    return (x*(1-.58*h)-2.72*.58*h+.010*d,y,z+h*(2.89-z))
                for d in (-1,1):
                    face([seg(j,0,d),seg(j+1,0,d),seg(j+1,1,d),seg(j,1,d)],tex,[(j/N,0),((j+1)/N,0),((j+1)/N,1),(j/N,1)],d<0)
                face([seg(j,0,-1),seg(j+1,0,-1),seg(j+1,0,1),seg(j,0,1)],'ink')
            hems.append([seg(j,1,1) for j in range(N+1)]+[seg(j,1,-1) for j in reversed(range(N+1))])
            for j in [0,N]:
                face([seg(j,0,-1),seg(j,0,1),seg(j,1,1),seg(j,1,-1)],'ink',rev=j==N)
def build():
    global R
    from props import desk,bench,tea,lamps
    for R in (1,-1):
        for fn in (floor,deck,flags,rafters,lamps,desk,bench,tea):
            k=solid.count;fn();print(fn.__name__,solid.count-k)
    solid.finish()
    if shine.count:shine.finish()
