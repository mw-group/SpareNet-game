"""Cage construction. Coordinates in Blender metres, with the bow facing -Y.
A branch shares a ring with its parent, including at the fork of each hand."""
import bpy, bmesh, numpy as np, math
from math import pi,cos,sin,sqrt
from mathutils import Vector
from collections import defaultdict, Counter
import rig
def unit(v):return v/max(.0000001,np.linalg.norm(v))
def mix(a,b,t):return {a:1-t,b:t}
def wsum(w1,w2,k):
    if isinstance(w1,str):w1={w1:1}
    if isinstance(w2,str):w2={w2:1}
    return {i:w1.get(i,0)*(1-k)+w2.get(i,0)*k for i in w1.keys() | w2.keys()}
class Cage:
    def __init__(self,name):
        self.name=name
        self.pts=[];self.W=[];self.faces=[];self.panel={}
    def v(self,p,w):
        self.W.append({w:1} if isinstance(w,str) else w)
        self.pts.append(np.array(p,dtype=float))
        return len(self.pts)-1
    def P(self,rr):return np.array([self.pts[i] for i in rr])
    def chart(self,name,w,h):
        assert name not in self.panel,name
        self.panel[name]=[w,h]
        self.key=name
    def f(self,ids,uv,mat=0):
        if len(ids)==4:
            p=self.P(ids)
            if np.linalg.norm(p[0]-p[2])>np.linalg.norm(p[1]-p[3])*1.025:
                ids=ids[1:]+ids[:1];uv=uv[1:]+uv[:1]
            self.f(ids[:3],uv[:3],mat);self.f([ids[i] for i in (0,2,3)],[uv[i] for i in (0,2,3)],mat)
        else:self.faces.append([self.key,ids,np.array(uv,float),mat])
    def between(self,a,b,ta,tb,skip=(),mat=0):
        m=len(a);n=len(b)
        i=j=0
        while i<m or j<n:
            x=(i+1)*n;y=(j+1)*m
            if x==y:
                if i not in skip:self.f([a[i],a[(i+1)%m],b[(j+1)%n],b[j]],[(i/m,ta),((i+1)/m,ta),((j+1)/n,tb),(j/n,tb)],mat)
                i+=1;j+=1
            elif x<y:
                self.f([a[i],a[(i+1)%m],b[j%n]],[(i/m,ta),((i+1)/m,ta),(j/n,tb)],mat);i+=1
            else:
                self.f([a[i%m],b[(j+1)%n],b[j]],[(i/m,ta),((j+1)/n,tb),(j/n,tb)],mat);j+=1
    def cap(self,ring,t,end,point,mat=0):
        n=len(ring)
        for i in range(n):self.f([ring[i],ring[(i+1)%n],point],[(i/n,t),((i+1)/n,t),(.5,end)],mat)
    def bind(self,arm,mats):
        # Prune unused cage handles in the centres of sockets
        used=sorted({i for _,face,_,_ in self.faces for i in face});ids={v:i for i,v in enumerate(used)}
        mesh=bpy.data.meshes.new(self.name);ob=bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(ob)
        mesh.from_pydata(self.P(used).tolist(),[],[[ids[j] for j in f] for _,f,uv,mat in self.faces])
        for m in mats:mesh.materials.append(m)
        layer=mesh.attributes.new('cloth','INT','FACE')
        for face,(k,f,uv,mat) in zip(mesh.polygons,self.faces):
            face.material_index=mat;face.use_smooth=True
            layer.data[face.index].value=list(self.panel).index(k)
        tex=mesh.uv_layers.new()
        for t,co in zip(tex.data,np.concatenate([self.layout(k,uv) for k,f,uv,m in self.faces])):t.uv=(co[0]/1024,1-co[1]/1024)
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        # Pick outward direction from signed volume for every closed component.
        # For open reliefs use the known mounting normal.
        seen=set()
        for face in bm.faces:
            if face in seen:continue
            comp=[face];seen.add(face)
            for f in comp:
                for e in f.edges:
                    for q in e.link_faces:
                        if q not in seen:seen.add(q);comp.append(q)
            vec=sum((f.normal*f.calc_area() for f in comp),Vector((0,0,0)))
            if vec.length<.00001 or list(self.panel)[face[bm.faces.layers.int['cloth']]].startswith(('leaf','vine','thorn')):
                sign=sum(f.verts[0].co.dot(f.normal)*f.calc_area() for f in comp)
            else:
                edge=[e for f in comp for e in f.edges if e.is_boundary]
                rim=set(v for e in edge for v in e.verts)
                inner=set(v for f in comp for v in f.verts)-rim
                direction=sum((v.co for v in inner),Vector())/len(inner)-sum((v.co for v in rim),Vector())/len(rim)
                sign=vec.dot(direction)
            if sign<0:bmesh.ops.reverse_faces(bm,faces=comp)
        bm.normal_update()
        print('non-manifold',len([e for e in bm.edges if not e.is_manifold]),'edges',sum(e.calc_length()<.014 for e in bm.edges),'min',min(e.calc_length() for e in bm.edges))
        bm.to_mesh(mesh);bm.free()
        for j in used:
            for bo,amt in self.W[j].items():
                if amt>.001:(ob.vertex_groups.get(bo) or ob.vertex_groups.new(name=bo)).add([ids[j]],amt,'REPLACE')
        rig.bind(ob,arm);mesh.update();self.obj=ob
        return ob
    def stats(self):
        print(self.name,len(self.faces),Counter(''.join(c for c in k if c.isalpha()) for k,f,u,m in self.faces))
    def layout(self,k,uv):
        x,y,w,h,r=self.boxes[k]
        return [x,y]+(uv[:,::-1] if r else uv)*[w,h]
    def loop(self,p,a,b,n,w,ofs=0):
        return [self.v(np.array(p)+np.array(a)*cos((i+ofs)*2*pi/n)+np.array(b)*sin((i+ofs)*2*pi/n),w) for i in range(n)]
    def tube(self,name,sizes,rows,w,n,ref=(0,1,0),start=None,phase=0):
        # rows: optional pole, centres and two radii, pole. Project minor axis onto moving frame
        self.chart(name,*sizes)
        C=np.array([r[:3] for r in rows])
        if start is not None:C=np.vstack([self.P(start).mean(0),C])
        T=np.cumsum([0]+[np.linalg.norm(q-p) for p,q in zip(C,C[1:])]);T/=T[-1]
        rings=[start];a=np.array(ref,float)
        for i,p in enumerate(C[1:-1],1):
            tang=unit(unit(C[i+1]-p)+unit(p-C[i-1]))
            a=unit(a-tang*np.dot(tang,a));b=np.cross(tang,a)
            row=rows[i-int(start is not None)]
            r=row[3];s=row[4] if len(row)>4 else r
            ring=self.loop(p,r*a,s*b,n,w,phase)
            if i==1 and start is None:self.cap(ring,T[i],0,self.v(C[0],w))
            else:
                if i==1:start=self.align(start,ring);rings[0]=start
                self.between(rings[-1],ring,T[i-1],T[i])
            rings.append(ring)
        self.cap(rings[-1],T[-2],1,self.v(C[-1],w))
        return rings
    def align(self,a,b):
        q=self.P(b);p=self.P(a)
        # maintain continuity as the topology changes
        def error(x):
            return sum(np.linalg.norm(self.pts[x[round(j*len(a)/len(b))%len(a)]]-v) for j,v in enumerate(q))
        return min([x[i:]+x[:i] for x in (a,a[::-1]) for i in range(len(a))],key=error)

