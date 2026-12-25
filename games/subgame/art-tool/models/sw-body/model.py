import os
import bpy,bmesh
from rig import *
from math import pi
class Skin:
    def __init__(self):
        self.V=[]; self.W=[]; self.F=[]; self.seam=set(); self.col=[]; self.region=[]
    def add(self,p,w,c=0):
        self.V.append(p);self.W.append({a:b for a,b in w.items() if b>1e-6})
        self.col.append(c)
        return len(self.V)-1
    def face(self,*a):
        self.F.append(a)
    def mark(self,*loop):
        for a,b in zip(loop,loop[1:]):self.seam.add(tuple(sorted((a,b))))
    def band(self,a,b,seams=(),skip=()):
        for i in range(len(b)):
            j=(i+1)%len(b)
            if i not in skip:self.face(a[i],a[j],b[j],b[i])
            if i in seams:self.mark(a[i],b[i])
def weights(a,b,r):
    return {a:1-r,b:r}
def build():
    m=Skin()
    T=[]
    # transverse sections, width, front/back depths and anatomical landmarks in millimetres
    for i,(z,w,front,rear) in enumerate([
    (888,169,110,117),(945,177,106,129),(991,171,105,119),(1041,154,104,101),(1096,140,103,88),(1148,144,105,90),(1201,156,113,97),(1260,171,117,108),(1318,181,121,114),(1361,186,126,115),(1414,184,115,104),(1460,179,92,86),(1496,149,67,72),(1515,91,54,64),(1534,61,54,63),(1562,56,52,57),(1580,57,69,64),(1593,64,105,70),(1621,76,113,83),(1653,81,118,91),(1684,84,119,96),(1702,84,112,99),(1726,85,108,97),(1755,78,93,86),(1781,60,68,66),(1795,40,41,41)]):
        a=[]
        for j in range(24):
            t=j*pi/12;d=sin(t);u=cos(t)
            x=w*u;y=(front if d>0 else rear)*d;zz=z
            if i==0: zz-=22*abs(d)**6
            if 2<=i<=7:y+=3*abs(d)**5
            if 8<=i<=10 and d>0:y+=8*sin(2*t)**2-5*d**16
            if i==12:zz-=18*abs(u)**4
            if i==13:zz+=5*abs(d)
            if 16<=i<=22:
                if i==16:zz-=20*max(0,d)**6
                if i==17:zz-=23*max(0,d)**4
                if d>0:
                    y+=3*sin(2*t)**2
                    if i in (19,20,21):y+=[5,9,-4][i-19]*d**40-5*sin(2*t)**2
                    x*=1+.09*d**2
            if i in (8,9):x*=1-([.074,.134][i-8])*abs(u)**4
            p=v(x,y,zz)*.001
            if i<=5: wt=weights('hips','spine',smooth((z-1015)/163))
            elif i<=12:wt=weights('spine','chest',smooth((z-1200)/144))
            elif i<=15:wt=weights('chest','neck',smooth((z-1490)/61))
            else:wt=weights('neck','head',smooth((z-1560)/39))
            tint=0
            if i in range(9,14):
                q=smooth((abs(x)-53)/132)*[.17,.47,.76,.91,.49][i-9]
                wt=weights('chest','shoulder'+('R' if x>0 else 'L'),q)
                tint=np.sign(x)*q*.36
            a.append(m.add(p,wt,tint))
        if i:T0=T[-1];m.band(T0,a,[0,12] if i not in [10,11,12] else [],[22,23,0,1,10,11,12,13] if i in [10,11,12] else [])
        T.append(a)
    m.face(*T[-1])
    bridge=[T[0][6]]+[m.add(v(0,y,z),{'hips':1}) for y,z in [(.049,.844),(0,.835),(-.053,.846)]]+[T[0][18]]
    m.mark(*bridge)
    for k,s in sides.items():
        idx=lambda j:j%24 if s>0 else (12-j)%24
        leg='leg'+k;shin='shin'+k;foot='foot'+k
        prev=[T[0][idx(i)] for i in range(-6,7)]+bridge[1:-1]
        m.mark(*prev,prev[0])
        for i,(z,x,y,w,d,b) in enumerate([
          (852,87,-1,85,103,110),(823,88,1,80,99,96),(777,91,5,79,99,88),(712,93,9,73,92,79),(647,92,10,64,80,66),(584,89,11,55,66,58),(549,87,13,54,62,54),(519,86,13,53,60,52),(488,86,9,50,52,48),(455,87,5,51,49,55),(412,89,1,56,47,68),(359,90,-6,57,48,69),(302,91,-9,50,47,58),(241,90,-10,39,42,46),(176,88,-10,32,38,35),(117,87,-6,32,39,35),(86,87,-1,36,49,49),(64,87,6,39,88,62),(48,87,32,45,142,94),(29,87,48,48,151,113),(10,87,48,47,155,111),(0,87,48,43,140,106)]):
            a=[]
            for j in range(16):
                t=(j-6)*pi/8
                u,l=cos(t),sin(t)
                xx=x+w*u; yy=y+(d if l>0 else b)*l; zz=z
                if i<4:
                    zz+=22*max(-l,0)**3*(4-i)/4+19*max(-u,0)**2*(4-i)/4
                    xx+=4*max(-u,0)**2
                if i>=17:
                    xx=x+w*u*(1+.19*l)+(-5*l if l>0 else 0)
                    if i in (18,19):zz-=max(0,l)**2*(11 if i==18 else 5)
                if i<4:wt=weights('hips',leg,[.47,.74,.95,1][i])
                elif i<13:wt=weights(leg,shin,smooth((580-z)/126))
                else:
                    wt=weights(shin,foot,smooth((148-z)/84))
                    if yy>=104:wt=weights(foot,'toe'+k,smooth((yy-104)/66))
                a.append(m.add(v(s*xx,yy,zz)*.001,wt,s*min(1,.47+i*.32)))
            m.band(prev,a,(2,10))
            prev=a
        m.face(*a)
        # join the 14-sided deltoid opening to corresponding arm loops
        prev=[T[9][idx(j)] for j in range(-2,3)]+[T[h][idx(2)] for h in (10,11)]+[T[12][idx(j)] for j in range(2,-3,-1)]+[T[h][idx(-2)] for h in (11,10)]
        m.mark(*prev,prev[0])
        opening=prev.copy()
        U='arm'+k;F='fore'+k;H='hand'+k
        A,E=bones[U][1:]; W=bones[F][2]
        down=v(-.642788*s,0,-.766044)
        for i,(d,above,below,w) in enumerate([(32,67,91,72),(67,72,78,69),(102,67,63,61),(149,56,56,56),(206,54,54,54),(256,46,44,49),(291,42,41,43),(315,42,42,40),(342,42,42,42),(383,48,47,49),(430,45,45,47),(482,37,37,40),(535,30,30,34),(571,27,27,32),(594,27,28,32),(617,32,35,40),(646,38,42,46),(675,39,41,46),(697,36,36,42),(713,26,26,36)]):
            a=[]
            ctr=A+(E-A)*d/315 if d<315 else E+(W-E)*(d-315)/267
            for j in range(14):
                t=(j-2)*pi/7
                u,l=cos(t),sin(t)
                p=ctr+.001*((below if u>0 else above)*u*down+l*w*Y)
                if i<2:
                    p+=v(-.017*s,0,.006)*(1-i*.55)
                    q=A+(E-A)*102/315+.001*((.063 if u>0 else .067)*1000*u*down+l*61*Y)
                    p=mix(p,mix(m.V[opening[j]],q,(i+1)/3),smooth((u+.37)/.89))
                    p+=.001*v(s*6*max(0,u),l*5,6*max(0,u))
                if i>=15:
                    p+=.007*max(0,l)*down
                    if i>=16:p+=.008*np.sign(l)*Y*abs(u*l)
                    if i in (15,16,17,18):
                        thumb=([.6,1,.91,.25][i-15])*max(0,-u)**2*max(0,l+.35)
                        p+=thumb*(.016*Y-.034*down)
                    if i==19:p+=.008*(1-l*l)*(W-E)/.267
                if d<145:
                    wt=weights('shoulder'+k,U,smooth((d+18+8*u)/121))
                elif d<460:wt=weights(U,F,smooth((d-260)/110))
                elif d<635:wt=weights(F,H,smooth((d-542)/77))
                else:wt=weights(H,'fingers'+k,smooth((d-635)/64)*.68)
                a.append(m.add(p,wt,s*min(1,.66+i*.14)))
            m.band(prev,a,(2,9))
            prev=a
        m.face(*prev)
    return m
