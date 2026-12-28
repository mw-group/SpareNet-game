import math,bpy,bmesh,os,json,struct
from math import sin,cos,sqrt,pi,exp
import numpy as np
from atlas import uv
from dims import bounds,load
tau=2*pi
def ang(i,N):return tau*(i/N-.5)
def circle(r,z,t):return (r*sin(t),-r*cos(t),z)
def ring(N,fn):return [fn(ang(i,N),i) for i in range(N)]
def at(a,k):return a[k%len(a)]
def face(verts,tile,coords):
    pts=[]
    for co in verts:
        p=tuple(round(float(k),6) for k in co)
        if p not in lookup:lookup[p]=len(vs);vs.append(p)
        pts.append(lookup[p])
    assert len(set(pts))==len(pts), (pts,verts,tile)
    assert len(pts)==len(coords)
    fs.append(pts); tags.append(part)
    for x,y in coords:assert -.00001<=x<=1.00001 and -.00001<=y<=1.00001,(x,y,tile)
    uvs.extend([uv(tile,x,y) for x,y in coords])
def join(a,b,tile,v1,v2,u1=0,u2=1,skip=(),closed=True,rep=1):
    N=len(a) if closed else len(a)-1
    for i in range(N):
        if i in skip:continue
        k=i%(N//rep);s=(u2-u1)*rep/N
        l=u1+k*s;r=l+s
        face([a[i],at(a,i+1),at(b,i+1),b[i]],tile,[(l,v1),(r,v1),(r,v2),(l,v2)])
def cap(a,center,tile,v1,v2,u1=0,u2=1):
    for i in range(len(a)):
        s=(u2-u1)/len(a)
        face([a[i],at(a,i+1),center],tile,[(u1+s*i,v1),(u1+s*(i+1),v1),(u1+s*(i+.5),v2)])
def layers(rings,tile,u1=0,u2=1,**kw):
    for (a,v),(b,w) in zip(rings,rings[1:]):join(a,b,tile,v,w,u1,u2,**kw)
def bridge(a,b,tile,v1,v2):
    # 2:1 ring reduction
    for i in range(len(b)):
        j=i*2
        for h in range(3):
            l=(j+.5*h)/len(a);r=l+1/len(a);m=(l+r)*.5
            if h==1:face([at(a,j+1),at(b,i+1),b[i]],tile,[(m,v1),(r+.5/len(a),v2),(l-.5/len(a),v2)])
            else:face([at(a,j+h//2),at(a,j+1+h//2),at(b,i+h//2)],tile,[(l,v1),(r,v1),(l if h==0 else r,v2)])
def build(name,func,*args):
    global vs,fs,uvs,tags,lookup,part
    vs=[];fs=[];tags=[];uvs=[];lookup={};part=0
    func(*args)
    # Design space faces -Y. Match the asset bind orientation of the originals.
    raw=np.array(vs)*[-1,-1,1]
    ref=bounds('refs/'+name+'.glb')
    lo,hi=ref[:,[0,2,1]]*[1,-1,1]
    lo[1],hi[1]=hi[1],lo[1]
    scale=(hi-lo)/np.ptp(raw,axis=0)
    coords=lo+(raw-raw.min(0))*scale
    me=bpy.data.meshes.new(name)
    me.from_pydata(coords.tolist(),[],fs)
    uvmap=me.uv_layers.new(name='Atlas')
    uvmap.data.foreach_set('uv',np.array(uvs,'f').ravel())
    groups=me.attributes.new('piece','INT','FACE')
    groups.data.foreach_set('value',np.array(tags,'i'))
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    err=[e for e in bm.edges if not e.is_manifold]
    if err:print('OPEN',name,len(err),[tuple(round(k,2) for k in e.verts[0].co) for e in err[:6]])
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    issues=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
    print('Intersected faces',name,len(issues),[(i,j,[round(x,2) for x in bm.faces[i].calc_center_median()]) for i,j in issues[:5]])
    bm.to_mesh(me);bm.free();me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
    me.calc_loop_triangles()
    print(name,len(me.loop_triangles),'tris. scale:',scale.round(3))
    write(me,name)
    bpy.data.meshes.remove(me)
def write(me,name):
    # Serialize Blender's triangulated loops with a single shared JPEG.
    ref=load('refs/'+name+'.glb')[0]
    nodes=[];meshes=[];accs=[];views=[];buf=bytearray()
    def blob(b):
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
        buf.extend(b)
        while len(buf)%4:buf.append(0)
        return len(views)-1
    def acc(a,t):
        vec=t!='SCALAR'
        a=np.array(a,dtype='<f4' if vec else '<u2')
        ac=dict(bufferView=blob(a.tobytes()),componentType=5126 if vec else 5123,count=len(a),type=t)
        if vec:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accs.append(ac);return len(accs)-1
    tags=[i.value for i in me.attributes['piece'].data]
    for j,obj in enumerate(ref['nodes']):
        nodes.append(dict(name=obj['name'],mesh=j))
        ix={};ps=[];ns=[];us=[];ts=[]
        for tri in me.loop_triangles:
            if tags[tri.polygon_index]!=j:continue
            for l in tri.loops:
                k=me.loops[l].vertex_index
                u,v=me.uv_layers.active.data[l].uv
                if (k,u,v) not in ix:
                    ix[k,u,v]=len(us)
                    x,y,z=me.vertices[k].co;ps.append((x,z,-y))
                    x,y,z=me.vertices[k].normal;ns.append((x,z,-y))
                    us.append((u,1-v))
                ts.append(ix[k,u,v])
        rm=ref['meshes'][obj['mesh']]
        p=dict(attributes=dict(POSITION=acc(ps,'VEC3'),NORMAL=acc(ns,'VEC3'),TEXCOORD_0=acc(us,'VEC2')),indices=acc(ts,'SCALAR'),material=rm['primitives'][0]['material'])
        meshes.append(dict(name=rm['name'],primitives=[p]))
    jpg=blob(open('tmp/atlas.jpg','rb').read())
    mats=[dict(name=m['name'],pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}}) for m in ref['materials']]
    g=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' / Snowbound'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,extensionsUsed=['KHR_materials_unlit'],textures=[dict(source=0)],images=[dict(bufferView=jpg,mimeType='image/jpeg',name='Snowbound')],accessors=accs,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    with open('out/'+name+'.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(j),len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def bell(gold):
    t='bell'+str(gold);bow='bow'+str(gold)
    def orb(n,r,z):return ring(n,lambda a,i:circle(r,z,a))
    profile=[(.104,.21,.01),(.338,-.182,.089),(.368,-.234,.119),(.403,-.235,.14),(.43,-.21,.166),(.425,-.178,.198),(.372,-.136,.268),(.32,-.03,.429),(.274,.12,.641),(.27,.136,.67),(.246,.158,.69),(.209,.222,.794),(.128,.255,.91),(.061,.265,.98)]
    rows=[(orb(20,r,z),v) for r,z,v in profile]
    layers(rows,t)

    cl=[(.028,.205,1),(.029,-.214,.84),(.08,-.244,.745),(.111,-.314,.48),(.09,-.376,.252),(.049,-.409,.103)]
    rings=[(orb(10,r,z),v) for r,z,v in cl]
    bridge(rows[0][0],rings[0][0],t,.01,0)
    layers(rings,'dark')
    cap(rings[-1][0],(0,0,-.42),'dark',.103,0)
    # Butterfly bow with shaped pinches and rolled edges at the folds
    br=[];kn=[];tails=[]
    for x,ry,rz,z,v in [(-.333,.061,.056,.339,.02),(-.309,.107,.09,.344,.13),(-.24,.12,.102,.354,.32),(-.152,.086,.083,.363,.62),(-.084,.063,.043,.344,.94),(-.076,.088,.056,.348,.03),(-.018,.096,.061,.349,.43),(.018,.096,.061,.349,.57),(.076,.088,.056,.348,.97),(.084,.063,.043,.344,.94),(.152,.086,.083,.363,.62),(.24,.12,.102,.354,.32),(.309,.107,.09,.344,.13),(.333,.061,.056,.339,.02)]:
        a=ring(10,lambda a,i:(x,-ry*cos(a),z+rz*sin(a)))
        if abs(x)<.08:kn.append(a)
        if br:
            p,w=br
            for i in range(10):
                if x in [-.018,.018,.076] and i==2:continue
                if x in [-.018,.076] and i==7:continue
                if x in [-.152,.24] and i==2:
                    tails.append([p[i],p[i+1],a[i+1],a[i]])
                    continue
                f=(i%5)/5
                if x in [-.018,.018,.076]:
                    face([p[i],at(p,i+1),at(a,i+1),a[i]],bow,[(f,w),(f+.2,w),(f+.2,v),(f,v)])
                else:face([p[i],at(p,i+1),at(a,i+1),a[i]],bow,[(w,f),(w,f+.2),(v,f+.2),(v,f)])
        else:cap(a,(-.338,0,.339),bow,0,.15)
        br=a,v
    cap(a,(.338,0,.339),bow,0,.15)
    for i,a in enumerate(tails):
        for k,(x0,x1,z0,z1,level) in enumerate([(.193,.292,.239,.233,.836),(.252,.336,.181,.21,.612),(.278,.386,.119,.169,.374),(.306,.417,.072,.125,.123)]):
            q=[(x0,.039,z0),(x0,-.039,z0),(x1,-.039,z1),(x1,.039,z1)]
            if i==0:q=[(-x,y,z) for x,y,z in q[::-1]]
            for j in range(4):
                m=a[j];r=at(a,j+1);p=q[j];l=at(q,j+1)
                v=[.96,.836,.612,.374][k]
                face([m,r,l,p],bow,[(v,.015),(v,.985),(level,.985),(level,.015)])
            a=q
        face(q,bow,[(.14,.069),(.14,.89),(.19,.89),(.19,.069)])
    # Fit an arched bail into the two eyelets on the knot.
    a=rows[-1][0];b=[k[2] for k in kn]+[k[3] for k in kn[::-1]]
    # project ring onto angular order of rectangular bow socket
    b=b[1::-1]+b[:1:-1]
    start=[0,3,6,9,11,14,17,19,20]
    for i in range(8):
        l,h=start[i:i+2]
        for j in range(l,h):
            face([a[j],at(a,j+1),b[i]],t,[(j/20,.98),((j+1)/20,.98),(l/20,1)])
        face([at(a,h),b[i],at(b,i+1)],t,[(h/20,.98),(l/20,1),(h/20,1)])
    # rising four-sided to six-sided bail
    p=[kn[2][7],kn[3][7],kn[3][8],kn[2][8]]
    for j in range(1,14):
        a=-.53+j*(pi+1.06)/14
        if j==1: a=-.32
        if j==13:a=pi+.32
        q=[((.059+r)*cos(a),y,.438+(.059+r)*sin(a)) for r,y in [(-.017,-.019),(.017,-.019),(.017,.019),(-.017,.019)]]
        join(p,q,'bow1',.22+j*.042,.22+(j+1)*.042,.36,.64);p=q
    join(p,[kn[1][7],kn[0][7],kn[0][8],kn[1][8]],'bow1',.78,.83,.5,.84)
    if gold:
        prev=None
        for d,s in [(-.079,.63),(-.048,.942),(0,1),(.048,.942),(.079,.63)]:
            a=[]
            for i in range(10):
                q=i*pi/5;rr=(.279 if i%2==0 else .137)*s
                a.append((rr*sin(q),d,.762+rr*cos(q)))
            def star(ps):
                face(ps,'star',[(.5+x/.56,.5+(z-.762)/.56) for x,y,z in ps])
            for i in range(10):
                if prev:star([prev[i],at(prev,i+1),at(a,i+1),a[i]])
                if abs(d)>.07:star([a[i],at(a,i+1),(0,d*1.5,.762)])
            prev=a
def head():
    global part
    N=32
    def loop(r,z,l=0,depth=1,x=0,y=0,warp=0):
        return ring(N,lambda t,i:(x+r*sin(t),y-r*depth*cos(t),z+r*sin(t)*l+warp*cos(2*t+.3)))
    # the whole head, hat and scarf are built around a single closed set of loops
    f=[(.572,.073,.0),(.69,.153,.064),(.76,.21,.15),(.793,.311,.23),(.8,.419,.32),(.798,.532,.416),(.781,.651,.51),(.75,.763,.61),(.683,.887,.71),(.604,.99,.8),(.495,1.09,.91),(.409,1.148,1)]
    faceRows=[loop(r,z,.088*max(0,v-.46)*2,depth=.977,warp=.008) for r,z,v in f]
    for i in [15,17]:
        for j in [4,6]:
            x,y,z=faceRows[j][i]
            faceRows[j][i]=(x*.715,y-.012,z*.724+.532*.276)
    for k in range(len(f)-1):
        for i in range(N):
            if 4<=k<6 and 15<=i<17:continue
            j=(i-8)%32;a,b=faceRows[k:k+2];v,w=f[k][2],f[k+1][2];x=(j%16)/16
            # Keep the paint evenly spaced at the eight-sided carrot socket
            def skin(ii,kk,uu,vv):
                if ii in (15,17) and kk in (4,6):
                    uu=.5+(uu-.5)*.715
                    vv=.416+(vv-.416)*.724
                return uu,vv
            face([a[i],at(a,i+1),at(b,i+1),b[i]],'face' if j<16 else 'rear',
                 [skin(i,k,x,v),skin(i+1,k,x+1/16,v),skin(i+1,k+1,x+1/16,w),skin(i,k+1,x,w)])
    hole=[faceRows[k][i] for i,k in [(16,4),(17,4),(17,5),(17,6),(16,6),(15,6),(15,5),(15,4)]]
    r=[(hole,0)]
    for radius,y,z,u in [(.129,-.83,.534,.08),(.12,-.918,.535,.22),(.106,-1.03,.544,.397),(.08,-1.158,.545,.59),(.044,-1.307,.574,.84),(.018,-1.397,.614,.96)]:
        r.append((ring(8,lambda a,i:(-radius*sin(a)+.032*u*u,y,z+radius*cos(a))),u))
    layers(r,'nose')
    cap(r[-1][0],(.035,-1.425,.632),'nose',.96,1)
    # Scarf with a hanging, folded end underneath the left cheek
    rr=[(faceRows[0],.99)]
    for radius,z,t in [(.645,.055,.893),(.721,.009,.74),(.761,-.044,.598),(.765,-.124,.462),(.735,-.205,.319),(.637,-.26,.179),(.488,-.24,.05),(.412,-.21,.0)]:
        rr.append((loop(radius,z,-.047,.994,warp=.016),t))
    for i in range(len(rr)-1):
        a,v=rr[i];b,w=rr[i+1]
        join(a,b,'scarf',v,w,skip=[12,13,14] if 3<=i<5 else [])
    cap(rr[-1][0],(0,0,-.232),'rear',.15,.38)
    p=[rr[k][0][i] for k,i in [(5,12),(4,12),(3,12),(3,13),(3,14),(3,15),(4,15),(5,15),(5,14),(5,13)]]
    strand=[(p,1)]
    for x,y,z,w,d,s,t in [(-.4,-.749,-.133,.212,.095,-.47,.941),(-.412,-.887,-.252,.206,.091,-.28,.812),(-.384,-.928,-.476,.17,.076,-.058,.63),(-.324,-1.009,-.728,.18,.082,-.12,.345),(-.297,-1.106,-.871,.197,.085,-.08,.166),(-.282,-1.155,-.96,.204,.081,-.042,.047),(-.277,-1.157,-1,.176,.052,-.027,.006)]:
        theta=1.03 if t>.9 else (.65 if t>.8 else .28)
        strand.append((ring(10,lambda a,i:(x+w*sin(a+.945)-.22*d*cos(a+.945)*sin(theta),y-d*cos(a+.945)*cos(theta)+s*w*sin(a+.945),z+d*sin(theta)*cos(a+.945)-.016*sin(a+.945))),t))
    strand=[(q[2:]+q[:2],t) for q,t in strand]
    layers(strand,'tail')
    cap(strand[-1][0],(-.282,-1.145,-1.031),'tail',.006,0)
    part=1
    r=[(faceRows[-1],0)]
    for rad,z,v,x,warp in [(.7,1.16,.067,0,0),(.873,1.167,.1,0,.013),(.933,1.202,.137,0,.025),(.94,1.255,.165,0,.031),(.898,1.295,.192,0,.022),(.77,1.285,.225,0,.01),(.606,1.274,.26,0,0),(.592,1.3,.284,0,0),(.585,1.507,.43,-.015,0),(.567,1.536,.46,-.019,0),(.552,1.596,.47,-.026,0),(.56,1.783,.56,-.045,0),(.618,2.024,.686,-.073,0),(.629,2.116,.724,-.084,0),(.602,2.181,.769,-.09,0),(.568,2.197,.805,-.09,0),(.49,2.259,.898,-.09,0),(.31,2.302,.94,-.09,0)]:
        if v>.85:
            part=0
        join(r[-1][0],(a:=loop(rad,z,.118,x=x,warp=warp)),'hat',r[-1][1],v,rep=1)
        r.append((a,v))
    cap(a,(-.084,0,2.322),'hat',.94,1)
def ball():
    import field
    global part
    N=64;M=40
    v,u=np.mgrid[1:M,0:N].astype(float)
    x,y,z,f,d=field.field(u/N,v/M)
    xyz=np.stack([x,y,z],axis=-1)*(1+f[:,:,None])
    cuts={}
    for i,j,w,l,t in field.STUCK:
        # Three consecutive quads are replaced by a curled leaf or a broken sprig.
        for k in range(3):cuts.setdefault(j,[]).append(i+k)
        p=np.array(list(xyz[j-1,i:i+4])+list(xyz[j,i:i+4][::-1]))
        n=p.mean(axis=0);n/=np.linalg.norm(n)
        rt=p[3]-p[0];rt/=np.linalg.norm(rt)
        up=np.cross(n,rt)
        a=((-1)**i)*(.102+.035*(j%3))
        for k in range(8):
            dx=np.dot(p[k],rt);dy=np.dot(p[k],up)
            p[k]+=up*(a*dx)-rt*(a*dy)
            p[k]-=.012*n
            if t=="leaf":p[k]+=up*([.021,-.026,-.019,.022][k if k<4 else 7-k])*(1 if k<4 else -1)
        xyz[j-1,i:i+4]=p[:4];xyz[j,i:i+4]=p[4:][::-1]
        part=1
        m=p.mean(axis=0)
        if t=='leaf':
            q=p.copy()
            for k in range(8):
                r=k if k<4 else 7-k
                q[k]=m+(p[k]-m)*[.93,.88,.79,.93][r]+n*[.028,.061,.065,.033][r]+up*(.003 if k<4 else -.003)
            join(p,q,'leaf',0,.143)
            for k in range(3):
                face([q[k],q[k+1],q[6-k],q[7-k]],'leaf',[(0,k/3),(0,(k+1)/3),(1,(k+1)/3),(1,k/3)])
        else:
            mid=m+.008*n
            q=mid+(p-m)*.84+n*.034
            join(p,q,'twig',.66,.89)
            for k in range(3):
                face([q[k],q[k+1],q[6-k],q[7-k]],'twig',[(.23,.63+.09*k),(.23,.72+.09*k),(.62,.72+.09*k),(.62,.63+.09*k)])
    part=0
    for j in range(2,M-2):
        join(xyz[j-1],xyz[j],'ball',j/M,(j+1)/M,skip=cuts.get(j,[]))
    for j in [0,1]:
        end=xyz[-j][::2]
        bridge(xyz[-3*j+1],end,'ball',.05+.90*j,.025+.95*j)
        cap(end,(0,0,2*j-1),'ball',.025+.95*j,j)
def pine():
    def crown(r,z,twist,scallop,sway=0,bend=0,cx=0):
        def pt(t,i):
            t+=twist
            k=.5+.5*cos(i*pi/2+pi)
            R=r*(1+scallop*(.204*k-.118+.036*sin(t*3+z)+.032*sin(7*t+.6)))
            Z=z+scallop*(.13-.28*k+.081*sin(3*t+z)+.07*sin(5*t+3*z))
            return (cx+R*sin(t),sway-R*cos(t),Z+R*bend*sin(t))
        return ring(24,pt)
    prev=crown(.535,-.8,0,.18)[::2]
    cap(prev,(0,0,-.804),'twig',.08,.17)
    for r,z,t,w in [(.39,.021,.08,.15),(.36,.56,.15,.244)]:
        q=crown(r,z,.02,.115)[::2]
        join(prev,q,'twig',t,w,rep=3);prev=q
    # Each skirt widens in a sequence of lobes. The edges cast a cool occlusion stripe.
    for k,(z,r,h,az) in enumerate([(.63,1.915,1.33,0),(1.93,1.546,1.27,.37),(3.13,1.153,1.128,.79)]):
        y0=0
        for dr,dz,amp,y in [(.736,.072,.66,.21),(.936,.004,1.02,.362),(1,.174,1,.478),(.903,.407,.74,.633),(.639,.578,.39,.783),(.476,.946,.088,.98)]:
            if k==2 and y>.78:break
            a=crown(dr*r,z+dz*h,az+.17*dz,amp,.032*k,.015*(k-1),-.024*k)
            if len(prev)==12:bridge(a,prev,'pine',y,0)
            elif k==2 and y>.62:join(prev,a,'snow',.015,.485,rep=3)
            else:join(prev,a,'pine',y0,y,rep=3)
            prev=a;y0=y
    for r,z,cx,tilt,v in [(.594,4.186,-.021,.06,.64),(.465,4.682,.075,.01,.71),(.36,4.912,.201,-.42,.79),(.193,5.038,.371,-.95,.841),(.041,5.095,.631,-4,.914),(-.061,5.026,.758,1.64,.97)]:
        q=crown(r,z,1,.06,.06,tilt,cx)[::2]
        if v>.89:
            q=ring(12,lambda a,i:(cx+r*sin(a),.06-(.163 if v<.94 else .118)*cos(a),z+tilt*r*sin(a)))
        if len(prev)==24:bridge(prev,q,'snow',.485,.64)
        else:join(prev,q,'snow',v-.13,v,rep=2)
        prev=q
    cap(prev,(.827,.053,4.894),'snow',.9,1)
def rock():
    N=20
    rows=[]
    for r,z,v,amp,cx in [(.76,-.474,0,0,-.02),(.91,-.275,.114,0,0),(.979,.009,.238,.28,0),(.937,.153,.32,.73,0),(.88,.239,.357,.84,0),(.845,.304,.396,.969,0),(.794,.395,.433,.93,-.008),(.851,.527,.476,.62,-.01),(.856,.717,.551,.06,0),(.754,.938,.654,0,-.051),(.716,1.019,.696,0,-.072),(.765,1.081,.739,0,-.076),(.719,1.169,.79,0,-.081),(.587,1.278,.854,0,-.035),(.404,1.382,.92,0,.005),(.223,1.419,.977,0,.049)]:
        def pt(t,i):
            b=exp(-((i-4)/1.56)**2)
            m=amp*(.082+.236*b)
            k=abs(sin(t))**3.47+abs(cos(t))**3.47
            rt=r*k**(-.213)*(1+.064*sin(3*t+1.32*v)+.027*sin(6*t-3*v)+.027*cos(9*t+.44))+m*b
            zz=z+.147*sin(t-.4)*sin(pi*v)**2+.127*sin(3*t+.1)*sin(2.4*v)**2+.03*sin(t*9+2)*sin(v*pi)
            zz-=exp(-((v-.725)/.083)**2)*(.061*sin(7*t+1.2)+.039*cos(10*t))
            return (cx+rt*sin(t),-.885*rt*cos(t),zz)
        rows.append((ring(N,pt),v))
    layers(rows,'rock')
    cap(rows[-1][0],(.058,0,1.447),'rock',.977,1)
    cap(rows[0][0],(0,0,-.48),'rock',0,.03)
def twig():
    def stem(x,z,r):
        return ring(10,lambda a,i:(x+r*sin(a),-.89*r*cos(a)+.011*sin(12*z),z))
    rows=[]
    for x,z,r,v in [(.004,-.075,.071,.041),(.001,-.039,.087,.083),(-.024,.36,.067,.143),(.03,.753,.056,.205),(-.017,.954,.074,.306),(-.022,1.001,.113,.347),(-.024,1.096,.125,.463),(-.022,1.211,.106,.583),(-.023,1.247,.081,.629),(-.017,1.38,.059,.708),(-.013,1.56,.044,.796),(.009,1.715,.055,.896),(.01,1.74,.04,.945)]:
        rows.append((stem(x,z,r),v))
    for k,((a,v),(b,w)) in enumerate(zip(rows,rows[1:])):
        join(a,b,'twig',v,w,skip=[1,2,3,6,7,8] if k==8 else [])
    cap(rows[0][0],(0,0,-.075),'twig',.041,.005)
    cap(rows[-1][0],(.01,-.01,1.744),'twig',.945,1)
    for side,i in [(-1,1),(1,6)]:
        a=rows[8][0][i:i+4]+rows[9][0][i:i+4][::-1]
        # lower arc, then upper arc in the opposite direction
        for x,z,rad,v in [(.127,1.351,.049,.688),(.298,1.517,.047,.897),(.32,1.538,.035,.945)]:
            a0=1.965
            b=ring(8,lambda a,j:(-.016+side*(x+.686*rad*cos(a+a0)),side*rad*sin(a+a0),z+.031*side-.73*rad*cos(a+a0)))
            join(a,b,'twig',v-.048,v);a=b
        cap(b,np.mean(b,axis=0),'twig',.945,1)
def house(variant):
    global part
    part=1
    roof='roof'+str(variant)
    X=[-2.17,-2.01,-.87,-.75,.75,.87,2.01,2.17]
    Y=[-2,-1.51,-.98,-.47,-.07,.36,.746,1.132,2]
    Z=[.37,1.02,2.36,2.60]
    g=[0,.195,.436,.75,.87,1.25,1.63,2.01,2.17,2.485,2.793]
    zline=[4.66,4.589,4.326,4.017,3.896,3.495,3.104,2.726,2.6,2.408,2.48]
    RX=[-x for x in g[:0:-1]]+g;RY=[-2.45]+Y+[2.45]
    def attic(x,y):return (x,y,zline[g.index(abs(x))])
    def perimeter(xx,yy,fn):
        return ([fn(x,yy[0]) for x in xx[:-1]]+[fn(xx[-1],y) for y in yy[:-1]]+
                [fn(x,yy[-1]) for x in xx[:0:-1]]+[fn(xx[0],y) for y in yy[:0:-1]])
    # Plinth is continuous with the walls and steps out under the door
    def footing(s,z,step):
        def corner(x,y):
            r=1-.028*(s!=1 and abs(x)==X[-1] and abs(y)==2)
            return (x*s*r,y*s*r-(step if abs(x)<.8 and y==-2 else 0),z)
        return perimeter(X,Y,corner)
    bottom=footing(1.092,-.6,.57)
    cap(bottom,(0,0,-.6),'stone',.015,.35)
    last=bottom
    for s,z,w,v,h in [(1.106,.229,.608,.02,.834),(1.085,.332,.569,.834,.973),(1,.37,0,.72,.92)]:
        a=footing(s,z,w)
        for k in range(4):
            L=[0,7,15,22,30]
            p=L[k];q=L[k+1]
            for i in range(p,q):
                ax=k%2
                def stoneu(j):return (last[j%30][ax]/4.92+.5) if k%2==0 else (last[j%30][ax]+2.96)/5.31
                l,r=stoneu(i),stoneu(i+1)
                face([last[i],at(last,i+1),at(a,i+1),a[i]],'stone',[(l,v),(r,v),(r,h),(l,h)])

        last=a
    def proj(points,side=0):
        face(points,'front' if side==0 else 'back',[(.5+p[0 if side<=1 else 1]/4.34,(p[2]-.37)/4.29) for p in points])
    def window(x):
        global part
        def point(i,j,d=0):return (x+i*1.14,-2-d,1.69+j*1.34)
        def tile(ps):
            face(ps,'window',[(.5+(a-x)/1.14,.5+(c-1.69)/1.34) for a,b,c in ps])
        # Extrude a frame with a shallow bevel, reserve the sill for a cushion of snow
        def rect(w,low,hi,d):
            return [point(-w,low,d),point(w,low,d),point(w,hi,d),point(-w,hi,d)]
        a=rect(.5,-.5,.5,0)
        for w,l,h,d in [(.483,-.492,.482,.098),(.447,-.46,.446,.139),(.354,-.315,.364,.14),(.341,-.302,.353,.097)]:
            b=rect(w,l,h,d)
            for k in range(4):
                if k==0 and w==.354:continue
                tile([a[k],at(a,k+1),at(b,k+1),b[k]])
            if w==.354:gap=[a[0],a[1],b[1],b[0]]
            a=b
        part=2
        tile(a)
        part=0
        # Snow sill, bevelled across the front
        b=[point(i,j,.296) for i,j in [(-.49,-.488),(.49,-.488),(.49,-.332),(-.49,-.332)]]
        join(gap,b,'snow',.084,.535)
        c=[point(i,j,.37) for i,j in [(-.425,-.466),(.425,-.466),(.425,-.36),(-.425,-.36)]]
        join(b,c,'snow',.486,.85)
        face(c,'snow',[(.06,.54),(.94,.54),(.94,.85),(.06,.85)])
        part=1
    for side in range(4):
        # Both gables and the returns meet along the corner timbers
        xx=X if side<2 else Y
        def wall(x,z):
            if side<2:return (x,(-2 if side==0 else 2),z)
            return ((-2.17 if side==2 else 2.17),x,z)
        for i,x in enumerate(xx[:-1]):
            r=xx[i+1]
            for j,z in enumerate(Z[:-1]):
                h=Z[j+1]
                ps=[wall(x,z),wall(r,z),wall(r,h),wall(x,h)]
                if side==0 and i==3 and j<2:
                    # split jambs only at wall-height boundaries
                    def dp(x,z):
                        dd=.094*(abs(x)>.7)+.018
                        return (x,-2-dd,z)
                    a,b,c,d=dp(x,z),dp(r,z),dp(r,h),dp(x,h)
                    def door(p):
                        face(p,'door'+str(variant),[(.5+q[0]/1.5,(q[2]-.37)/1.99) for q in p])
                    for k in (1,3,2 if j else 0):
                        q=[a,b,c,d]
                        face([ps[k],at(ps,k+1),at(q,k+1),q[k]],'twig',[(.18,.69),(.82,.69),(.82,.816),(.18,.816)])
                    door([a,b,c,d])
                elif side==0 and i in (1,5) and j==1:window((x+r)*.5)
                else:proj(ps,side)
        if side>=2:continue
        y=-2 if not side else 2
        def top(x):return attic(x,y)
        for sign in [-1,1]:
            for k in [3,4,7]:
                r={3:4,4:7,7:8}[k]
                p=[wall(sign*g[k],2.6),wall(sign*g[r],2.6)]+[top(sign*g[i]) for i in range(r,k-1,-1) if i!=8]
                for j in range(1,len(p)-1):proj([p[0],p[j],p[j+1]],side)
        rim=[wall(-.75,2.6),wall(.75,2.6)]+[top(x) for x in RX[13:6:-1]]
        center=(0,y,3.537)
        if side:
            for i,p in enumerate(rim):proj([p,at(rim,i+1),center],side)
        else:
            # angular subdivision of porthole reveal
            angles=[-2.1416,-1.,-.19,.484,.966,pi*.5,pi-.966,pi-.484,pi+.19]
            for r,d in [(.464,.017),(.41,.141),(.352,.145),(.339,.103)]:
                q=[(r*cos(t),-2-d,3.537+r*sin(t)) for t in angles]
                for i,p in enumerate(rim):proj([p,at(rim,i+1),at(q,i+1),q[i]])
                rim=q
            part=2
            for i,p in enumerate(rim):proj([p,at(rim,i+1),(0,-2.103,3.537)])
            part=1
    # The underside only exists on the overhang. Icicles grow out of the eaves.
    for i,x in enumerate(RX[:-1]):
        for j,y in enumerate(RY[:-1]):
            if 2<=i<18 and 1<=j<9:continue
            p=[attic(x,y),attic(RX[i+1],y),attic(RX[i+1],RY[j+1]),attic(x,RY[j+1])]
            if i in (0,19) and j in (0,2,4,7,9):
                mid=np.mean(p,0)
                q=[tuple(mid+(a-mid)*.6+[0,0,-.086]) for a in p]
                join(p,q,roof,.06,.18)
                part=0
                cap(q,mid+[0,0,-[.38,.626,.49,.72,.324][[0,2,4,7,9].index(j)]],'snow',.11,.75)
                part=1
            else:face(p,roof,[(.07,.01),(.37,.01),(.37,.124),(.07,.124)])
    # Shaped fascia and a rolling cover of snow with a low shadow line.
    p=perimeter(RX,RY,attic)
    def roll(x,y,dx,dy,z,noise=0):
        h=attic(x,y)[-1]
        wav=.087*cos(x*6.6+2.2*y)+.061*sin(11*x+8*y)+.05*sin(x*17+12*y)
        r=abs(x)/2.793;s=abs(y)/2.45
        return (x+dx*r**3*np.sign(x),y+dy*s**3*np.sign(y),h+z+noise*wav+.13*(r**2)-.02*cos(x*3+y*2))
    for dx,dy,z,a,v,w in [(.101,.051,.069,0,0,.193),(.113,.054,.308,.05,.193,.69),(.094,.034,.391,.12,.69,.99)]:
        q=perimeter(RX,RY,lambda x,y:roll(x,y,dx,dy,z,a))
        for k in range(4):
            l=(0,20,30,50,60)
            join((p+[p[0]])[l[k]:l[k+1]+1],(q+[q[0]])[l[k]:l[k+1]+1],roof,v,w,closed=False)
        p=q
    part=0
    for dx,dy,z,a,v,w in [(.146,.161,.416,1.026,.04,.242),(.155,.189,.578,1.248,.242,.468),(.038,.117,.711,.879,.468,.766),(-.095,-.069,.733,.39,.766,.884)]:
        q=perimeter(RX,RY,lambda x,y:roll(x,y,dx,dy,z,a))
        join(p,q,'snow',v,w,rep=4)
        p=q
    def snowpt(x,y):
        return roll(x,y,-.095,-.069,.733,.39)
    for i,x in enumerate(RX[:-1]):
        for j,y in enumerate(RY[:-1]):
            if i in (4,5) and j in (6,7):continue
            a=[snowpt(x,y),snowpt(RX[i+1],y),snowpt(RX[i+1],RY[j+1]),snowpt(x,RY[j+1])]
            face(a,'snow',[(.5+x/5.71,.757+y/11) for x,y,z in a])
    # socket for the chimney follows the pitch of the roof
    part=1
    p=perimeter(RX[4:7],RY[6:9],snowpt)
    for w,h,v,z in [(.335,5.211,.0,.74),(.416,5.25,.74,.796),(.412,5.456,.796,.967),(.361,5.485,.967,1)]:
        q=perimeter([-w,0,w],[-w,0,w],lambda x,y:(x-1.25,y+.746,h))
        join(p,q,'chim',v,z,rep=2);p=q
    part=0
    for w,z,a,v,b in [(.445,5.534,.047,.024,.36),(.406,5.631,.047,.36,.64),(.246,5.692,.011,.64,.933)]:
        q=perimeter([-w,0,w],[-w,0,w],lambda x,y:(x-1.25,y+.746,z-a*cos(6*x+7*y)))
        join(p,q,'snow',v,b);p=q
    cap(p,(-1.25,.746,5.703),'snow',.92,1)