def carapace(c):
    c.chart('face',286,202)
    rows=[(-1.231,.153,.636,.141),(-1.16,.313,.637,.24),(-1.043,.436,.64,.299),(-.888,.478,.633,.312),(-.735,.462,.602,.293),(-.596,.435,.56,.274),(-.462,.43,.52,.261),(-.31,.43,.487,.265),(-.12,.418,.475,.273),(.061,.424,.484,.275),(.24,.427,.494,.266),(.449,.392,.509,.25),(.606,.318,.531,.222),(.74,.207,.535,.162)]
    bands=[];n=16
    for j,(y,rx,z,rz) in enumerate(rows):
        ring=[]
        for i in range(n):
            a=(i-8)*2*pi/n
            x=rx*sin(a);h=z+rz*cos(a)
            if j<5:
                x*=1-.075*cos(a);h+=.016*cos(a*4)
            if j>=4 and cos(a)>0:h+=min(1,(y+.77)/.55)*cos(a)**.86*.23
            if j>=5:h-=.019*max(0,-cos(a))
            if 5<=j<=12 and cos(a)>.12:
                t=np.interp(j,[5,6,7,9,11,12],[.16,.71,1,1,.92,.35])
                x*=1+.573*t*(.86+.34*cos(a))
                h+=.081*t
            t=np.clip((y+1.07)/1.59,0,1)
            wt=mix('body','core',t)
            if j<=4 and cos(a)>.4:wt='body'
            ring.append(c.v((x,y,h),wt))
        bands.append(ring)
    params=[.067,.151,.239,.314,.392,.463,.52,.577,.637,.699,.755,.821,.88,.945]
    c.chart('muzzle',171,142)
    def planar(v):
        x,y,z=c.pts[v];return [.5+x/.65,(z-.399)/.569]
    nose=c.v((0,-1.255,.641),'body')
    for i in range(16):
        tri=[bands[0][i-1],bands[0][i],nose]
        quad=[bands[0][i-1],bands[0][i],bands[1][i],bands[1][i-1]]
        for ids in (tri,quad):c.f(ids,list(map(planar,ids)))
    c.key='face'
    c.cap(bands[-1],params[-1],1,c.v((0,.815,.537),'core'))
    skip=defaultdict(set)
    def socket(j,i,width=2,height=2):
        for k in range(j,j+height):skip[k].update(l%n for l in range(i,i+width))
        return [bands[j][l%n] for l in range(i,i+width)]+[bands[k][(i+width)%n] for k in range(j,j+height)]+[bands[j+height][l%n] for l in range(i+width,i,-1)]+[bands[k][i%n] for k in range(j+height,j,-1)]
    for sign in (-1,1):
        sockets=[]
        for k in range(3):
            sockets.append(socket(5+k*2,12 if sign==1 else 2,2,2))
        arm=socket(3,11 if sign==1 else 3,2,2)
        eye=socket(2,8 if sign==1 else 6)
        feel=socket(1,10 if sign==1 else 5,1,1)
        for k,r in enumerate(sockets):leg(c,k,sign,r)
        hand(c,sign,arm);gaze(c,sign,eye,feel)
    c.key='face'
    for j in range(1,len(bands)-1):c.between(bands[j],bands[j+1],params[j],params[j+1],skip[j])
    for face in c.faces:
        if face[0]=="face" and face[2][:,1].max()<=.239 and face[2][:,0].min()>=.375 and face[2][:,0].max()<=.625:
            face[0]="muzzle";face[2]=np.array(list(map(planar,face[1])))
        if face[0]=='face':face[2][:,1]=(face[2][:,1]-.151)/.849
        if face[0].startswith('eye'):
            face[3]=int(c.P(face[1]).mean(0)[1]<-1.008 and c.P(face[1]).mean(0)[2]>.986)