def steel():
    m=Skin();G,Q=rest['gripR'];L,H,N=Q.T
    prev=None
    for i,(z,w,h) in enumerate([(-.15,.017,.016),(-.135,.023,.019),(-.12,.021,.017),(-.109,.013,.013),(.05,.014,.013),(.05,.099,.017),(.072,.099,.017),(.072,.028,.012),(.136,.025,.011),(.73,.018,.009),(.875,.013,.008),(.922,.005,.005)]):
        a=[]
        for j in range(8):
            t=pi*j/4
            x,y=cos(t),sin(t)
            if i in (5,6):x=np.clip(x*1.31,-1,1);y=np.clip(y*1.38,-1,1)
            elif i>=7 and abs(y)>.1 and abs(x)>.1:x*=1.12;y*=.79
            a.append(m.add(G+L*z+H*w*x+N*h*y,{'gripR':1},10+i))
        if not i:m.face(*a)
        else:
            m.band(prev,a,(0,4))
            if i in (1,5,6,7):m.mark(*prev,prev[0])
        prev=a
    m.face(*prev)
    return m
def mesh(s,name):
    me=bpy.data.meshes.new(name)
    me.from_pydata([(-x,-y,z) for x,y,z in s.V],[],s.F)
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    for n in bones:ob.vertex_groups.new(name=n)
    for j,w in enumerate(s.W):
        for n,r in w.items():ob.vertex_groups[n].add([j],r,'REPLACE')
    attr=me.attributes.new('tint','FLOAT','POINT')
    attr.data.foreach_set('value',np.array(s.col,dtype='f'))
    bm=bmesh.new();bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    for e in bm.edges:
        e.seam=tuple(sorted([v.index for v in e.verts])) in s.seam
    for p in bm.faces:
        if len(p.verts)>5:
            for e in p.edges:e.seam=True
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print(name,len(bm.verts),'nonmanifold',sum(not e.is_manifold for e in bm.edges))
    if name=='body':
        for it in range(2):
            changes=[]
            for a in bm.verts:
                x,y,z=a.co
                if .843<z<1.019 or 1.325<z<1.54:
                    q=sum((e.other_vert(a).co for e in a.link_edges),a.co*0)/len(a.link_edges)
                    changes.append((a,a.co.lerp(q,.36)))
            for a,p in changes:a.co=p
        for a in bm.verts:
            x,y,z=a.co
            if z>1.79:a.co.z+=.005
            if z>1.55 and abs(x)<.11:a.co.y+=.009
            if .823<z<.869 and abs(x)>.004 and abs(x)<.035:
                a.co.x+=np.sign(x)*.006
        # diffuse influence only through adjacent surface edges
        layer=bm.verts.layers.deform.active
        for it in range(4):
            changes=[]
            for a in bm.verts:
                x,y,z=a.co
                if not (.80<z<1.006 and abs(x)<.21 or 1.315<z<1.53 or abs(x)>.52 and z<1.16):continue
                q={}
                for p,factor in [(a,.48)]+[(e.other_vert(a),.52/len(a.link_edges)) for e in a.link_edges]:
                    for n,b in p[layer].items():q[n]=q.get(n,0)+factor*b
                best=sorted(q.items(),key=lambda kv:-kv[1])[:4]
                changes.append((a,best))
            for a,pairs in changes:
                a[layer].clear();total=sum(w for n,w in pairs)
                for n,w in pairs:a[layer][n]=w/total
    bm.to_mesh(me);bm.free()
    me.uv_layers.new()
    return ob
