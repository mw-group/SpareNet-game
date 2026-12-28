import bpy,bmesh,math,struct,json
import numpy as np
from math import sin,cos,pi,sqrt
from mathutils import Vector
from paint import uv
T=2*pi
def circ(n,offset=0):return [T*(i+offset)/n for i in range(n)]
class Surface:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.uv=[]
    def p(self,*xyz):
        self.v.append(tuple(xyz))
        return len(self.v)-1
    def face(self,ids,name,uvs):
        assert len(ids)==len(uvs)
        assert len(set(ids))==len(ids)
        self.f.append(list(ids))
        self.uv.append([uv(name,*a) for a in uvs])
    def link(self,A,B,name,u0,v0,u1,v1,rot=False):
        self.face([A[0],A[1],B[1],B[0]],name,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)] if not rot else [(v0,u0),(v0,u1),(v1,u1),(v1,u0)])
    def bridge(self,A,B,name,v0,v1,u0=0,u1=1,rot=False,skip=()):
        n=len(A)
        assert n==len(B)
        for i in range(n):
            if i in skip:continue
            j=(i+1)%n
            self.link((A[i],A[j]),(B[i],B[j]),name,u0+(u1-u0)*i/n,v0,u0+(u1-u0)*(i+1)/n,v1,rot)
    def cap(self,A,name,cx=.5,cy=.5,r=.48,phase=0):
        self.face(A,name,[(cx+r*cos(a+phase),cy+r*sin(a+phase)) for a in circ(len(A))])
    def fan(self,A,b,name,v0,v1,u0=0,u1=1,rot=False):
        n=len(A)
        for i in range(n):
            a=u0+(u1-u0)*i/n
            d=(u1-u0)/n
            tex=[(a,v0),(a+d,v0),(a+d*.5,v1)]
            self.face([A[i],A[(i+1)%n],b],name,[q[::-1] for q in tex] if rot else tex)
    def fit(self,minp,maxp):
        vs=np.array(self.v)
        self.v=list((vs-vs.min(0))/np.ptp(vs,axis=0)*(np.array(maxp)-minp)+minp)
    def object(self,name):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        me.update()
        layer=me.uv_layers.new()
        for p,tex in zip(me.polygons,self.uv):
            for l,t in zip(p.loop_indices,tex):layer.data[l].uv=t
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if getattr(self,'lower_socket',False):
            # The underside is a separate open island until hard-light is installed.
            bottom=[f for f in bm.faces if all(2.83<v.co.z<2.901 for v in f.verts)]
            base=min(bottom,key=lambda f:f.calc_center_median().z)
            if base.normal.z>0:bmesh.ops.reverse_faces(bm,faces=bottom)
        bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='EAR_CLIP')
        print(name,'V',len(bm.verts),'T',len(bm.faces),'boundary',sum(e.is_boundary for e in bm.edges),'nonmanifold',sum(len(e.link_faces)>2 for e in bm.edges),'min edge',round(min(e.calc_length() for e in bm.edges),5),'area',min(f.calc_area() for f in bm.faces))
        from mathutils.bvhtree import BVHTree
        bm.faces.index_update()
        bm.faces.ensure_lookup_table()
        bv=BVHTree.FromBMesh(bm)
        intersections=[(i,j) for i,j in bv.overlap(bv) if i<j and not(set(bm.faces[i].verts)&set(bm.faces[j].verts))]
        if intersections:
            print('INTERSECTIONS',len(intersections),[(tuple(round(c,3) for c in bm.faces[i].calc_center_median()),tuple(round(c,3) for c in bm.faces[j].calc_center_median())) for i,j in intersections[:5]])
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob=bpy.data.objects.new(name,me)
        bpy.context.collection.objects.link(ob)
        return ob