def leg(c,k,s,root):
    side='R' if s>0 else 'L'
    group='leg'+side+str(k)
    c.chart(group,105,156)
    R=[-.345,-.024,.319][k];splay=[-.245,.17,.812][k];f=[1.02,1.06,1.06][k]
    # centreline in the leg plane, radial fan, oval knee scales
    rows=[(.504,.464,.111,.099,.05,.13),(.644,.492,.124,.125,.27,.205),(.738,.528,.098,.105,.12,.298),(.841,.534,.147,.131,-.259,.4),(.929,.459,.148,.129,-.652,.534),(.957,.358,.113,.104,-1.143,.63),(.984,.284,.125,.112,-1.42,.719),(1.004,.144,.086,.078,-1.57,.87),(1.00,.048,.05,.042,-1.74,.956)]
    prev=root;t=0
    for j,(x,z,d,r,a,u) in enumerate(rows):
        d*=f*.94;r*=f*(.88 if k!=1 and j in (3,4,5) else 1)
        ft=[.726,.99,.742][k]
        y=R+(x-.41)*splay
        z-=.075*max(0,1-abs(x-.645)/.29)
        x=.453+(x-.453)*ft
        wt=wsum(mix('body','core',[.645,.437,.216][k]),group,[.38,.84,1][min(2,j)])
        ring=c.loop((x*s,y,z),(s*-sin(a)*r,-sin(a)*r*splay,r*cos(a)),(s*-splay*d*.52,d,0),6,wt)
        if not j:prev=c.align(root,ring)
        c.between(prev,ring,t,u)
        prev=ring;t=u
    c.cap(prev,t,1,c.v(((.453+.522*ft)*s,R+splay*.565,0),group))

