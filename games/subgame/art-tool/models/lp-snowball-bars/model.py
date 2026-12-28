from math import sin,cos,pi,atan2,hypot,exp,sqrt
from mathutils import Vector
import bpy,bmesh
from layout import uv
from collections import Counter,defaultdict
from pathlib import Path
from mathutils.bvhtree import BVHTree
TAU=2*pi
H,S,L=0,1,2
# local X is screen-right, D towards the oncoming sled, Z elevation
def mix(a,b,u):return a*(1-u)+b*u
def lerp(a,b,u):return tuple(mix(x,y,u) for x,y in zip(a,b))
def turn(p,i):
    x,d,z=p
    return [(x,d,z),(d,-x,z),(-x,-d,z),(-d,x,z)][i%4]
def face(points,tile,uvs,mat=H):
    ids=[]
    for p in points:
        x,y,z=p
        key=tuple(round(f,6) for f in ((-y*.965,-x,z) if wall_mode else (-x,y,z)))
        if key not in verts:verts[key]=bm.verts.new(key)
        ids.append(verts[key])
    assert len(set(ids))==len(points), (points,tile)
    f=bm.faces.new(ids)
    f.material_index=mat
    f.smooth=True
    for l,(u,v) in zip(f.loops,uvs):
        assert -.0001<=u<=1.0001 and -.0001<=v<=1.0001,(tile,u,v)
        l[tex].uv=uv(tile,u,v)
def quad(a,b,c,d,tile,u=0,U=1,v=0,V=1,mat=H):
    face([a,b,c,d],tile,[(u,v),(U,v),(U,V),(u,V)],mat)
def strip(A,B,tile,v=0,V=1,mat=H,wrap=True,us=None,skip=(),repeat=1):
    n=len(A)
    assert n==len(B)
    for i in range(n if wrap else n-1):
        if i in skip:continue
        j=(i+1)%n
        if us is None:
            m=(n if wrap else n-1)/repeat
            u=(i%m)/m;U=(i%m+1)/m
        else:u,U=us[i:i+2]
        quad(A[i],A[j],B[j],B[i],tile,u,U,v,V,mat)
def cap(p,tile,mat=H,xy=(0,1),margin=.008,flip=False):
    xs,ys=zip(*[(q[xy[0]],q[xy[1]]) for q in p])
    def norm(a,v):
        return margin+(1-2*margin)*(v-min(a))/max(.000001,max(a)-min(a))
    face(p,tile,[(norm(xs,x),norm(ys,y)) for x,y in zip(xs,ys)],mat)
def ring(x,y,z,rx,ry,n,phi=0):
    return [(x+rx*sin(i*TAU/n+phi),y+ry*cos(i*TAU/n+phi),z) for i in range(n)]
def rounded(x,y,z,w,d,b):
    return [(x+u,y+v,z) for u,v in [(-w+b,d),(w-b,d),(w,d-b),(w,-d+b),(w-b,-d),(-w+b,-d),(-w,-d+b),(-w,d-b)]]
def draw(name,atlas,folder):
    global bm,tex,verts,wall_mode
    wall_mode=name=='wall'
    bm=bmesh.new()
    tex=bm.loops.layers.uv.new('UVMap')
    verts={}
    fn={'crate':crate,'fence':fence,'ice':ice,'wall':wall,'arch':arch}[name.removesuffix('Go')]
    fn(name.endswith('Go'))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.faces.index_update()
    bad=[e for e in bm.edges if not e.is_manifold]
    for e in bm.edges:
        if e.calc_length()<.01: print("SHORT",[tuple(round(t,4) for t in v.co) for v in e.verts])
    for e in bad[:4]:print('OPEN', [list(v.co) for v in e.verts])
    tree=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    crossings=[(i,j) for i,j in tree.overlap(tree) if i<j and not (set(bm.faces[i].verts)&set(bm.faces[j].verts))]
    for i,j in crossings[:7]:print('CROSS',[[tuple(round(x,4) for x in v.co) for v in bm.faces[k].verts] for k in (i,j)])
    print('REPORT',name,len(bm.faces),'open',len(bad),'crossings',len(crossings),'min edge',round(min(e.calc_length() for e in bm.edges),5),'parts',Counter(f.material_index for f in bm.faces),flush=True)
    assert not bad and not crossings
    image=bpy.data.images.load(str(atlas))
    for idx,objname,mname in [(S,'soft','wax'),(H,'hard','solid'),(L,'hard-light','lit_shine')]:
        if not any(f.material_index==idx for f in bm.faces):continue
        frag=bm.copy()
        bmesh.ops.delete(frag,geom=[f for f in frag.faces if f.material_index!=idx],context='FACES')
        for f in frag.faces:f.material_index=0
        me=bpy.data.meshes.new('hard.001' if idx==L else objname)
        frag.to_mesh(me)
        frag.free()
        mat=bpy.data.materials.new(mname)
        mat.use_nodes=True
        nt=mat.node_tree
        im=nt.nodes.new('ShaderNodeTexImage')
        im.image=image
        bs=nt.nodes.get('Principled BSDF')
        nt.links.new(im.outputs[0],bs.inputs[0])
        bs.inputs['Roughness'].default_value=.75
        me.materials.append(mat)
        ob=bpy.data.objects.new(objname,me)
        bpy.context.collection.objects.link(ob)
    bm.free()
    bpy.ops.export_scene.gltf(filepath=str(folder/(name+'.glb')),export_format='GLB',export_yup=True,export_image_format='AUTO',export_normals=True,export_texcoords=True,export_tangents=False,export_animations=False,export_cameras=False,export_lights=False,export_morph=False,export_draco_mesh_compression_enable=False)

    # Blender 5.1 emits a sampler reference per material. All of these
    # are identical and can share the same glTF texture record as well.
    import struct,json
    path=folder/(name+'.glb')
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+n])
    assert all(t==g['textures'][0] for t in g['textures'])
    g['textures']=g['textures'][:1]
    for mat in g['materials']:mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    path.write_bytes(data[:8]+struct.pack('<II',len(data)-n+len(js),len(js))+b'JSON'+js+data[20+n:])