def export(asset,parts,texture):
    # Blender loop data to a tightly packed glTF, with a single unmodified JPEG buffer view.
    j=dict(asset={'version':'2.0','generator':'Tidelands / Blender '+bpy.app.version_string},scene=0,scenes=[{'nodes':list(range(len(parts)))}],
        nodes=[],meshes=[],materials=[],textures=[{'source':0}],images=[{'bufferView':0,'mimeType':'image/jpeg','name':'Tidelands'}],accessors=[],bufferViews=[])
    buf=bytearray()
    def append(data):
        idx=len(j['bufferViews'])
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data)
        buf.extend(bytes((-len(data))%4))
        return idx
    append(texture)
    def acc(values,k='VEC3',pos=False):
        a=np.asarray(values,dtype='<f4' if k!='SCALAR' else '<u2')
        i=len(j['accessors'])
        view=append(a.tobytes())
        ob=dict(bufferView=view,componentType=5123 if k=='SCALAR' else 5126,count=len(a),type=k)
        if pos:ob.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        j['accessors'].append(ob)
        return i
    def yup(q):return (q.x,q.z,-q.y)
    for i,(s,name,mname,mat) in enumerate(parts):
        ob=s.object(mname)
        me=ob.data
        j['nodes'].append(dict(mesh=i,name=name))
        j['materials'].append(dict(name=mat,doubleSided=True,pbrMetallicRoughness={'metallicFactor':0,'roughnessFactor':.75,'baseColorTexture':{'index':0}}))
        pts=[]; ns=[]; tex=[]; ids=[]; lookup={}
        for l in me.loops:
            p=me.vertices[l.vertex_index]
            u,v=me.uv_layers.active.data[l.index].uv
            key=(l.vertex_index,u,v)
            if key not in lookup:
                lookup[key]=len(pts)
                pts.append(yup(p.co))
                ns.append(yup(p.normal))
                tex.append((u,1-v))
            ids.append(lookup[key])
        attr=dict(POSITION=acc(pts,pos=True),NORMAL=acc(ns),TEXCOORD_0=acc(tex,'VEC2'))
        j['meshes'].append(dict(name=mname,primitives=[dict(attributes=attr,indices=acc(ids,'SCALAR'),material=i)]))
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(me)
    j['buffers']=[dict(byteLength=len(buf))]
    txt=json.dumps(j,separators=(',',':')).encode()
    txt+=b' '*(-len(txt)%4)
    with open('out/'+asset+'.glb','wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,28+len(txt)+len(buf),len(txt),0x4e4f534a)+txt+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def ball():
    s=Surface()
    # Closed lathe with bowed panel edges, turned-in welt and integrated polar patches.
    n=24
    rings=[]
    for i,t in enumerate([-1.333,-1.309,-1.246,-1.055,-.844,-.633,-.422,-.211,0,.211,.422,.633,.844,1.055,1.246,1.309,1.333]):
        row=[]
        for j,a in enumerate(circ(n)):
            a-=pi
            radius=1. if abs(t)>1.28 else 1.-.012*max(0,1-abs((j-.71*4*sin(t))%4-2))
            if abs(t)==1.333:radius=1.018
            if abs(t)>1.4:radius=1.019
            row.append(s.p(radius*cos(t)*sin(a),-radius*cos(t)*cos(a),radius*sin(t)))
        v=.5+t/pi
        if rings:s.bridge(rings[-1][0],row,'ball',rings[-1][1],v)
        rings.append((row,v))
    for a,sign in [(rings[0],-1),(rings[-1],1)]:s.fan(a[0],s.p(0,0,sign*1.02),'ball',a[1],.5+.5*sign)
    s.fit([-1.0001,-1.0001,-1.02],[1.0001,1.0001,1.02])
    return s

def star():
    s=Surface()
    uvmap={}
    outer=[];mid=[];low=[];top=[]
    for i,a in enumerate(circ(5)):
        def pt(x,y,z,px,py):
            # bent and lifted fingers
            y+=sin(4.47*i+.56)*.037*(x/.225)**2
            x*=1+.028*cos(i*4.5)
            z+=.014*max(0,sin(i*2.8+.4))*(x/.225)**3
            k=s.p(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
            uvmap[k]=(.5+(px*cos(a)-py*sin(a))/.4635,.5+(px*sin(a)+py*cos(a))/.4635)
            return k
        for j,(x,y) in enumerate([(.06882,-.05),(.128,-.051),(.204,-.029),(.225,0),(.204,.029),(.128,.051)]):
            t=x/.225
            outer.append(pt(x,y,.025-.005*t,x,y))
            mid.append(pt(x*.926,y*.69 if j else y*.944,.054-.017*t,x*.94,y*.70 if j else y*.94))
            low.append(pt(x*.86,y*.75 if j else y*.86,.005,x*1.031,y*1.48))
        for x,y,z in [(.04,-.02906,.066),(.102,0,.068),(.172,0,.058)]:
            top.append(pt(x,y,z,x,y))
    # remove duplicate valley rows where two fingers meet

    c=pt(0,0,.075,0,0)
    def face(*q):s.face(q,'star',[uvmap[z] for z in q])
    for i in range(30):
        j=(i+1)%30
        face(outer[i],outer[j],mid[j],mid[i])
        face(outer[i],outer[j],low[j],low[i])
    for i in range(5):
        a,b,d,e,f,h,l=[mid[(6*i+j)%30] for j in range(7)]
        p,q,r,t=[top[(i*3+j)%15] for j in range(4)]
        face(c,p,q,t)
        face(a,b,q,p);face(b,d,r,q);face(d,e,r);face(e,f,r)
        face(f,h,q,r);face(h,l,t,q)
    base=s.p(0,0,.012)
    uvmap[base]=(.5,.5)
    def under(*ids):
        s.face(ids,'star',[(.864+.224*(uvmap[k][0]-.5),.849+.224*(uvmap[k][1]-.5)) for k in ids])
    for i in range(5):
        a,b,d,e,f,h,l=[low[(6*i+j)%30] for j in range(7)]
        under(base,a,l)
        under(a,b,h,l)
        under(b,d,f,h)
        under(d,e,f)
    s.fit([-.18306,-.212553,.005],[.22124,.212553,.075])
    return s

def crab():
    s=Surface()
    # Draft in mm. A front-facing elevation is easier to sculpt, so turn to face +Y at the end.
    ang=[0,18,42,65,85,105,125,145,163,180]
    angles=[-a for a in ang[:0:-1]]+ang[:-1]
    loops=[]
    for i,(z,w,d,bow,v) in enumerate([(46,104,88,6,.13),(86,168,133,1,.32),(140,197,155,-1,.568),(188,160,127,-3,.738),(215,99,74,-1,.892)]):
        row=[]
        for deg in angles:
            a=deg*pi/180
            row.append(s.p(w*sin(a),bow-d*cos(a),z+([0,-4,6,3,1][i])*cos(3*a)))
        loops.append(row)
        if i:
            skip={2:[12,13,14,3,4,5],3:[11,6],4:[10,7]}.get(i,[])
            s.bridge(loops[-2],row,'shell',v0,v,skip=skip)
        v0=v
    s.fan(loops[0],s.p(0,-1,31),'shell',.13,0)
    s.fan(loops[-1],s.p(0,2,231),'shell',.892,1.)
    for e in [-1,1]:
        def add(x,y,z):return s.p(x*e,y,z)
        def socket(level,i):
            return [loops[lev][9+e*k] for lev,k in [(level,i),(level,i+1),(level+1,i+1),(level+1,i)]]
        # six arched swimming legs, each emerging from an open carapace quad
        for j,(x,y,dx,dy) in enumerate([(219,-88,-1,-57),(263,2,32,-6),(234,97,18,73)]):
            root=socket(1,j+3)
            def limb(x,y,z,w,h,b,d):
                return [add(x+k*b+t*d,y+k*w,z+t*h) for k,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            knee=limb(x,y,106-6*j,20,21,12-j*12,12)
            ankle=limb(x+dx*.91+17,y+dy*.72,57-j*4,16,7,6-j*6,17)
            root,knee,ankle=[r[1:]+r[:1] for r in (root,knee,ankle)]
            s.bridge(root,knee,'leg',.04,.47)
            s.bridge(knee,ankle,'leg',.47,.797)
            s.fan(ankle,add(x+dx,y+dy,3.38+j*2),'leg',.797,.98)
        # short peduncles widen into the orb without a seam in the geometry
        root=socket(3,1)
        stalk=[add(71+15*sin(a),-90-15*cos(a),252) for a in circ(4,-.5)]
        collar=[add(63+21*sin(a),-86-21*cos(a),216) for a in circ(4,-.5)]
        ax=[(1/18,.738),(2/18,.738),(2/18,.892),(1/18,.892)]
        for j in range(4):
            k=(j+1)%4
            def t(i,w):
                u,v=ax[i]
                return .5+e*(.083+w*(u-.083)),.781+w*(v-.781)
            s.face([root[j],root[k],collar[k],collar[j]],'shell',[t(j,1),t(k,1),t(k,.383),t(j,.383)])
        s.bridge(collar,stalk,'leg',.139,.405)
        begin=len(s.uv)
        eye=[]
        for h,r,v in [(264,36,.26),(295,49,.57),(329,36,.83)]:
            row=[add(73+r*sin(a),-95-r*.91*cos(a),h) for a in circ(8,-4)]
            if eye:
                def eyeuv(j,r,z):
                    a=j*T/8-pi
                    x=r*sin(a)/49*1.53
                    if j<2 or j>6:x=a
                    return (.5+x/T,.575+(z-295)/107)
                for j in range(8):
                    k=(j+1)%8
                    s.face([eye[j],eye[k],row[k],row[j]],'eye',[eyeuv(j,r0,h0),eyeuv(j+1,r0,h0),eyeuv(j+1,r,h),eyeuv(j,r,h)])
            else:
                for i in range(4):
                    k=(2*i+3)%8
                    j=(i+1)%4
                    s.face([stalk[i],row[k],row[(k+1)%8]],'eye',[(k/8,.1),(k/8,v),((k+1)/8,v)])
                    a=((k+1)%8)/8
                    s.face([stalk[i],stalk[j],row[(k+2)%8],row[(k+1)%8]],'eye',[(max(0,a-.125),.1),(min(1,a+.125),.1),(a+.125,v),(a,v)])
            v1=v;h0=h;r0=r
            eye=row
        tip=add(73,-95,343)
        for j in range(8):
            a=eyeuv(j,36,329);b=eyeuv(j+1,36,329)
            s.face([eye[j],eye[(j+1)%8],tip],'eye',[a,b,(.5*(a[0]+b[0]),1.)])
        for m in range(begin,begin+8):
            for l,k in enumerate(s.f[m]):
                x,y,z=s.v[k]
                if z==264:
                    a,b=s.uv[m][l]
                    q=(a-uv('eye',0,0)[0])/(uv('eye',1,0)[0]-uv('eye',0,0)[0])
                    if q>.241 and q<.759:q=.5+(abs(x)-73)/49*1.53/T
                    s.uv[m][l]=uv('eye',q,.575-31/107)
        if e==-1:
            centre=uv('eye',.5,.5)[0]
            s.uv[begin:]=[[(2*centre-a,b) for a,b in row] for row in s.uv[begin:]]
        # elbow and open sculpted mitt. A contour runs up both fingers and into the cleft.
        root=socket(2,2)
        elbow=[add(183,-134,149),add(205,-104,146),add(211,-110,181),add(191,-142,185)]
        # attach the wrist directly to the heel of the palm
        s.bridge(root[1:]+root[:1],elbow[1:]+elbow[:1],'leg',.036,.47)
        outline=[(211,162,26),(256,136,28),(297,151,34),(323,187,41),(326,233,34),(302,274,24),(269,291,13),(251,288,9),(273,243,25),(253,215,32),(216,259,13),(198,220,24),(197,181,31)]
        zoff=40 if e==1 else 29
        hands=[]
        def pt(x,z,d,b):
            z+=zoff+(x-258)*(.095 if e==1 else -.036)
            return add(x,-183+b*d+.11*(x-250),z)
        for b in [-1,1]:
            row=[pt(x,z,d,b) for x,z,d in outline]
            hands.append(row)
            cen=pt(254,179,52,b)
            def face(*idx):
                ids=[row[q] if q!=-1 else cen for q in idx]
                coords=[((outline[q][0]-192)/144,(outline[q][1]-132)/168) if q!=-1 else (.43,.29) for q in idx]
                s.face(ids,'hand',coords)
            for j,k in [(0,1),(1,2),(2,3),(3,9),(9,12),(12,0)]:face(-1,j,k)
            face(3,4,8,9);face(4,5,8);face(5,6,7,8);face(9,10,11,12)
        f,b=hands
        for i in range(1,len(f)):
            k=(i+1)%len(f)
            y0=(outline[i][1]-132)/168;y1=(outline[k][1]-132)/168
            x=min(.672,(outline[i][0]-192)/144)
            a=min(.672,(outline[k][0]-192)/144)
            s.face([f[i],f[k],b[k],b[i]],'hand',[(x-.021,y0),(a-.021,y1),(a+.021,y1),(x+.021,y0)])
        # transition from the underside of the elbow to the pinched base
        s.bridge(elbow[1:]+elbow[:1],[b[1],b[0],f[0],f[1]],'leg',.47,.835)
    s.v=[(-x,-y,z) for x,y,z in s.v]
    s.fit([-.326347,-.175874,.003383],[.328798,.232722,.342698])
    return s

def bench():
    s=Surface()
    rows=[]
    # A single curved trunk. Leave saddles for both feet and an inset for a folded cloth.
    profile=[(0,-.19),(.133,-.168),(.218,-.083),(.217,.070),(.152,.15),(.023,.173),(-.14,.166),(-.214,.081),(-.22,-.049),(-.139,-.157)]
    for i,(x,y,z,scale) in enumerate([(-1.51648,0,.397,.86),(-1.444,-.012,.395,.988),(-1.14,-.004,.406,1.078),(-.861,-.016,.422,1.),(-.28,-.021,.419,1.027),(.756,.001,.409,1.),(1.152,.005,.413,.965),(1.542,.013,.448,.922),(1.61124,.011,.449,.766)]):
        row=[]
        for j,(dy,dz) in enumerate(profile):
            f=1+.033*sin(j*12.1+4*i)
            shift=.017*sin(j*51+i*14) if i not in (0,8) else 0.
            row.append(s.p(x+shift,y+scale*dy*f,z+scale*dz*f))
        if rows:
            skip={3:[0,9],4:[3,4,5,6],6:[0,9]}.get(i,[])
            s.bridge(rows[-1],row,'log',v,(x+1.51648)/3.12772,rot=True,skip=skip)
        v=(x+1.51648)/3.12772
        rows.append(row)
    for row in [rows[0],rows[-1]]:
        s.cap(row,'end',phase=-pi/2)
    for b,xc in [(2,-.97),(5,.95)]:
        a,c=rows[b:b+2]
        saddle=[a[9],a[0],a[1],c[1],c[0],c[9]]
        stem=[s.p(xc+x,-.01+y,.126+dz) for x,y,dz in [(-.105,-.161,.019),(-.154,0,-.01),(-.109,.172,.012),(.141,.161,0),(.169,0,.022),(.101,-.169,-.01)]]
        base=[s.p(xc+x,-.018+y,-.07) for x,y in [(-.141,-.212),(-.211,.016),(-.116,.206),(.153,.214),(.217,.02),(.154,-.217)]]
        s.bridge(saddle,stem,'palm',.065,.128,rot=True)
        s.bridge(stem,base,'palm',.128,.332,rot=True)
        s.cap(base,'end')
    # raised welting and softly draped ends on both sides
    a,c=rows[3:5]
    indices=[(0,j) for j in range(3,8)]+[(1,j) for j in range(7,2,-1)]
    hem=[(a,c)[r][j] for r,j in indices]
    for k in range(2):
        row=[]
        for (r,j),id in zip(indices,[(a,c)[r][j] for r,j in indices]):
            x,y,z=s.v[id]
            x+=(2*r-1)*(.010 if k==0 else -.014)
            y+=(5-j)*(.014 if k==0 else .011)
            if j in (3,7):y=(.236 if j==3 else -.274)+(.012 if j==3 else -.012)*k
            if j in (3,7):z+=.006 if k==0 else .029
            else:z+=.032 if k==0 else .052
            row.append(s.p(x,y,z))
        s.bridge(hem,row,'pad',.004 if k==0 else .041,.041 if k==0 else .084,.09,.91)
        hem=row
    for i in range(4):
        s.link([hem[i],hem[-1-i]],[hem[i+1],hem[-2-i]],'pad',.062,.953-.226*i,.938,.953-.226*(i+1))
    s.fit([-1.51648,-.27,-.07],[1.611237,.23,.65])
    return s

def parasol(variant=0):
    s=Surface()
    def circle(n,r,h,dr=0,dz=0,cx=.22,cy=0,phase=0):
        return [s.p(cx+(r+dr*(i%2))*sin(a+phase),cy-(r+dr*(i%2))*cos(a+phase),h+dz*(i%2)) for i,a in enumerate(circ(n))]
    # Fluted bell. Its canopy turns back into a shadowed inner lining.
    crown=circle(6,.072,2.80825)
    shoulder=circle(8,.135,2.706)
    belly=circle(16,1.107,2.515,.043,.06)
    hem=circle(16,1.687,2.174,.043,.032)
    scallop=[s.p(.22+sin(a)*(1.682 if i%3==0 else 1.755),-cos(a)*(1.682 if i%3==0 else 1.755),2.118 if i%3==0 else 1.985) for i,a in enumerate(circ(24))]
    inner=circle(16,1.633,2.084,.039,-.087)
    lining=circle(16,1.066,2.414,.035,.056)
    shaft=circle(8,.056,2.566)
    foot=circle(8,.039,-.20229,cx=0)
    s.cap(crown,'end')
    # Transition the six-sided finial into eight gores
    p=q=0
    while p<6 or q<8:
        u0=p/6; v0=q/8
        if (p+1)/6<(q+1)/8:
            s.face([crown[p%6],crown[(p+1)%6],shoulder[q%8]],'rim',[(u0,1),((p+1)/6,1),(v0,0)])
            p+=1
        else:
            s.face([shoulder[q%8],shoulder[(q+1)%8],crown[p%6]],'rim',[(v0,0),((q+1)/8,0),(u0,1)])
            q+=1
    s.bridge(shaft,foot,'ivory',1,0,rot=True)
    s.cap(foot,'end')
    for i in range(8):
        key='cream' if i%2==0 else ('red' if not variant else 'teal')
        def loop(row):
            return [row[(2*i+j)%16] for j in range(3)]
        for a,b,v0,v1,wa,wb in [(belly,hem,.608,.295,.39,.5),(inner,lining,.025,.092,.5,.5)]:
            p=loop(a);q=loop(b)
            for j in range(2):
                s.face([p[j],p[j+1],q[j+1],q[j]],key,[(.5+wa*(j-1),v0),(.5+wa*j,v0),(.5+wb*j,v1),(.5+wb*(j-1),v1)])
        # Two low corners round off each scallop
        l,m,n,q=[scallop[(i*3+k)%24] for k in range(4)]
        for row,v1,v2 in [(hem,.295,.173),(inner,.032,.004)]:
            a,b,c=loop(row)
            def panel(t,uvs):s.face(t,key,uvs)
            panel([a,l,m,b],[(0,v1),(0,v2),(.326,v2),(.5,v1)])
            panel([b,m,n],[(.5,v1),(.326,v2),(.674,v2)])
            panel([b,n,q,c],[(.5,v1),(.674,v2),(1,v2),(1,v1)])
        for a,b,y,z,k,l in [(shoulder,belly,.996,.608,.052,.39),(shaft,lining,.139,.092,.143,.5)]:
            p,q=a[i],a[(i+1)%8]
            j,m,n=loop(b)
            s.face([j,m,p],key,[(.5-l,z),(.5,z),(.5-k,y)])
            s.face([p,m,q],key,[(.5-k,y),(.5,z),(.5+k,y)])
            s.face([m,n,q],key,[(.5,z),(.5+l,z),(.5+k,y)])
    # Seven-sided enamel beach pail, rolled rim and real hollow.
    rows=[]
    for z,r,v in [(0,.216,.01),(.393,.251,.74),(.472,.272,.802),(.465,.219,.859),(.058,.175,.99)]:
        row=circle(7,r,z,cx=1.35,cy=.8,phase=pi)
        if rows:s.bridge(rows[-1],row,'bucket',v0,v)
        v0=v
        rows.append(row)
    s.cap(rows[0],'bucket',.5,.064,.034)
    s.cap(rows[-1],'bucket',.51,.96,.035)
    # A gently irregular beach mat. Stripes run along its length.
    name='mat'+str(variant)
    pts=[(.009,.018),(.95,0),(1,.04),(.988,.99),(.028,.98),(0,.945)]
    def towel(k):
        return [s.p(-1.45+2.30*v,.4+u,.01+k*(.033+.006*cos(i*8.45))) for i,(u,v) in enumerate(pts)]
    a=towel(0);b=towel(1)
    s.face(a,name,pts)
    s.face(b,name,pts)
    s.bridge(a,b,name,0,.039)
    s.fit([-1.53,-1.75,-.20229],[1.97,1.75,2.80825])
    return s
def parasol2():return parasol(1)

def mesh():
    s=Surface()
    # Open two-sided weave. At each crossing the cords exchange front and back
    # edges, giving the knotted net 12 mm relief from both sides of the court.
    nodes={}
    ny=32
    nz=4
    for i in range(ny+1):
        for j in range(nz+1):
            y=-4.063+i*8.126/ny
            z=1.212+j*.916/nz
            if i and i<ny:y+=.007*sin(i*.84+j*1.14)
            if min(i,ny-i)==2:y=math.copysign(3.62+.004*sin(j*2),y)
            if min(i,ny-i)==3:y=math.copysign(3.339+.003*cos(j),y)
            if j and j<nz:z+=.006*cos(i*1.7+j*.85)-.009*sin(pi*i/ny)
            a,b=(-1)**(i+j),(-1)**i
            q=[s.p(.006*a*(.61*e+.39*f*b),y+.012*e,z+.012*f) for e,f in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            s.face(q,'knot',[(0,0),(1,0),(1,1),(0,1)])
            nodes[i,j]=q
            if i:
                p=nodes[i-1,j]
                s.face([p[1],q[0],q[3],p[2]],'twine',[(0,0),(1,0),(1,1),(0,1)])
            if j:
                p=nodes[i,j-1]
                s.face([p[3],p[2],q[1],q[0]],'twine',[(0,0),(0,1),(1,1),(1,0)])
    return s

def tube8(s,x,y,z,r):
    return [s.p(x+r*sin(a),y-r*cos(a),z) for a in circ(8,-.5)]
def net():
    s=Surface()
    sockets=[{},{}]
    for sign in [-1,1]:
        # shaped poles with rope-wound ferrules and slots for the two bands
        pole=[]
        def section(z,r,cloth='palm',skip=()):
            row=tube8(s,0,sign*4.168,z,r)
            if 1.2<=z<=2.14:
                for k in (row[near],row[near+1]):
                    x,y,zz=s.v[k]
                    s.v[k]=(x,sign*4.075,zz)
            if pole:
                if cloth=='palm':s.bridge(pole[-1],row,cloth,(h0+.3)/2.84,(z+.3)/2.84,rot=True,skip=skip)
                else:s.bridge(pole[-1],row,cloth,0,1,skip=skip)
            pole.append(row)
            return z
        near=0 if sign==1 else 4
        far=4-near
        for h,r in [(-.3,.103),(.034,.104),(.503,.089),(.674,.093),(.692,.108)]:
            h0=section(h,r)
        h0=section(.774,.108,'wrap')
        h0=section(.805,.093,'rim')
        for i,(lo,hi) in enumerate([(1.125,1.2),(2.14,2.246)]):
            h0=section(lo-.026,.088)
            h0=section(lo,.1098,'rim')
            h0=section(hi,.1098,'wrap',[near])
            a,b=pole[-2:]
            sockets[i][sign]=[a[near],a[near+1],b[near+1],b[near]][::1]
            if sign<0:sockets[i][sign]=[a[near+1],a[near],b[near],b[near+1]]
            # sit flush with the twine ends
            for k in sockets[i][sign]:
                x,y,z=s.v[k]
                s.v[k]=(x,sign*4.075,z)
            h0=section(hi+.026,.091,'rim')
            if i==0:
                h0=section(1.552,.088)
        h0=section(2.303,.104)
        h0=section(2.401,.104,'wrap',[far])
        a,b=pole[-2:]
        socket=[a[far],a[far+1],b[far+1],b[far]]
        if sign<0:socket=[a[far+1],a[far],b[far],b[far+1]]
        h0=section(2.47,.084)
        h0=section(2.496,.061,'rim')
        s.cap(pole[0],'end')
        # Narrow the pole into its ivory aerial
        antenna=[s.p(.021*sin(t),sign*4.168-.021*cos(t),2.513) for t in circ(4)]
        for i in range(4):
            row=pole[-1]
            a,b,c=row[i*2],row[2*i+1],row[(2*i+2)%8]
            p,q=antenna[i],antenna[(i+1)%4]
            s.face([a,b,p],'end',[(.33,.45),(.57,.45),(.43,.63)])
            s.face([b,c,q,p],'end',[(.2,.38),(.71,.38),(.57,.54),(.35,.54)])
        top=[s.p(.014*sin(t),sign*4.168-.014*cos(t),2.92) for t in circ(4)]
        s.bridge(antenna,top,'band',.03,.98)
        s.cap(top,'band',.5,.54,.18)
        # Guy and flared sand peg. A quadrilateral in the peg is replaced by the guy itself.
        prev=socket
        for j,(y,z) in enumerate([(4.293,2.278),(4.59,1.622),(4.934,.869),(5.218,.196)]):
            row=[s.p(.015*x,sign*(y+.012*f),z+.008*f) for x,f in [(1,-1),(-1,-1),(-1,1),(1,1)]]
            s.bridge(prev,row,'cord',0,1,rot=True)
            prev=row
        last=[]
        for j,(z,r) in enumerate([(-.06,.05),(.051,.056),(.088,.072),(.164,.065),(.195,.047)]):
            row=[s.p(r*sin(a),sign*(5.278-r*cos(a)),z) for a in circ(6,-.5)]
            if j:
                if j==3:
                    s.bridge(last,row,'wrap',.05,.9,skip=[0])
                    s.bridge(prev,[last[1],last[0],row[0],row[1]],'cord',0,.27,rot=True)
                else:s.bridge(last,row,'palm',.36,.524,rot=True)
            else:s.cap(row,'end')
            last=row
        s.cap(last,'end')
    # Every taped edge turns continuously into the next one. Split the
    # inboard tape faces at each marker, to receive the webbing on both sides.
    windows=[[],[]]
    for lev,(z0,z1) in enumerate([(1.125,1.2),(2.14,2.246)]):
        prev=sockets[lev][-1]
        for cnt,y in enumerate([-3.68,-3.56,-1.8,0,1.8,3.56,3.68,4.075]):
            row=sockets[lev][1] if cnt==7 else [s.p(x,y,z) for x,z in [(-.026,z0),(.026,z0),(.026,z1),(-.026,z1)]]
            for i in range(4):
                k=(i+1)%4
                ids=[prev[i],prev[k],row[k],row[i]]
                if i%2:
                    s.face(ids,'band',[(0,0),(0,1),(1,1),(1,0)])
                elif i==2-lev*2 and cnt in (1,6):
                    a,b,c,d=ids
                    axis=s.v[a][0]
                    p,q,r,t=[s.p(x,s.v[v][1],s.v[v][2]) for x,v in [(.012*np.sign(axis),a),(-.012*np.sign(axis),b),(-.012*np.sign(axis),c),(.012*np.sign(axis),d)]]
                    s.face([p,q,r,t],'band',[(0,0),(0,.26),(1,.26),(1,0)])
                    strips=[[a,p,t,d],[q,b,c,r]]
                    windows[lev].append(sorted(strips,key=lambda f:s.v[f[0]][0]))
                else:
                    s.face(ids,'band',[(0,0),(0,.23),(1,.23),(1,0)])
            prev=row
    for low,high in zip(*windows):
        for aa,bb in zip(low,high):
            # Match the four corners by their x/y coordinates
            bb=[min(bb,key=lambda j:sum((s.v[j][n]-s.v[i][n])**2 for n in range(2))) for i in aa]
            for i in range(4):
                j=(i+1)%4
                side=abs(s.v[aa[i]][1]-s.v[aa[j]][1])<.01
                s.link([aa[i],aa[j]],[bb[i],bb[j]],'sash',0,0,.115 if side else 1,1,True)
    # Add the inner tape corners to both neighbours before triangulation.
    for group in windows:
        for left,right in group:
            ids=left+right
            for j,(f,tx) in enumerate(zip(s.f,s.uv)):
                if len(f)!=4:continue
                for k in range(4):
                    a=f[k-1];b=f[k]
                    if a not in ids or b not in ids:continue
                    x,y,z=s.v[a]
                    if (y,z)!=s.v[b][1:] or abs(x-s.v[b][0])<.05:continue
                    middle=sorted((u for u in ids if u!=a and u!=b and s.v[u][1:]==(y,z)),key=lambda v:abs(s.v[v][0]-x))
                    l,r=np.array(tx[k-1]),np.array(tx[k])
                    miduv=[tuple(l+(r-l)*(s.v[v][0]-x)/(s.v[b][0]-x)) for v in middle]
                    s.f[j]=f[:k]+middle+f[k:]
                    s.uv[j]=tx[:k]+miduv+tx[k:]
                    break
    s.fit([-.101435,-5.35,-.3],[.101435,5.35,2.92])
    return s

def post():
    s=Surface()
    s.lower_socket=True
    luminous=Surface()
    # open ends terminate at the material break, where the shade meets its collars.
    for j,(z,r,v) in enumerate([(2.90,.151,0),(2.982,.253,.098),(3.134,.338,.278),(3.32,.370,.5),(3.506,.338,.722),(3.658,.253,.902),(3.74,.151,1)]):
        row=[luminous.p(.68+r*sin(a),-r*cos(a),z) for a in circ(10,-5)]
        if not j:first=row
        else:luminous.bridge(last,row,'light',v0,v)
        v0=v
        last=row
    # Match the reference extents of both the shade and the post exactly
    luminous.fit([.32811,-.37,2.9],[1.03189,.37,3.74])
    # Narrow-waisted, weathered hardwood and a pegged outrigger
    for j,(z,x,r) in enumerate([(-.40087,-.008,.1018),(.266,0,.094),(1.72,.021,.081),(3.611,-.005,.073),(3.748,-.011,.089),(3.817,-.018,.097),(3.954,-.017,.098),(4.039,-.017,.081),(4.10104,-.022,.066)]):
        row=[s.p(x+r*cos(a),r*sin(a),z) for a in circ(6,-.5)]
        if j==0:s.cap(row,'end')
        elif j in (5,6):
            s.bridge(prev,row,'wrap',0,1,skip=[0] if j==6 else [])
            if j==6:arm=[prev[0],prev[1],row[1],row[0]]
        else:s.bridge(prev,row,'palm',(h+.401)/4.51,(z+.401)/4.51,rot=True)
        prev=row
        h=z
    s.cap(prev,'end')
    for j,(x,z,w) in enumerate([(.159,3.897,.073),(.614,3.989,.051),(.739,4.005,.064),(.792,4.013,.046)]):
        row=[s.p(x,y*.046,z+k*w) for y,k in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        if j==2:
            s.bridge(arm,row,'wrap',.05,.95,skip=[0])
            hook=[arm[0],arm[1],row[1],row[0]]
        else:s.bridge(arm,row,'palm',.22,.676,rot=True)
        arm=row
    s.cap(arm,'end')
    chain=[s.p(.68+.029*cos(a),.029*sin(a),3.819) for a in circ(4,-1.5)]
    # negative-y left, positive-y left, positive-y right, negative-y right
    chain=[chain[i] for i in [0,3,2,1]]
    s.bridge(hook,chain,'metal',0,1)
    # caps share the opening, without a disk trapped inside
    for bottom,globe,z in [(True,first,2.84),(False,last,3.794)]:
        lip=[s.p(*luminous.v[k]) for k in globe]
        rim=[s.p(.68+.117*sin(a),-.117*cos(a),z) for a in circ(10,-5)]
        s.bridge(lip,rim,'metal',0,1)
        if bottom:s.cap(rim,'metal',.4,.5,.19)
        else:
            # ring begins at the back and winds around the left side
            rr=[chain[i] for i in [1,0,3,2]]
            cuts=[1,4,6,9,11]
            for i in range(4):
                p=rr[i]
                a=cuts[i];b=cuts[i+1]
                for j in range(a,b):
                    s.face([p,rim[j%10],rim[(j+1)%10]],'metal',[(.5,.88),(.17,.54),(.72,.54)])
                s.face([p,rr[(i+1)%4],rim[b%10]],'metal',[(.2,.93),(.71,.93),(.63,.62)])
    # only the inboard part of the shaft needs a small adjustment 
    shift=-.1098-min(x for x,y,z in s.v)
    s.v=[(x+shift if x<.14 else x,y,z) for x,y,z in s.v]
    # Mill the shade welt to its matching seats, without closing over the paper.
    for piece in (s,luminous):
        piece.v=[(.68+(x-.68)*(.15/(.151*sin(2*pi/5))) if abs(z-2.90)<1e-4 or abs(z-3.74)<1e-4 else x,
                  y*(.15/.151) if abs(z-2.90)<1e-4 or abs(z-3.74)<1e-4 else y,z) for x,y,z in piece.v]
    return s,luminous