def hand(c,s,root):
    side='R' if s>0 else 'L'
    arm='arm'+side;claw='claw'+side;jaw='jaw'+side
    f=1 if s>0 else .619
    c.chart(arm,118,103)
    rows=[(.529,-.777,.625,.098,.118,.53,.15),(.637,-.828,.61,.104,.139,.34,.302),(.687,-.9,.617,.099,.14,-.36,.476),(.691,-.986,.63,.095,.124,-1.83,.655),(.663,-1.067,.647,.087,.104,-2.05,.812),(.644,-1.145,.66,.135*f+.018,.135*f+.018,-1.78,1)]
    prev=root;t=0
    for j,(x,y,z,r,rz,a,u) in enumerate(rows):
        a=[-.26,-.61,-1.14,-1.74,-1.87,-1.77][j]
        w=wsum('body',arm,[.57,.94,1][min(j,2)])
        if j>=4:w=mix(arm,claw,[.21,.71][j-4])
        h=c.loop([x*s,y,z],[-s*sin(a)*r,cos(a)*r,0],[0,0,rz],8,w)
        if j==0:prev=c.align(root,h)
        c.between(prev,h,t,u);prev=h;t=u
    c.chart(claw,*([189,114] if s>0 else [133,87]))
    # cross sections in a plane tilted from the horizontal. Two fingers share the final web.
    def center(dx,d,h):
        t=max(0,(d-.38)/.645)
        x=.635+f*(dx*1.016+(-.074 if s>0 else -.153)*sin(3.72*d)+.08*t*t)
        return np.array([s*x,-1.145-f*d,.654+(h-.126*t**1.45-.101*d)*f])
    tilt=.68
    def hoop(x,d,z,r,rz,w,n=12,ofs=-3):
        return c.loop(center(x,d,z),np.array([s*cos(tilt),0,sin(tilt)])*f*r*1.075,np.array([-s*sin(tilt),-.64*max(0,(d-.49)/.535),cos(tilt)])*f*rz*1.18,n,w,ofs)
    for j,(x,d,z,r,rz,u) in enumerate([(.012,.09,-.02,.237,.192,.21),(.051,.234,-.033,.328,.258,.525),(.053,.396,-.051,.367,.327,.814),(.054,.493,-.065,.35,.292,1)]):
        h=hoop(x,d,z,r,rz,claw)
        if j==0:prev=c.align(prev,h);t=0
        if j>=2:
            for i,v in enumerate(h):
                c.W[v]=mix(claw,jaw,[0,.13,.43,.67][j]*min(1,max(0,.28+sin(i*pi/6))))
        c.between(prev,h,t,u);prev=h;t=u
    # web uses a curved saddle recessed into the palm
    m=c.v(center(.053,.448,-.074),mix(claw,jaw,.34))
    for d in (1,-1):
        name=('thumb' if d==1 else 'hook')+side
        c.chart(name,*([119,97] if s>0 else [82,67]))
        prev=[h[i*d] for i in range(7)]+[m]
        t=0
        if d==1:
            rows=[(.242,.583,.054,.179,.202),(.325,.704,.096,.148,.174),(.35,.818,.073,.113,.121),(.344,.898,-.009,.072,.081),(.31,.935,-.073,.039,.045)]
            end=(.274,.968,-.103)
        else:
            rows=[(-.188,.584,-.177,.183,.211),(-.187,.728,-.261,.164,.165),(-.113,.85,-.311,.133,.129),(.016,.949,-.336,.102,.092),(.137,.999,-.316,.067,.058)]
            end=(.21,1.014,-.277)
        for k,(x,l,z,r,b) in enumerate(rows):
            wt=(mix(claw,jaw,[.79,.98,1,1,1][k]) if d==1 else mix(claw,jaw,[.091,0,0,0,0][k]))
            h2=hoop(x,l,z,r,b,wt,8,-2)
            if k==0:prev=c.align(prev,h2)
            u=[.211,.453,.676,.833,.941][k]
            c.between(prev,h2,t,u);t=u;prev=h2
        c.cap(prev,t,1,c.v(center(*end),jaw if d==1 else claw))

def gaze(c,s,root,feel):
    side='R' if s>0 else 'L'
    c.chart('eye'+side,182,143)
    prev=root;t=0
    # stalk widening into a continuous hood 
    for j,(x,y,z,rx,ry,n,u) in enumerate([
        (.183,-.93,.942,.099,.097,8,.108),(.198,-.97,1.007,.133,.119,10,.217),
        (.202,-.978,1.067,.163,.151,12,.387),(.203,-.978,1.139,.17,.163,12,.558),
        (.206,-.975,1.217,.152,.142,12,.747),(.21,-.97,1.27,.104,.094,10,.889)]):
        ring=c.loop((x*s,y,z),(0,ry,0),(rx,0,0),n,'body')
        if j==0:prev=c.align(root,ring)
        c.between(prev,ring,t,u,mat=int(j>=2));t=u;prev=ring
    c.cap(prev,t,1,c.v((s*.21,-.97,1.307),'body'))
    c.tube('brow'+side,(59,94),[(s*x,y,z,*r) for x,y,z,*r in [
        (.028,-1.106,1.279),(.061,-1.115,1.245,.046,.052),(.128,-1.109,1.258,.063,.068),
        (.21,-1.079,1.294,.062,.072),(.301,-1.055,1.321,.053,.061),(.374,-1.03,1.294,.04,.044),(.404,-1.025,1.234)]],'body',6)
    c.tube('feel'+side,(30,106),[(s*x,y,z,*r) for x,y,z,*r in [
        (.284,-1.161,.831,.056),(.291,-1.198,.839,.039),(.341,-1.203,.863,.034),(.433,-1.182,.942,.031),
        (.529,-1.155,1.015,.029),(.607,-1.108,1.028,.028),(.652,-1.08,.987,.027),(.642,-1.066,.935,.025),(.602,-1.054,.923)]],'body',5,start=feel)