def crate(go):
    xs=[-.606,-.464,-.402,-.245,-.09,.09,.245,.402,.464,.606]
    zs=[-.04,.002,.14,.174,.204,.36,.52,.68,.836,.867,.898,1.005,1.066]
    bot,top=[],[]
    for k in range(4):
        grid=[]
        tile='brace' if k else 'box'
        for j,z in enumerate(zs):
            row=[]
            for i,x in enumerate(xs):
                p=abs(x)
                depth=.603 if p<=.402 else .62 if p<.45 else .653
                if j in [0,1,2,10,11,12]:
                    depth=(.648 if p<=.402 else .674)-(.029 if j==0 else .045 if j==12 else .029 if j==11 else 0)
                if j in [3,9]:depth=max(depth,.638)
                if p>.49:depth-=.014
                adj=0 if p>.402 or j in [0,12] else .005*sin(x*5+j*.22+k*2)
                # sides of the proud, chamfered corner feet
                row.append(turn((x,depth,z+adj),k))
            grid.append(row)
        bot+=grid[0]
        top+=grid[-1]
        def coord(i,j):return (.5+xs[i]/1.32,(zs[j]+.04)/1.106)
        for j in range(len(zs)-1):
            for i in range(len(xs)-1):
                if k==0 and 2<=i<7 and 4<=j<8:continue
                u,v=coord(i,j);U,V=coord(i+1,j+1)
                quad(grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i],tile,u,U,v,V)
            v,V=(zs[j]+.04)/1.106,(zs[j+1]+.04)/1.106
            a=grid[j][-1];b=grid[j+1][-1]
            def nex(q):
                x,d,z=turn(q,-k)
                return turn((-x,d,z),k+1)
            quad(a,nex(a),nex(b),b,tile,.957,.996,v,V)
        if k==0:
            ij=[(i,4) for i in range(2,7)]+[(7,j) for j in range(4,8)]+[(i,8) for i in range(7,2,-1)]+[(2,j) for j in range(8,4,-1)]
            p=[grid[j][i] for i,j in ij]
            # project to circular opening, then turn over the brass bezel
            ang=[-pi*.778+TAU*i/len(p) for i in range(len(p))]
            q=[(.288*cos(t),.603,.522+.288*sin(t)) for t in ang]
            def project(p):return (.5+p[0]/1.32,(p[2]+.04)/1.106)
            for i in range(len(p)):
                ps=[p[i-1],p[i],q[i],q[i-1]]
                face(ps,tile,list(map(project,ps)))
            p=q
            for r,d,v,V in [(.293,.686,.01,.36),(.287,.712,.36,.8)]:
                q=[(r*cos(t),d,.522+r*sin(t)) for t in ang]
                strip(p,q,'brass',v,V)
                p=q
            b='go' if go else 'stop'
            for r,d,u,U in [(.251,.728,1,.86),(.207,.734,.86,.72)]:
                q=[(r*cos(t),d,.522+r*sin(t)) for t in ang]
                for i in range(len(p)):
                    face([p[i-1],p[i],q[i],q[i-1]],b,[(.5+.5*t*cos(ang[j]),.5+.5*t*sin(ang[j])) for t,j in [(u,i-1),(u,i),(U,i),(U,i-1)]])
                p=q
            if go:
                mask=[(.3*cos(t),.3*sin(t)) for t in ang]
            else:
                half=[(-.274,-.102),(-.168,-.102),(-.057,-.102),(.057,-.102),(.168,-.102),(.274,-.102),(.313,-.087),(.322,0),(.313,.087)]
                mask=half+[(-u,-v) for u,v in half]
            q=[(u*.575,.735,.522+v*.575) for u,v in mask]
            def enamel(u):return (.5+u[0]/.575,.5+(u[2]-.522)/.575)
            for i in range(len(q)):
                ps=[p[i-1],p[i],q[i],q[i-1]]
                face(ps,b,list(map(enamel,ps)))
            face(q,b,list(map(enamel,q)),L)
    cap(bot,'boards')
    n=48
    p=top
    # Vary the height of the curled edge with overlapping, uneven lobes.
    # A soft notch at each corner opens up the fastener beneath it.
    layers=[(.679,1.063,1,0,.043),(.689,1.092,.97,.043,.177),
            (.69,1.178,.75,.177,.34),(.657,1.273,.44,.34,.57),
            (.548,1.336,.17,.57,.743),(.327,1.353,.07,.743,.91)]
    for l,(radius,h,w,v,V) in enumerate(layers):
        row=[]
        for i in range(n):
            u=TAU*(i+.5)/n
            wave=.029*sin(10*u+.72)+.017*cos(13*u+.15)-.096*max(0,cos(7*u+1.64))**2.7-.028*max(0,cos(4*u+.1))**2
            t=(i%12-5.5)/5.5
            wave*=1-.65*abs(t)**3
            a=t*(.613 if l<3 else .603-.022*(l-3))
            r=radius+.003*sin(11*u)-(.014+.006*l)*abs(t)**9
            row.append(turn((a*radius/.673,r,h+wave*w+(.013*sin(6*u) if l>2 else 0)),i//12))
        if l==0:bridge(p,row,'snow',v,V,S)
        else:strip(p,row,'snow',v,V,S,repeat=2)
        p=row
    c=(0,0,1.369)
    for i in range(n):
        ps=[p[i-1],p[i],c]
        face(ps,'powder',[(.5+x,.5+y) for x,y,z in ps],S)


def bridge(p,q,tile,v,V,mat=H):
    """Connect concentric rims of different valences, sweeping by index."""
    n,m=len(p),len(q)
    i=j=0
    while i<n or j<m:
        a,b=(i+1)*m,(j+1)*n
        ps=[p[i%n]];us=[(i/n,v)]
        if a<=b:
            i+=1;ps.append(p[i%n]);us.append((i/n,v))
        if b<=a:
            j+=1;ps.append(q[j%m]);us.append((j/m,V))
        ps.append(q[(j-(b<=a))%m]);us.append(((j-(b<=a))/m,V))
        face(ps,tile,us,mat)

def flag(p,x,y,top,go,phase=0):
    # The hoist is let directly into a socket in the turned mast.
    z0=p[0][2]
    def mast(h,r):return ring(x,y,h,r,r,6)
    q=mast(z0+.042,.057)
    strip(p,q,'gold',.2,.8)
    bottom=top-(.975 if go else 1.03)
    q1=mast(bottom,.043)
    assert bottom>z0+.05
    strip(q,q1,'pole',.01,.62)
    q2=mast(top-.197,.043)
    strip(q1,q2,'pole',.62,.985,skip=[4])
    last=q2
    for h,r,v,w in [(-.143,.055,.15,.26),(-.115,.094,.26,.52),(-.038,.076,.52,.74),(0,.036,.74,1)]:
        q=mast(top+h,r)
        strip(last,q,'gold',v,w)
        last=q
    cap(q,'gold')
    tile='green' if go else 'red'
    A=[q1[5],q1[4],q2[4],q2[5]]
    u=0
    for t in ([.22,.46,.71,1] if go else [.22,.47,.69,.982]):
        def point(t,s,side):
            wave=.12*sin(t*6.65+phase)*sin(t*2.7)
            depth=y+wave+side*.019
            f=1-t*.965 if go else 1-t*.21
            z=(top-.197+bottom)*.5+(s-.5)*f*(top-.197-bottom)+.045*sin(t*6.1+.1+phase)-t*.067
            return (x-.03724-t*(1.035 if go else .817),depth,z)
        B=[point(t,0,1),point(t,0,-1),point(t,1,-1),point(t,1,1)]
        for j in [0,2]:
            quad(A[j],B[j],B[j+1],A[j+1],tile,u,t,1 if j else 0,.935 if j else .065,L)
        if not go and t>.9:
            E=[point(.745,.49,1),point(.745,.49,-1)]
            for j in range(2):
                J=3-j
                face([A[j],B[j],E[j],B[J],A[J]],tile,[(u,0),(t,0),(.745,.49),(t,1),(u,1)],L)
            quad(B[0],B[1],E[1],E[0],tile,.945,.98,.02,.49,L)
            quad(E[0],E[1],B[2],B[3],tile,.945,.98,.49,.98,L)
        else:
            for j in range(2):
                J=3-j
                quad(A[j],B[j],B[J],A[J],tile,u,t,0,1,L)
        A=B;u=t
    if go:quad(*B,tile,.95,1,0,1,L)

def fence(go):
    posts=[]
    heights=[-.264,.255,.552,.682,.994,1.115,1.412,1.661]
    for i in range(6):
        x=(i-2.5)*1.392
        def corner(j):
            z=heights[j]
            r=.206+.013*cos(j*.94+i)-(.018 if j==7 else 0)
            dz=.018*sin(2*i+j//2) if j else 0
            return rounded(x+.015*(1-z)*cos(i),-.015,z+dz,r,.181,.052)
        rings=[corner(j) for j in range(8)]
        cap(rings[0],'wood')
        for j,(p,q) in enumerate(zip(rings,rings[1:])):
            v=(heights[j]+.264)/1.925
            V=(heights[j+1]+.264)/1.925
            for k in range(8):
                if j in [1,3,5] and ((k==2 and i<5) or (k==6 and i)):continue
                u,U=[(.072,.928),(.93,1),(.957,.155),(0,.07)][k%4]
                tile='post' if k%4!=2 else 'wood'
                quad(p[k],p[(k+1)%8],q[(k+1)%8],q[k],tile,u,U,v,V)
        posts.append(rings)
        p=rings[-1]
        peak=1.858+.02*cos(3*i)
        for j,(w,d,h,v,V) in enumerate([(.251,.253,1.612,0,.14),(.258,.277,1.75,.14,.45),(.193,.217,peak,.45,.78)]):
            q=rounded(x,-.004,h,w,d,.098 if j<2 else .084)
            q=[(u,b,a+(.037 if j==0 else .025 if j==1 else .007)*sin(2.7*k+2*i)) for k,(u,b,a) in enumerate(q)]
            strip(p,q,'snow',v,V,S)
            p=q
        if i%2:
            q=ring(x,0,peak+.006,.083,.083,6)
            # ring starts at the centre of the front, move the square index by half an edge
            bridge(p,q,'snow',.78,.91,S)
            flag(q,x,0,3.17,go,i*.34)
        else:cap(p,'powder',S)
    for i in range(5):
        for m in range(3):
            j=1+m*2
            r,s=posts[i:i+2]
            A=[r[j][2],r[j][3],r[j+1][3],r[j+1][2]]
            B=[s[j][7],s[j][6],s[j+1][6],s[j+1][7]]
            tile='rail'+str(m)
            p=A
            u=0
            for t in ([.19,.41,.59,.81,1] if m==2 else [.39,.72,1]):
                w=sin(pi*t)
                q=[]
                for k,(a,b) in enumerate(zip(A,B)):
                    x,d,z=lerp(a,b,t)
                    z+=w*(.029*cos(2*i+m)+.014*sin(9*t+i))
                    if m==2 and k>=2:z+=w*(.114+.032*sin(10*t-i))
                    q.append((x,d+w*((1 if d>0 else -1)*(-.019 if m!=2 or k<2 else .026)),z))
                for k in range(2):
                    K=3-k
                    if m!=2:
                        quad(p[k],q[k],q[K],p[K],tile,u,t,0,1)
                    else:
                        def boundary(row,r):
                            return lerp(row[k],row[K],1-.327*sin(pi*r)**.66) if r!=1 else row[K]
                        l,b=boundary(p,u),boundary(q,t)
                        quad(p[k],q[k],b,l,tile,u,t,0,1)
                        if u==0:face([l,b,q[K]],'snow',[(u,.13),(t,.13),(t,.65)],S)
                        elif t==1:face([l,b,p[K]],'snow',[(u,.13),(t,.13),(u,.65)],S)
                        else:quad(l,b,q[K],p[K],'snow',u,t,.13,.65,S)
                quad(p[0],q[0],q[1],p[1],'wood',u,t,0,.44)
                if m==2:quad(p[3],q[3],q[2],p[2],'snow',u,t,.65,.93,S)
                else:quad(p[3],q[3],q[2],p[2],tile,u,t,.85,.978)
                u=t;p=q

def ice(go):
    # Shared recessed arrises at the boundaries between glacier teeth
    tops=[2.42,2.07,2.32,1.97,2.47,2.12]
    def X(i):return (i-3)*1.212
    def raw(i,k,side,level):
        if k in (0,6):
            j=i+(k==6)
            peak=min(tops[max(j-1,0)],tops[min(j,5)])-.246
            return (X(j)+.007*sin(j*5)*level/3,side*[.221,.28,.244,.25][level],[-.211,.117,.59,peak][level])
        t=[0,.118,.345,.512,.701,.89,1][k]
        z=[-.211,.128,.596,tops[i]-.297][level]
        u=i*2+side+k*5
        dx=.039*sin(u)+level*.013*sin(i*3+side)
        if level in (1,2):z+=.13*sin(u+level)
        elif level==3:z+=.032*sin(u*.33)+.014*cos(k*3)
        d=[.361,.401,.409,.387][level]+.014*sin(u+level)
        if k==1 or k==5:d-=.04
        if side==1 and level in [0,1]:
            d+=[.005,.05,.386,.085,.012][(k-1+(i%3-1))%5]*(1 if level==1 else .85)
        return (mix(X(i),X(i+1),t)+dx,side*d,z)
    bot=[]
    for i,h in enumerate(tops):
        rim=[]
        for side in [1,-1]:
            tile='ice'+str((i*2+i//3+(side<0))%3)
            us=[0,.085,.303,.507,.722,.922,1]
            def co(k,j):return raw(i,k,side,j)
            for j,(v,V) in enumerate([(0,.123),(.123,.36),(.36,1)]):
                for k in range(6):
                    p,q,r,s=co(k,j),co(k+1,j),co(k+1,j+1),co(k,j+1)
                    u,U=us[k:k+2]
                    if side==1 and j==2 and k in ((1,2) if tile=='ice1' else (3,4)):
                        # inlaid reflector cut flush into the facet
                        shape=[(.054,.105),(.351,.105),(.963,.771),(.68,.771)]
                        if k in (1,4):shape=[(.106,.043),(.293,.043),(.705,.448),(.517,.448)]
                        h0,wave=[(.07,.78),(-.026,.87),(.123,.65),(.014,1.06),(.106,.85),(.051,.99)][i]
                        shape=[(a,h0+b*wave) for a,b in shape]
                        if tile=='ice1':shape=[(1-a,b) for a,b in [shape[1],shape[0],shape[3],shape[2]]]
                        inner=[lerp(lerp(p,q,a),lerp(s,r,a),b) for a,b in shape]
                        uv0=[(u,v),(U,v),(U,V),(u,V)]
                        uv1=[(mix(u,U,a),mix(v,V,b)) for a,b in shape]
                        for m in range(4):
                            face([[p,q,r,s][m-1],[p,q,r,s][m],inner[m],inner[m-1]],tile,[uv0[m-1],uv0[m],uv1[m],uv1[m-1]])
                        quad(*inner,'snow',.2,.7,.131 if k in (1,4) else .185,.565+.063*sin(i),L)
                    else:quad(p,q,r,s,tile,u,U,v,V)
            rim.extend([co(k,3) for k in (range(7) if side>0 else range(6,-1,-1))])
        bot+= [raw(i,k,1,0) for k in range(6)]
        if i in [0,5]:
            k=0 if not i else 6
            for j,(v,V) in enumerate([(0,.14),(.14,.36),(.36,1)]):
                quad(raw(i,k,1,j),raw(i,k,-1,j),raw(i,k,-1,j+1),raw(i,k,1,j+1),'edge',0,1,v,V)
        x=X(i)+.606
        p=rim
        for j,(w,d,z,v,V) in enumerate([(.57,.43,h-.246,0,.115),(.576,.434,h-.129,.115,.338),(.524,.391,h-.038,.338,.622),(.401,.291,h-.01,.622,.79)]):
            q=[]
            for k in range(14):
                side=1 if k<7 else -1
                l=k if k<7 else 13-k
                dx=w*[-1,-.805,-.44,-.1,.39,.805,1][l]
                b=d*[.54,.86,1,1,.99,.83,.54][l]
                wave=.04*sin(k*2.1+i*3.4)+.036*sin(k*1.65+i*3)
                a=z+wave*[1,.75,.4,.21][j]
                if j==0:a=max(a,rim[k][2]+.028)
                else:a=max(a,p[k][2]+.021)
                if j==0 and (l==0 or l==6):a=max(a,rim[k][2]+.034)
                dx+=.008*sin(i+k) if l not in [0,6] else 0
                q.append((x+dx,side*b,a))
            strip(p,q,'snow',v,V,S)
            p=q
        if i in [1,3,5]:
            q=ring(x,0,h,.093,.093,6)
            bridge(p[3:]+p[:3],q,'snow',.79,.91,S)
            flag(q,x,0,3.72,go,i*.34)
        else:cap(p,'powder',S)
    cap(bot+[raw(5,6,1,0),raw(5,6,-1,0)]+[raw(i,k,-1,0) for i in reversed(range(6)) for k in reversed(range(6))],'edge')

def wall(go):
    # Each stone is a relief patch in a continuous staggered masonry bond.
    from random import Random
    rand=Random(22)
    heights=[-.25,.222,.677,1.112,1.536]
    def size(k):return (3.469,.503) if k%2==0 else (.503,3.469)
    divs={}
    for k in range(4):
        for j in range(4):
            n=(6-j%2) if not k%2 else 1+j%2
            divs[k,j]=[0]+[(i+rand.uniform(-.095,.095))/n for i in range(1,n)]+[1]
    def edge(k,j):return sorted(set(divs.get((k,j-1),[])+divs.get((k,j),[])))
    def corner(k,t,j):
        w,d=size(k)
        x,y,z=turn(((t*2-1)*w,d,heights[j]),k)
        return (x,y,z+(.016*sin(x*5+y*2+j*7) if j else 0))
    def patch(k,j,t0,t1):
        w,d=size(k)
        lo=heights[j];hi=heights[j+1]
        tile='rock'+str(rand.randrange(4))
        # trace from bottom left, around local perimeter, CCW
        lower=[t for t in edge(k,j) if t0<=t<=t1]
        upper=[t for t in edge(k,j+1) if t0<=t<=t1][::-1]
        P=[corner(k,t,j) for t in lower]+[corner(k,t,j+1) for t in upper]
        pu=[((t-t0)/(t1-t0),0) for t in lower]+[((t-t0)/(t1-t0),1) for t in upper]
        stretch=(hi-lo)/(2*w*(t1-t0))
        R=[rand.uniform(.115,.29) for _ in range(8)]
        st=[(R[0]*stretch,.05),(1-R[1]*stretch,.05),(.971,R[2]),(.971,1-R[3]),(1-R[4]*stretch,.95),(R[5]*stretch,.95),(.029,1-R[6]),(.029,R[7])]
        st=[(u+rand.uniform(-.012,.012)*stretch,v+rand.uniform(-.014,.014)) for u,v in st]
        def local(u,v,D):
            pt=lerp(corner(k,mix(t0,t1,u),j),corner(k,mix(t0,t1,u),j+1),v)
            return turn((turn(pt,-k)[0],d+D,pt[2]),k)
        Q=[local(u,v,.042+rand.uniform(-.009,.012)) for u,v in st]
        # connect horizontal sections to a bevel that clips each corner
        a=len(lower)
        def connector(indices,i):
            ps=[P[t] for t in indices]+[Q[i+1],Q[i]]
            ts=[pu[t] for t in indices]+[st[i+1],st[i]]
            face(ps,tile,ts)
        connector(range(a),0)
        connector(range(a,len(P)),4)
        for idx,i in [(0,7),(a-1,1),(a,3),(-1,5)]:
            face([P[idx],Q[i],Q[(i+1)%8]],tile,[pu[idx],st[i],st[(i+1)%8]])
        for m,n,i in [(a-1,a,2),(-1,0,6)]:
            face([P[m],P[n],Q[i+1],Q[i]],tile,[pu[m],pu[n],st[i+1],st[i]])
        h=rand.uniform(.069,.106)
        new=[(.5+(u-.5)*(1-.28*stretch),.5+(v-.5)*.738) for u,v in st]
        R=[local(u,v,h+rand.uniform(-.019,.019)) for u,v in new]
        for i in range(8):
            face([Q[i-1],Q[i],R[i],R[i-1]],tile,[st[i-1],st[i],new[i],new[i-1]])
        C=local(.49,.56,h+.013)
        for i in range(8):
            face([R[i-1],R[i],C],tile,[new[i-1],new[i],(.49,.56)])
    for k in range(4):
        for j in range(4):
            ts=divs[k,j]
            for t0,t1 in zip(ts,ts[1:]):patch(k,j,t0,t1)
    bot=[corner(k,t,0) for k in range(4) for t in edge(k,0)[:-1]]
    cap(bot,'rock3')
    p=[corner(k,t,4) for k in range(4) for t in edge(k,4)[:-1]]
    # oversailing irregular snow cornice with a hollow for a brass-collared marker
    N=36
    def band(width,depth,z,l):
        pts=[]
        for k in range(4):
            w,d=(width,depth) if k%2==0 else (depth,width)
            m=6 if k%2 else N
            for i in range(m):
                u=i/m
                x=(2*u-1)*w
                b=d-.069*abs(2*u-1)**(8 if k%2 else 49)
                x*=1-.069/w*abs(2*u-1)**(8 if k%2 else 49)
                j=len(pts)
                t=TAU*j/(2*N+12)
                wave=.033*sin(t*12+.2)+.029*cos(18*t)-.14*max(0,cos(8*t+1))**5-.066*max(0,sin(14*t))**4
                if l:b+=.014*sin(21*t)+.013*sin(8*t)
                pts.append(turn((x,b,z+wave*l+.015*cos(7*t)),k))
        return pts
    q=[(x,d,1.574) for x,d,z in band(3.514,.554,1.574,0)]
    # join the uneven tessellations by their distance along each edge
    offset=0
    for k in range(4):
        m=6 if k%2 else N
        ts=edge(k,4)
        i=j=0
        while j<m or i<len(ts)-1:
            f=ts[i+1] if i<len(ts)-1 else 2
            g=(j+1)/m if j<m else 2
            P=[corner(k,ts[i],4)]
            st=[(ts[i],0)]
            if f<=g+.015:
                i+=1;P.append(corner(k,ts[i],4));st.append((ts[i],0))
            if g<=f+.015:
                P.append(q[(offset+j+1)%len(q)]);st.append((g,.091))
            P.append(q[(offset+j)%len(q)]);st.append((j/m,.091))
            face(P,'snow',st,S)
            if g<=f+.015:j+=1
        offset+=m
    p=q
    for w,d,z,l,v,V in [(3.546,.593,1.673,1.03,.091,.135),(3.583,.616,1.731,.99,.135,.2),(3.585,.613,1.798,.72,.2,.38),(3.553,.602,1.891,.54,.38,.56),(3.48,.532,1.953,.27,.56,.7),(3.385,.39,1.981,.136,.7,.82)]:
        q=band(w,d,z,l)
        q=[(x,d,max(a[2]+.025,z)) for (x,d,z),a in zip(q,p)]
        strip(p,q,'snow',v,V,S,repeat=2)
        p=q
    def right(n):return p[N+6+N-n]
    # flat crown, with marker set into negative local X end
    for i in range(4,N):
        quad(p[i],p[i+1],right(i+1),right(i),'powder',.05+.9*(i-4)/(N-4),.05+.9*(i-3)/(N-4),.35,.93,S)
    cap(p[N:N+7],'powder',S)
    pts=p[0:5]+[right(i) for i in range(4,-1,-1)]+p[-5:]
    p=pts[2:]+pts[:2]
    x=-3.056
    q=ring(x,0,2.006,.143,.143,12)
    bridge(p,q,'snow',.82,.94,S)
    p=q
    for tile,h,r,v,V in [('brass',2.047,.14,.05,.45),('brass',2.08,.091,.45,.91),('pole',2.608,.076,.09,.94),('brass',2.64,.095,0,.28),('brass',2.678,.104,.28,.57),('gold',2.738,.074,.61,.96),('gold',2.75,.046,.96,1)]:
        q=ring(x,0,h,r,r,12)
        strip(p,q,tile,v,V)
        p=q
    cap(p,'gold')

def arch(go):
    # Circular turned posts to stone socket. Beam and cable use the actual
    # boundaries of the turned profiles, so there are no internal end caps.
    posts=[]
    joints=[]
    for idx,x in enumerate([-6.6,6.6]):
        def base(w,z):
            return [(x+a,b,z) for k in range(4) for a,b,c in [turn((u*w,w,z),k) for u in [-.79,-.403,0,.403,.79]]]
        p=base(.562,-.35)
        cap(p,'rock3')
        for w,z,v,V in [(.628,-.282,0,.093),(.627,.285,.093,.88),(.567,.385,.88,1)]:
            q=base(w,z)
            for k in range(4):
                for i in range(5):
                    j=k*5+i;b=(j+1)%20
                    u,U=[(.022,.25),(.25,.5),(.5,.75),(.75,.978),(.954,.996)][i]
                    quad(p[j],p[b],q[b],q[j],'foot',u,U,v,V)
            p=q
        for w,z,s,v,V in [(.657,.442,.047,0,.075),(.684,.509,.048,.075,.23),(.652,.597,.041,.23,.493),(.562,.659,.026,.493,.72)]:
            q=[(a,b+.031,c+s*(.87*sin(1.31*j+idx)+.42*sin(2.32*j))) for j,(a,b,c) in enumerate(base(w,z))]
            strip(p,q,'snow',v,V,S)
            p=q
        # orient the seam of the candy glaze on the back of the columns
        n=16
        phi=pi/n
        def R(z,r):return ring(x,0,z,r,r,n,phi)
        q=R(.66,.472)
        bridge(p[3:]+p[:3],q,'snow',.72,.87,S)
        p=q
        for z,r,v,V in [(.697,.501,.035,.3),(.797,.486,.3,.56),(.854,.424,.56,.813),(.897,.415,.813,.933),(.939,.371,.933,.99)]:
            q=R(z,r)
            strip(p,q,'brass',v,V)
            p=q
        for j in range(1,4):
            q=R(mix(.939,4.17,j/3),.37-.026*sin(j/3*pi))
            strip(p,q,'candy',(j-1)/3,j/3)
            p=q
        for z,r,tile,v,V in [(4.204,.408,'brass',0,.31),(4.252,.438,'brass',.31,.54),(4.307,.432,'brass',.54,.94),(4.393,.441,'trim',0,.38),(4.487,.441,'trim',.38,.75),(4.563,.481,'trim',.75,1),(4.634,.493,'brass',0,.37),(4.672,.411,'brass',.37,.61)]:
            q=R(z,r)
            j=11 if idx else 3
            if z==4.487:joints.append([p[j],p[j+1],q[j+1],q[j]])
            strip(p,q,tile,v,V,skip=[j] if z==4.487 else [],repeat=4 if tile=='trim' else 1)
            p=q
        posts.append(p)
    catenary(joints)
    # Rounded banner, gently cambered over the track
    columns=[-7.135,-6.91,-6.612,-6.303,-6]+[-5.4+1.2*i for i in range(10)]+[6,6.303,6.612,6.91,7.135]
    def curve(x):return .238*max(0,1-(x/6)**2)
    def beamring(z,dy,dx=0):
        r=[]
        for X in columns:
            d=.285+dy+.238*max(0,min(1,(abs(X)-5.4)/.89))
            x=X+dx*(X/7.135)**15
            r.append((x,d,z+curve(X)))
        return r+[(r[-1][0]+.084,r[-1][1]-.103,z),(r[-1][0]+.084,0,z),(r[-1][0]+.084,-r[-1][1]+.103,z)]+[(-x,-d,h) for x,d,h in r]+[(r[0][0]-.084,-r[0][1]+.103,z),(r[0][0]-.084,0,z),(r[0][0]-.084,r[0][1]-.103,z)]
    p=beamring(4.692,0)
    m=len(p)//2
    n=len(columns)
    for i in range(4,n-5):
        quad(p[i],p[i+1],p[m+n-2-i],p[m+n-1-i],'wood',0,1,.08,.32)
    for i,x in enumerate([-6.6,6.6]):
        if i==0:pts=p[-8:]+p[:5]
        else:pts=p[n-5:n+8]
        # Triangulate the shoulder by polar angle around the candy post
        # so the non-uniform spacing of the lintel never folds the joint.
        def ang(p):return atan2(p[0]-x,p[1])%TAU
        outside=sorted(pts,key=ang)
        inside=sorted(posts[i],key=ang)
        events=sorted([(ang(p),j,p) for j,loop in enumerate([inside,outside]) for p in loop])
        cur=[inside[-1],outside[-1]]
        for theta,j,pt in events:
            patch=[cur[0],cur[1],pt]
            coords=[(.5+.63*(a-x),.5+.62*d) for a,d,z in patch]
            face(patch,'brass',coords)
            cur[j]=pt
    bands=[(4.738,.042,.021,'brass',.01,.28),(4.819,.04,.014,'brass',.28,.565),(4.852,-.014,-.014,'brass',.565,.9),(4.88,-.043,-.041,'brass',.9,1),(5.824,-.043,-.041,'beam',0,1),(5.85,.024,0,'brass',0,.26),(5.947,.043,.019,'brass',.26,.67),(5.997,.012,.002,'brass',.67,.98)]
    for z,d,dx,tile,v,V in bands:
        q=beamring(z,d,dx)
        if tile!='beam':strip(p,q,tile,v,V,repeat=2)
        else:
            for j in range(len(p)):
                k=(j+1)%len(p)
                b=[p[j],p[k],q[k],q[j]]
                if 5<=j<14:ornament(b,(j-5)%2==0)
                elif 5<=j%m<14:quad(*b,'trim',0,1,.145,.855)
                elif j%m in [0,1,2,3,n-5,n-4,n-3,n-2]:
                    U=(j%m if j%m<5 else j%m-(n-5))
                    quad(*b,'trim',U/4,(U+1)/4,0,1)
                elif j%m in [4,14]:
                    quad(*b,'beam',0,.046,0,1)
                else:
                    t=(j%m-(n-1))/4
                    quad(*b,'trim',t,t+.25,0,1)
        p=q
    # More samples around the snowy upper moulding than the metalwork below.
    pts=[]
    for j in range(len(p)):
        k=(j+1)%len(p)
        count=4 if j%m in range(5,14) else 1
        for i in range(count):pts.append(lerp(p[j],p[k],i/count))
    def cover(w,h,amount,spread):
        q=[]
        for j,(x,d,z) in enumerate(pts):
            t=j*TAU/len(pts)
            s=.071*cos(23*t+1)+.057*sin(17*t)-.139*max(0,sin(12*t))**4
            u=x+spread*(x/7.221)**35
            b=d*(1+w/(.297+.238*max(0,min(1,(abs(x)-5.4)/.89))))+.017*sin(13*t)
            q.append((u,b,h+curve(x)+s*amount+.022*cos(11*t)))
        return q
    q=cover(.045,6.052,.31,.027)
    j=0
    for i in range(len(p)):
        count=4 if i%m in range(5,14) else 1
        for l in range(count):
            a=q[(j+l)%len(q)];b=q[(j+l+1)%len(q)]
            if l==count//2:quad(p[i],p[(i+1)%len(p)],b,a,'snow',.1,.4,0,.088,S)
            else:face([p[(i+(l>count//2))%len(p)],a,b],'snow',[(.23,0),(.18,.088),(.28,.088)],S)
        j+=count
    p=q
    for w,h,amt,r,v,V in [(.078,6.098,.68,.047,.088,.201),(.089,6.154,.54,.049,.201,.391),(.031,6.222,.335,.018,.391,.615),(-.088,6.247,.226,-.054,.615,.8)]:
        q=cover(w,h,amt,r)
        strip(p,q,'snow',v,V,S,repeat=2)
        p=q
    r=len(p)//2
    for i in range(r-4):
        quad(p[i],p[i+1],p[2*r-5-i],p[2*r-4-i],'powder',i/r,(i+1)/r,.25,.85,S)
    for i in [r-4,2*r-4]:cap([p[(i+j)%len(p)] for j in range(5)],'powder',S)

def ornament(b,star):
    # Panel to radial enamel setting to relief. Clockwise from twelve o'clock.
    x=(b[0][0]+b[1][0])/2
    z=(b[0][2]+b[2][2])/2
    def pt(a,r,h):return (x+r*sin(a),b[0][1]+h,z+r*cos(a))
    def coord(p):
        u=(p[0]-x)/1.2+.5
        v=(p[2]-mix(b[0][2],b[1][2],u))/.944
        return ((.5+(p[0]-x)/7.2 if star else .33333+(p[0]-x)/7.2),v)
    n=20 if star else 12
    p=[pt(i*TAU/n,.432 if star else .188,0) for i in range(n)]
    # split outer quadrilateral at its four corners
    for k,i in enumerate([2,1,0,3]):
        j=[1,0,3,2][k]
        f=round(n*(k+.56)/4)
        g=round(n*(k+1+.56)/4)
        for l in range(f,g):
            patch=[b[i if l<f+(g-f)//2 else j],p[l%n],p[(l+1)%n]]
            face(patch,'beam',list(map(coord,patch)))
        side=[b[i],b[j],p[((f+g)//2)%n]]
        face(side,'beam',list(map(coord,side)))
    if star:
        a=[]
        for i in range(5):
            for offset,radius in [(-.044,.403),(.044,.403),(.531,.226),(.726,.226)]:
                a.append((TAU*i/5+offset,radius))
    else:a=[(TAU*i/n,.171) for i in range(n)]
    q=[pt(t,r,.012) for t,r in a]
    for i in range(n):
        patch=[p[i-1],p[i],q[i],q[i-1]]
        face(patch,'beam',list(map(coord,patch)))
    p=q
    q=[pt(t,r*.969,.083) for t,r in a]
    strip(p,q,'brass',.12,.52,L)
    p=q
    tile='star' if star else 'pearl'
    def polar(i,u):
        t,r=a[i]
        return (.5+u*r*sin(t),.5+u*r*cos(t))
    scale=1.184 if star else 2.92
    q=[pt(t,r*.836,.12) for t,r in a]
    for i in range(n):
        face([p[i-1],p[i],q[i],q[i-1]],tile,[polar(i-1,scale),polar(i,scale),polar(i,scale*.83),polar(i-1,scale*.83)],L)
        face([q[i-1],q[i],pt(0,0,.193)],tile,[polar(i-1,scale*.83),polar(i,scale*.83),(.5,.5)],L)

def catenary(joints):
    A,B=joints
    B=[B[1],B[0],B[3],B[2]]
    def row(t):
        x=mix(A[0][0],B[0][0],t)
        z=4.44-3.01*t*(1-t)
        return [(x,a,z+b) for a,b in [(.039,-.039),(-.039,-.039),(-.039,.039),(.039,.039)]]
    def cable(p,q,skip=False):
        for j in range(1 if skip else 0,4):
            k=(j+1)%4
            quad(p[j],q[j],q[k],p[k],'cord',0,1,[.02,.13,.74,.13][j],[.19,.91,1,.94][j])
    p=A
    for i in range(14):
        t=(i+.5)/14
        a=row(t-.0285);b=row(t+.0285)
        cable(p,a);cable(a,b,True)
        tile=['teal','yellow','blue','white'][i%4]
        p=[a[0],b[0],b[1],a[1]]
        for j,u in enumerate([.28,.67,.955]):
            q=[]
            for k in range(4):
                s=[-1,1,1,-1][k]
                x=mix(a[0][0],b[0][0],.5)+(1-u)*s*.35+u*.123*sin(i*2.36+.2)
                z=mix(a[0][2],b[0][2],.5+s*(1-u)*.5)-u*.678
                y=(1 if k<2 else -1)*.026+.113*u*cos(i*1.87)+.044*sin(u*pi)
                q.append((x,y,z))
            for k in range(4):
                l=(k+1)%4
                quad(p[k],p[l],q[l],q[k],tile,[0,.935,1,.065][k],[1,1,0,0][k],1-([0,.28,.67][j]),1-u)
            p=q
        quad(*p,tile,0,1,0,.05)
        p=b
    cable(p,B)