def unwrap(objects):
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.002)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0055,shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.to_mesh(ob.data);bm.free();ob.data.update()
def info(ob):
    me=ob.data
    P=np.array([p.co[:] for p in me.vertices])*[-1,-1,1]
    N=np.array([p.normal[:] for p in me.vertices])*[-1,-1,1]
    W=np.zeros((len(P),len(bones)))
    for p in me.vertices:
        for g in p.groups:W[p.index,g.group]=g.weight
    A=np.array([a.value for a in me.attributes['tint'].data])
    F=np.array([p.vertices[:] for p in me.polygons])
    UV=np.array([u.uv[:] for u in me.uv_layers[0].data]).reshape(-1,3,2)
    return P,N,W,A,F,UV
def bake(objs):
    size=1024; canvas=np.zeros((size,size,3));mask=np.zeros((size,size),bool)
    for ob in objs:
        P,N,W,A,F,UV=info(ob)
        print(ob.name,'triangles',len(F),'bounds',P.min(0),P.max(0))
        # Sample analytic ambient and directional gradients in atlas space
        for tri,uv in zip(F,UV):
            a,b,c=uv*size-.5
            T=np.array([a-c,b-c]).T
            if abs(np.linalg.det(T))<1e-9:continue
            lo,hi=np.ceil(np.min([a,b,c],0)).astype(int),np.floor(np.max([a,b,c],0)).astype(int)
            jj,ii=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
            ab=np.linalg.inv(T)@(np.stack([ii,jj])-c[:,None])
            w=np.array([*ab,1-ab.sum(0)])
            ok=(w>=-1e-6).all(0)
            w=w[:,ok].T; ii=ii[ok];jj=jj[ok]
            if not len(w):continue
            n=w@N[tri];n/=np.maximum(1e-7,np.linalg.norm(n,axis=1)[:,None])
            x,y,z=(w@P[tri]).T
            t=w@A[tri]
            if ob.name=='body':
                col=v(188,180,166)+np.maximum(t,0)[:,None]*v(12,-26,-32)+np.maximum(-t,0)[:,None]*v(-51,-16,24)
                l=n@unit(v(-.45,.36,.86))
                value= .886+.228*l+.114*np.abs(n[:,1])+.089*np.maximum(0,l)**4+.036*n[:,2]
                value-=.16*np.exp(-((z-1.542)/.046)**2)
                value-=.10*np.exp(-((z-.877)/.08)**2-(x/.12)**2)
                value-=.10*np.exp(-((z-1.337)/.097)**2-((abs(x)-.181)/.052)**2)
                value-=.12*np.exp(-((z-.012)/.034)**2)
                value*=1-.64*np.clip((.010-abs(x))/.004,0,1)*np.clip((z-.987)*55,0,1)*np.clip((1.51-z)*55,0,1)
                color=col*value[:,None]+np.minimum(l,0)[:,None]*v(10,4,-5)
            else:
                tint=A[tri].mean()
                if tint>=17:
                    col=v(143,173,188)
                    n=np.cross(P[tri[1]]-P[tri[0]],P[tri[2]]-P[tri[0]])
                    val=.93+.41*(unit(n)@unit(v(-1,0,1)))
                else:
                    col=v(71,65,60) if 12.5<=tint<=14 else v(122,129,133)
                    val=(.85+.37*(n@unit(v(.4,-.2,1))))[:,None]
                color=val*col
            canvas[jj,ii]=color;mask[jj,ii]=True
    print('atlas coverage',round(mask.mean(),3))
    for i in range(9):
        m=mask.copy()
        for a in (0,1):
            for d in (1,-1):
                use=~mask & np.roll(m,d,a)
                canvas[use]=np.roll(canvas,d,a)[use];mask[use]=True
    canvas[~mask]=v(147,135,129)
    img=bpy.data.images.new('field',width=size,height=size,alpha=False)
    img.pixels.foreach_set(np.concatenate((np.clip(canvas/255,0,1),np.ones((size,size,1))),axis=2).astype('f').ravel())
    img.filepath_raw=os.path.abspath('tmp/field.jpg');img.file_format='JPEG'
    img.save(quality=97)
    mat=bpy.data.materials.new('Porcelain')
    mat.use_nodes=True;nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    for o in objs:o.data.materials.append(mat)