def house(c):
    # One hollow pressing with returned front and rear lip and an open belly
    arc=[(.705,.639),(.718,.675),(.708,.861),(.704,1.236),(.676,1.436),(.575,1.618),(.415,1.759),(.221,1.84),(0,1.865)]
    arc=arc+[(-x,z) for x,z in arc[-2::-1]]
    profiles=[(-.407,.029),(-.475,.025),(-.497,0),(-.497,-.057),(-.46,-.087),(.995,-.094),(1.048,-.126)]
    def section(y,k,divot=0):
        rr=[]
        for j,(x,z) in enumerate(arc):
            dx=x/.704 if z>1.24 else np.sign(x)
            dz=max(0,(z-1.24)/.634)
            hood=np.clip((-y-.26)/.118,0,1)
            reach=np.interp(z,[.58,.86,1.25,1.54,1.865],[.382,.377,.27,.132,.031])
            v=(x+dx*k,y-hood*reach,z+dz*k+hood*max(.828-z,0)*.728)
            if divot and j in (3,6,7,11,14):
                v=(v[0]-.021*dx,v[1]+.04,v[2]-.018*dz)
            rr.append(c.v(v,'box'))
        return rr
    # Traverse the crown from one sill to the other; bottom edges are bridged separately.
    series=[(1.146,-.035),(1.122,.023),(1.019,.024),(.982,0),(.31,.009),(-.378,0)]+profiles
    rings=[section(y,k,j==4) for j,(y,k) in enumerate(series)]
    def spread(k,size,lo,hi,t):
        c.chart(k,*size)
        for j in range(lo,hi):
            a,b=rings[j:j+2]
            u,v=t[j-lo:j-lo+2]
            for i in range(16):
                d=i/16;e=(i+1)/16
                c.f([a[i],a[i+1],b[i+1],b[i]],[(d,u),(e,u),(e,v),(d,v)])
    spread('iron',(538,248),0,6,[0,.046,.126,.155,.545,.962,1])
    spread('rim',(395,45),6,10,[0,.24,.44,.743,1])
    spread('inside',(285,108),10,12,[0,.937,1])
    def end(j,key,size):
        c.chart(key,*size)
        r=rings[j];y=series[j][0]
        tail=[c.v((s*.576,y,.557),'box') for s in (-1,1)]
        loop=r+tail
        center=c.v((0,y,1.19),'box')
        def uv(i):
            x,_,z=c.pts[i];return (.5+x/.1e1/1.43,(z-.55)/1.32)
        for i,a in enumerate(loop):
            b=loop[(i+1)%len(loop)]
            c.f([center,a,b],[uv(center),uv(a),uv(b)])
        return tail
    tail=end(0,'back',(237,216));tm=end(-1,'inback',(99,85))
    # bottom faces of the returned sheet
    for e in (0,-1):
        c.chart('sill'+str(e),177,30)
        r=[a[e] for a in rings]
        # outside and inside of rolled lip
        uv=[(1,.61),(.981,.21),(.921,.17),(.897,.29),(.499,.24),(.082,.29),(.062,.14),(.018,.16),(0,.31),(0,.65),(.019,.84),(.907,.87),(.94,1)]
        for a,b,d,e2 in [(1,2,11,12),(2,3,11,None),(3,4,11,None),(4,5,10,11),(5,6,10,None),(6,7,10,None),(7,8,9,10),(0,1,12,None)]:
            ii=[a,b,d]+([] if e2 is None else [e2])
            c.f([r[i] for i in ii],[uv[i] for i in ii])
    c.chart('sillback',135,16)
    for i,(a,b,d,e) in enumerate(zip([rings[0][-1],*tail],[*tail,rings[0][0]],[rings[-1][-1],*tm],[*tm,rings[-1][0]])):
        t=[0,.113,.887,1]
        c.f([a,b,e,d],[(t[i],0),(t[i+1],0),(t[i+1],1),(t[i],1)])
    # Long curling fronds: flattened irregular cross sections
    for j,rows in enumerate([
        [(-.02,.13,1.845),(-.094,.16,1.893,.046,.061),(-.204,.153,1.955,.051,.107),(-.347,.175,2.017,.047,.095),(-.475,.16,1.999,.04,.084),(-.557,.128,1.918,.032,.056),(-.65,.096,1.893,.021,.035),(-.715,.07,1.964)],
        [(-.024,.176,1.818),(-.005,.156,1.898,.067,.063),(.088,.163,2.003,.055,.118),(.113,.13,2.084,.053,.138),(.05,.094,2.148,.037,.099),(-.057,.047,2.153,.032,.066),(-.155,.024,2.072)],
        [(.042,.219,1.847),(.102,.205,1.886,.048,.044),(.212,.178,1.916,.04,.086),(.327,.183,1.932,.04,.081),(.419,.225,1.998,.03,.056),(.427,.235,2.071)]
        ]):
        c.tube('kelp'+str(j),(60,112),rows,'box',6,(0,0,1) if j!=1 else (1,0,0))
    # Creeping brambles with thorn buds
    vines=[
        [(-.075,.17,1.835),(-.18,.065,1.871,.055),(-.365,-.015,1.838,.049),(-.566,-.05,1.7,.045),(-.71,.04,1.483,.044),(-.749,.233,1.318,.041),(-.763,.556,1.194,.035),(-.743,.727,1.222,.028),(-.675,.815,1.296)],
        [(.043,.147,1.83),(.227,.304,1.858,.045),(.43,.487,1.772,.043),(.624,.545,1.62,.05),(.73,.597,1.418,.045),(.756,.772,1.208,.041),(.773,1.017,1.141,.044),(.721,1.164,1.092,.051),(.55,1.183,1.046,.052),(.352,1.186,.915,.05),(.273,1.187,.726,.042),(.298,1.137,.621,.031),(.36,1.092,.62)]]
    for j,v in enumerate(vines):c.tube('vine'+str(j),(41,242),v,'box',5,(0,1,0))
    for j,(p,d) in enumerate([((-.363,-.03,1.846),(-.019,-.084,.093)),((-.745,.228,1.319),(-.126,.062,-.036)),((.63,.555,1.63),(.049,.038,.12)),((.757,.768,1.206),(.107,.053,-.055)),((.547,1.179,1.049),(-.02,.06,.123)),((.288,1.17,.758),(-.108,.052,.058))]):
        thorn(c,j,p,d,'box')
    for j,(p,d,ref) in enumerate([((-.731,.526,1.207),(-.067,.076,-.214),(1,0,0)),((-.75,.563,1.191),(-.087,.202,-.057),(1,0,0)),((.424,1.159,.964),(.133,.081,-.156),(0,1,0)),((.451,1.178,.974),(.192,.074,-.01),(0,1,0)),((.749,.776,1.208),(.109,-.145,.178),(1,0,0))]):
        leaf(c,j,p,d,ref,'box')
    for j,(p,n,r) in enumerate([((.702,.769,.91),(1,0,.4),.117),((.709,.59,.86),(1,-.12,.14),.075),((-.709,.786,.953),(-1,.15,.55),.122),((-.709,.612,.868),(-1,0,.14),.074),((-.47,1.14,.868),(-.1,1,.4),.098)]):
        barnacle(c,j,p,n,r)

def barnacle(c,j,p,n,r):
    c.chart('lime'+str(j),61,44)
    n=unit(np.array(n));p=np.array(p)
    a=unit(np.cross(n,[0,0,1]));b=np.cross(a,n)
    prev=None
    for u,v,t in [(-.28,1.,0),(.61,.841,.47),(.91,.612,.676),(.866,.395,.82)]:
        rr=c.loop(p+n*u*r,a*v*r,b*v*r,6,'box')
        if prev:c.between(prev,rr,old,t)
        prev=rr;old=t
    c.cap(prev,t,1,c.v(p+n*.49*r,'box'))
def thorn(c,j,p,d,bn):
    # Raise each honey thorn from an inset patch of the bramble itself.
    p=np.array(p);d=np.array(d);goal=p+d
    def score(f):
        pts=c.P(f[1]);mid=pts.mean(0)
        normal=unit(np.cross(pts[1]-pts[0],pts[2]-pts[0]))
        return np.linalg.norm(mid-p-.31*d)+.088*(1-abs(normal.dot(unit(d))))+.025*max(0,len(pts)-3)
    src=min((q for q in c.faces if q[0].startswith(('vine','thornvine'))),key=score)
    key,ids,uv,mat=src
    c.faces.pop(next(i for i,q in enumerate(c.faces) if q is src))
    c.key=key
    mid=c.P(ids).mean(0);um=uv.mean(0)
    inner=[c.v(mid+.57*(c.pts[a]-mid)+.055*d,bn) for a in ids]
    it=um+.57*(uv-um)
    for i in range(3):
        c.f([ids[i-1],ids[i],inner[i],inner[i-1]],[uv[i-1],uv[i],it[i],it[i-1]])
    c.chart('thorn'+str(j),22,24)
    c.cap(inner,0,1,c.v(goal,bn))
def leaf(c,j,p,d,ref,bn):
    p=np.array(p);d=np.array(d)
    c.tube('leaf'+str(j),(42,53),[p,(*list(p+.295*d),.031,.062),(*list(p+.622*d),.029,.071),p+d],bn,4,ref)

def door(c):
    # The lip, panel, raised letter-slot frame, cut throat and inner flanging are concentric
    outline=[(-.642,.523),(-.623,.449),(-.528,.421),(0,.404),(.528,.421),(.623,.449),(.642,.523),(.642,1.19),(.597,1.411),(.47,1.614),(.253,1.75),(0,1.795),(-.253,1.75),(-.47,1.614),(-.597,1.411),(-.642,1.19)]
    cut=[(-.389,1.128),(-.372,1.096),(-.316,1.09),(0,1.09),(.316,1.09),(.372,1.096),(.389,1.128),(.389,1.183),(.389,1.232),(.356,1.272),(.189,1.283),(0,1.287),(-.189,1.283),(-.356,1.272),(-.389,1.232),(-.389,1.183)]
    def loop(profile,k,y):
        return [c.v((x*k,y+.039*(z-1.2)+.031*x*x,1.18+k*(z-1.18)),'lid') for x,z in profile]
    inner=loop(outline,.974,-.546)
    outer=loop(outline,1,-.57)
    bevel=loop(outline,.984,-.636)
    panel=loop(outline,.914,-.654)
    slot=loop(cut,1.118,-.674)
    bronze=loop(cut,1.035,-.724)
    hole=loop(cut,.844,-.718)
    inside=loop(cut,.87,-.556)
    def plate(key,size,rr):
        c.chart(key,*size)
        def uv(q):
            x,y,z=c.pts[q];return [x/1.31+.5,(z-.38)/1.44]
        for a,b in zip(rr,rr[1:]):
            for i in range(len(a)):
                ids=[a[i-1],a[i],b[i],b[i-1]]
                c.f(ids,[uv(q) for q in ids])
    plate('door',(258,277),[outer,bevel,panel,slot,bronze,hole])
    plate('lining',(161,161),[inner,inside])
    c.chart('return',271,19);c.between(inner,outer,0,1)
    c.chart('throat',156,22);c.between(hole,inside,0,1)
    # lock with rounded shoulders, lower ogee and keyhole painted into the brass
    def relief(key,size,profile,origin,turn,width,depth):
        x0,y0,z0=origin
        def vert(x,z,v):
            return c.v((x0+x*cos(turn)-z*sin(turn),y0+v+.038*z,z0+x*sin(turn)+z*cos(turn)),'lid')
        c.chart(key,*size)
        prev=None
        def tex(q):
            x,y,z=c.pts[q];return [.5+(x-x0)/width,.5+(z-z0)/width]
        for k,v in [(1,0),(.804,-depth)]:
            ring=[vert(x*k,z*k,v) for x,z in profile]
            if prev:
                for i in range(len(ring)):
                    ids=[prev[i-1],prev[i],ring[i],ring[i-1]]
                    c.f(ids,list(map(tex,ids)))
            prev=ring
        point=vert(0,0,-depth-.017)
        for i in range(len(ring)):
            ids=[ring[i-1],ring[i],point];c.f(ids,list(map(tex,ids)))
    relief('lock',(76,76),[(-.131,.081),(-.092,.127),(.093,.127),(.128,.081),(.115,-.075),(.068,-.121),(0,-.14),(-.068,-.121),(-.115,-.075)],(0,-.664,.644),-.061,.292,.088)
    # two branches twine through the shackle
    paths=[[(.064,-.676,.81),(.013,-.747,.837,.049),(-.14,-.764,.823,.053),(-.316,-.726,.868,.051),(-.498,-.736,1.033,.056),(-.568,-.716,1.215,.046),(-.48,-.68,1.389,.041),(-.328,-.65,1.429,.036),(-.23,-.604,1.39)],
           [(.032,-.691,.786),(.142,-.727,.758,.042),(.221,-.724,.647,.036),(.363,-.708,.571,.038),(.536,-.721,.581,.033),(.644,-.683,.665,.028),(.601,-.573,.793)]]
    for j,r in enumerate(paths):c.tube('thornvine'+str(j),(45,172 if not j else 104),r,'lid',5,(0,1,0))
    for j,(p,v) in enumerate([((-.146,-.773,.83),(-.059,-.084,.122)),((-.561,-.718,1.23),(-.121,-.033,.062)),((.212,-.723,.645),(-.028,-.062,-.113)),((.472,-.701,.576),(.079,-.055,-.089))]):thorn(c,10+j,p,v,'lid')
    for j,(p,d) in enumerate([((-.345,-.712,.879),(-.192,-.023,-.133)),((-.345,-.72,.878),(-.239,-.022,.011)),((.354,-.713,.587),(.171,-.039,.091))]):leaf(c,10+j,p,d,(0,1,0),'lid')
    relief('letter',(111,109),[(-.206,-.106),(-.192,-.127),(.196,-.127),(.207,-.109),(.207,.115),(.191,.127),(-.19,.127),(-.206,.109)],(-.285,-.694,1.465),.284,.487,.041)

def trim(c):
    """Remove buried faces at attachment points. Keep swept shells intact."""
    from mathutils.bvhtree import BVHTree
    # Test against other solids only when the two move in lockstep.
    support={'vine':('iron','rim','inside','sill','back','inback'),'kelp':('iron','rim','inside','sill','back','inback'),
             'thornvine':('door','lining','return','throat'),'leaf':('vine','thornvine'),'brow':('eye',)}
    trees={}
    def hidden(f):
        label,ids,u,mat=f
        part=next((s for s in support if label.startswith(s)),None)
        if part is None:return False
        if part not in trees:
            groups=defaultdict(list)
            for k,ind,uv,m in c.faces:
                if k.startswith(support[part]):
                    groups[k if part=='leaf' else 'support'].append(ind)
                if part=='leaf' and k.startswith('thorn') and not k.startswith('thornvine'):
                    vine=('vine' if c.name=='crab' else 'thornvine')+str(int(k[5:])> (1 if c.name=='crab' else 11) and 1 or 0)
                    groups[vine].append(ind)
            trees[part]=[BVHTree.FromPolygons(c.pts,faces,all_triangles=True) for faces in groups.values()]
        def inside(p,tree):
            count=0
            for direction in [(1,.13,.22),(-.71,.48,.49),(.06,-.73,.69)]:
                o=Vector(p);v=Vector(direction);n=0
                while n<10:
                    pos,_,_,_=tree.ray_cast(o,v,4)
                    if pos is None:break
                    o=pos+.0001*v;n+=1
                count+=n%2
            return count==3
        pts=c.P(ids)
        return any(all(inside(p,t) for p in [*pts,pts.mean(0)]) for t in trees[part])
    reject=[i for i,f in enumerate(c.faces) if hidden(f)]
    print('removed',Counter(c.faces[i][0] for i in reject))
    for i in reversed(reject):c.faces.pop(i)

def bow(c):
    # Arch the iron across the width and rake it towards the ground.
    # The rolled edges come back towards the jambs, the middle clears the eyestalks.
    from mathutils.bvhtree import BVHTree
    static={'door','lining','return','throat'}
    fixed={i for k,indices,uv,m in c.faces if k in static for i in indices}
    mount={i for k,indices,uv,m in c.faces if k in ('letter','lock') for i in indices}
    def surface():
        t=BVHTree.FromPolygons(c.pts,[ids for k,ids,u,m in c.faces if k=='door'],all_triangles=True)
        def project(pt):
            x,y,z=pt
            point=t.ray_cast(Vector((x,-1.84,z)),Vector((0,1,0)))[0]
            return point[1] if point else None
        return [project(p) for p in c.pts]
    old=surface();restpoints=np.array(c.pts).copy()
    for i,p in enumerate(c.pts):
        x,y,z=p
        pull=np.interp(z,[.4,.6,.88,1.08,1.34,1.63,1.8],[.445,.408,.359,.332,.203,.065,.028])
        p[1]-=pull*(1-.059*(x/.635)**4)
        if z>1.6:p[1]+=.028*(z-1.60)/.2
        if z<.82 and abs(x)>.44:p[1]+=.02
    # Socket the open rims of the cast lock and the envelope into the curved enamel.
    shifted=surface()
    for i,p in enumerate(c.pts):
        if i not in fixed and old[i]!=None and shifted[i]!=None:
            if i in mount:
                rest=(.644 if abs(p[2]-.644)<.24 else 1.465)
                y0=-.664 if rest<1 else -.694
                base=p[1]+np.interp(p[2],[.4,.6,.88,1.08,1.34,1.63,1.8],[.445,.408,.359,.332,.203,.065,.028])*(1-.059*(p[0]/.635)**4)-y0-.038*(p[2]-rest)
                p[1]=shifted[i]+(.016 if base>-.013 else base)
            else:
                p[1]=.12*p[1]+.88*(shifted[i]+restpoints[i,1]-old[i])

def tuck(c):
    # A flatter plane at the top of each palm, under the lever of the door.
    for p in c.pts:
        x,y,z=p
        if y<-1.18 and abs(x)>.21:
            p[2]-=.065*np.clip((-y-1.18)/.27,0,1)*np.clip((z-.31)/.55,0,1)*np.clip((abs(x)-.22)/.12,0,1)
    for i,p in enumerate(c.pts):
        x,y,z=p
        # Sweep the lower finger upward at the tip
        if 'clawR' in c.W[i] or 'jawR' in c.W[i]:
            p[2]+=(.121+.071*(c.W[i].get("jawR",0)))*np.clip((-y-1.51)/.665,0,1)**1.7
        if 'clawL' in c.W[i] or 'jawL' in c.W[i]:
            p[2]+=.073*np.clip((-y-1.38)/.454,0,1)**1.65
