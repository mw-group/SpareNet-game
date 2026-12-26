"""Low Pan.  From this directory run node blender.mjs make.py
Stages can also be run separately: build, review, catalogue, street, finish, verify.
"""
from pathlib import Path
import bpy, mathutils, math, json, struct, sys, os, subprocess
from mathutils import Vector
from collections import defaultdict,Counter
R=Path(__file__).resolve().parent
os.chdir(R)
sys.path.insert(0,str(R))
T=R/'tmp'
O=R/'out'
for path in (T,O):path.mkdir(exist_ok=True)
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def script(name,*args):
    subprocess.run(['python3',str(R/name),*args],check=True,cwd=str(R))
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def st(a=0,b=0,c=1,d=1):
    return [(a,d),(c,d),(c,b),(a,b)]
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);L=(-1,0,0);F=(0,-1,0);D=(0,0,-1)
def rect(w,h1,h2,y):
    return [(-w,y,h1),(w,y,h1),(w,y,h2),(-w,y,h2)]
def flat(w,d,z):
    return [(-w,-d,z),(w,-d,z),(w,d,z),(-w,d,z)]
def panel(proj,mat,vertices,normal):
    face(vertices,normal,mat,[proj(*v) for v in vertices])
def face(vs,n,material,coords=None):
    # Shared vertices even at a normal or texture split.
    if coords is None:coords=st()
    assert len(vs)==len(coords),(vs,coords)
    v=[tuple(round(v,6) for v in p) for p in vs]
    no=mathutils.geometry.normal([Vector(p) for p in v])
    if no.dot(Vector(n))<0:v=v[::-1];coords=coords[::-1]
    assert abs(no.dot(Vector(n)))>1e-6,(v,n)
    x,y,w,h=tiles[material]
    uv=[((x+.5+u*(w-1))/1024,1-(y+.5+t*(h-1))/1024) for u,t in coords]
    assert all(-1e-5<=u<=1.00001 and -1e-5<=t<=1.00001 for u,t in coords),(material,coords)
    idx=[pts.setdefault(p,len(pts)) for p in v]
    faces.append(idx)
    loops.extend(uv)
def bridge(a,b,i):
    j=(i+1)%len(a)
    return [a[i],a[j],b[j],b[i]]
def outside(a,b,i,normal,mat,uv):
    face(bridge(a,b,i),normal,mat,uv)
def join_rect(a,b,inds,ns,region,project):
    for i,n in zip(inds,ns):
        panel(project,region,bridge(a,b,i),n)
def door(far):
    tex=lambda x,y,z: (.5+x/1.5,1-z/1.35)
    back=rect(.75,0,1.35,0)
    outer=rect(.75,0,1.35,-.12 if far else -.076)
    for i,n in [(1,X),(2,Z),(3,L)]:
        outside(outer,back,i,n,'oak' if i==2 else 'ingot',st(.035,.03 if i==2 else .72,.965,.32 if i==2 else .97))
    if far:
        c=(0,-.026,0)
        for i in (1,2,3):
            panel(tex,'door',[outer[i],outer[(i+1)%4],c],F)
        for a,b in [(outer[0],back[0]),(back[0],back[1]),(back[1],outer[1])]:
            panel(lambda x,y,z:(.5+x*.54,.735-y*1.8),'ingot',[a,b,c],D)
        return
    lip=rect(.711,0,1.317,-.12)
    jamb=rect(.55,0,1.15,-.12)
    leaf=rect(.55,0,1.15,-.03)
    for a,b in [(outer,lip),(lip,jamb)]:
        join_rect(a,b,(1,2,3),(F,F,F),'door',tex)
    for i,n in ((1,L),(2,D),(3,X)):
        outside(jamb,leaf,i,n,'ingot',st(.09,.865,.91,.98))
    # The raised boss is one continuous repousse in the door skin.
    prof=[(.176,.215),(.326,.062),(.503,.16),(.501,.409),(.206,.412),(.174,.332)]
    boss=[(x,-.034,z) for x,z in prof]
    centre=[(.35+(x-.35)*.81,-.076,.235+(z-.235)*.81) for x,z in prof]
    # Move the UV centre of the pull up to the 20 cm reach.
    def pull(x,y,z):
        return (.5+x/1.5,1-(z-.024)/1.35)
    for i,(p,q) in enumerate(((0,2),(2,3),(3,5),(5,6))):
        ring=[boss[k%6] for k in range(q,p-1,-1)]
        v=[leaf[i],leaf[(i+1)%4]]+ring
        face(v,F,'door',[tex(*x) for x in v[:2]]+[pull(*x) for x in ring])
    for i in range(6):panel(pull,'door',bridge(boss,centre,i),F)
    panel(pull,'door',centre,F)
    ground=[back[0]]+[r[0] for r in (outer,lip,jamb,leaf)]+[r[1] for r in (leaf,jamb,lip,outer,back)]
    panel(lambda x,y,z:(.5+x*.54,.735-y*1.8),'ingot',ground,D)
def window(far):
    tex=lambda x,y,z:(.5+x/1.6,(1.35-z)/1.20)
    cut=.15
    top=1.2
    rear=rect(.8,cut,1.35,0)
    if far:
        front=rect(.8,cut,1.31,-.107)
        peak=(0,-.2,1.35)
        panel(tex,'window',front,F)
        panel(tex,'window',[front[3],front[2],peak],F)
        for i in range(2):
            face([front[3-i],peak,rear[3-i]],Z,'slate',[(i,.53),(.5,.50),(i,0)])
        face([rear[2],rear[3],peak],Z,'slate',[(1,0),(0,0),(.5,.5)])
        for i,n in [(0,L),(1,X)]:
            panel(lambda x,y,z:(.43+y*.6,.98-(z-.15)*.38),'ingot',
                  [rear[i],front[i],front[3-i],rear[3-i]],n)
        outside(front,rear,0,D,'ingot',st(.03,.79,.97,.99))
        return
    # Recessed light, with two planes catching the worn bevel around the opening.
    front=rect(.8,cut,top,-.1)
    lip=rect(.681,.258,1.101,-.1)
    recess=rect(.64,.293,1.062,-.03)
    for a,b in ((front,lip),(lip,recess)):
        join_rect(a,b,range(4),[F]*4,'window',tex)
    panel(tex,'window',recess,F)
    outside(front,rear,0,D,'ingot',st(.03,.79,.97,.99))
    # One run of slates. A few chipped breaks across the front arris only.
    lo=[];hi=[]
    for i,(x,dx,dz) in enumerate([(-.8,.055,0),(-.594,.025,.012),(-.39,.022,.016),(.008,0,.004),(.203,.009,.011),(.591,.03,.01),(.8,.054,0)]):
        lo.append((x,-.2+dx,top+.05+dz*.52))
        hi.append((x,-.2+dx,1.35-dz))
    def across(x,y,z):return (x/1.6+.5,(1.35-z)/.805)
    for i in range(len(lo)-1):
        panel(across,'window',bridge(lo,hi,i),F)
    panel(lambda x,y,z:(.5+x/1.6,-y*2.8),'slate',hi+[rear[2],rear[3]],Z)
    panel(lambda x,y,z:(.5+x/1.6,.695-y*1.45),'ingot',lo+[front[2],front[3]],D)
    for i,n in [(0,L),(1,X)]:
        panel(lambda x,y,z:(.45+y*.59,.99-(z-.15)*.38),'ingot',
              [rear[i],front[i],front[3-i],lo[-i],hi[-i],rear[3-i]],n)
def brace(far):
    strips=['split','post','post','post']
    def tex(i,v):
        x,y,z=v
        u=[x,y,-x,-y][i]/.6+.5
        if i==3:u=1-u
        return u,1-z/3.5
    def square(a,b):
        for i,n in enumerate((F,X,Y,L)):
            q=bridge(a,b,i)
            face(q,n,strips[i],[tex(i,v) for v in q])
    base=flat(.3,.3,0)
    crown=flat(.3,.3,3.5)
    if far:
        for i,n in enumerate((F,X,Y,L)):
            j=(i+1)%4
            a,b=(j,i) if i%2 else (i,j)
            v=flat(.211,.211,2.95)[a]
            for f in ([base[a],base[b],v],[base[b],crown[b],v],[v,crown[b],crown[a]]):
                face(f,n,strips[i],[tex(i,x) for x in f])
        return
    ankle=flat(.3,.3,.16)
    square(base,ankle)
    def chamfer(w,z,bias,dy):
        a=w-.052
        return [(x+bias,y+dy,z) for x,y in [(-a,-w),(a,-w),(w,-a),(w,a),(a,w),(-a,w),(-w,a),(-w,-a)]]
    foot=flat(.231,.231,.16)
    for i in (1,3):foot[i]=ankle[i]
    belly=chamfer(.289,1.58,.011,-.009)
    neck=chamfer(.262,3.19,-.005,.004)
    # Timber spreads into two opposite corners under the slab.
    for row,w in ((belly,.265),(neck,.224)):
        for i in (0,4):
            direction=-1 if i==0 else 1
            z=row[i][2]
            row[i]=(direction*(w-.042),direction*w,z)
            row[i-1]=(direction*w,direction*(w-.042),z)
        for i in (2,6):
            direction=1 if i==2 else -1
            z=row[i][2]
            row[i]=(direction*.30,-direction*.26,z)
            row[i-1]=(direction*.26,-direction*.30,z)
    # Single skinned extrusion. Quads meet a single transition triangle at each corner.
    for a,b in [(ankle,foot),(foot,belly),(belly,neck),(neck,crown)]:
        for i,n in enumerate((F,X,Y,L)):
            def pair(r):return [r[i],r[(i+1)%4],r[(i+1)%4]] if len(r)==4 else [r[2*i],r[2*i+1],r[(2*i+2)%8]]
            p,q=pair(a),pair(b)
            wall=[p[0],p[1],q[1],q[0]]
            seam=list(dict.fromkeys([p[1],p[2],q[2],q[1]]))
            if a==ankle:
                for verts in (list(dict.fromkeys(wall)),):
                    panel(lambda x,y,z:(.5+x*.82,.25-y*.36),'ingot',verts,Z)
            else:
                face(wall,n,strips[i],[tex(i,v) for v in wall])
                if len(a)==4 or len(b)==4:
                    face(seam,n,'oak',[(.2,.05),(.253,.048),(.23,.81)])
                else:
                    face(seam,n,'oak',st(.1,.08,.96,.225)[1:]+st(.1,.08,.96,.225)[:1])
def pane(far,name):
    top=flat(.6,.4,.03)
    toe=flat(.56,.4,-.05)
    if far:face(top,Z,name)
    else:
        inner=flat(.54,.34,.03)
        glass=flat(.51,.31,.015)
        tex=lambda x,y,z:(.5+x/1.2,.5-y/.8)
        join_rect(top,inner,range(4),[Z]*4,name,tex)
        # Project the original glass continuously across the shallow ground bevel.
        join_rect(inner,glass,range(4),[Z]*4,name,tex)
        panel(tex,name,glass,Z)
    for i,n in enumerate((F,X,Y,L)):
        p=bridge(toe,top,i)
        uv=st(0,.69,1,.995)
        if i in (1,3):
            if far:p=p[1:];uv=uv[1:]
            else:
                x,y,_=p[0]
                p[0]=(x*.582/.56,y,-.006)
                uv[0]=(0,.825)
        elif not far:
            p=p[:2]+[(p[1][0]*.582/.56,p[1][1],-.006)]+p[2:]
            uv=uv[:2]+[(1,.825)]+uv[2:]
            face(p[:3],n,'ingot',uv[:3])
            p=p[:1]+p[2:]
            uv=uv[:1]+uv[2:]
        face(p,n,'ingot',uv)
def sign(far):
    a=.45
    h=.226
    def pair(width,y,z):return [(-width,y,z),(width,y,z)]
    r=pair(.45,.35,.8)
    s=pair(.45,.35,.95)
    t=pair(a,0,.95)
    b=pair(.45,-.04,.3)
    if far:
        # Collapse the inner elbow, retaining the complete rectangular wall socket.
        p=(.0115,.1092,.7568)
        b=[(-.4472,-.04,.3),(.4472,-.0344,.3)]
        t=[(-.4433,.023,.95),(.4433,.005,.95)]
        face(t+s[::-1],Z,'oak',st(.02,0,.9,.88))
        face(b+t[::-1],F,'sign')
        face(b+[p],Y,'sign',[(0,1),(1,1),(.5,.23)])
        face(r+[p],D,'oak',[(.02,.96),(.98,.96),(.48,.42)])
        for i,n in enumerate((L,X)):
            face([t[i],s[i],r[i]],n,'oak',[(0,.04),(.5,.04),(.5,.55)])
            face([r[i],t[i],p],n,'oak',[(0,.98),(.45,.98),(.32,.29)])
            face([b[i],p,t[i]],n,'sign',[(i,1),(.5,.23),(i,0)])
        return
    tf=pair(a,0,.8)
    rear=pair(.39,0,.348)
    front=pair(.3854,-.01393,.68)
    back=pair(.3854,.04,.68)
    # Both forged hangers are integrated into the plate, full-depth on the outside.
    low=pair(h,-.01393,.68)
    high=pair(.2307,0,.8)
    end=pair(a,.1538,.8)
    face(t+s[::-1],Z,'oak',st(.02,0,.90,.88))
    panel(lambda x,y,z:(x/(2*a)+.5,(.95-z)/.65),'sign',tf[:1]+high+tf[1:]+t[::-1],F)
    panel(lambda x,y,z:(x+.5,.995-y*.85),'oak',[high[0],high[1],end[1],r[1],r[0],end[0]],D)
    for i,n in enumerate((L,X)):
        panel(lambda x,y,z:(.04+y*1.35,.02+(.95-z)*3),'oak',[tf[i],t[i],s[i],r[i],end[i]],n)
        face([b[i],front[i],back[i],rear[i]],n,'oak',st(.1,.69,.5,.94))
        face([front[i],low[i],high[i],tf[i]],F,'sign',st(.066,.238,.176,.399))
        face([front[i],back[i],end[i],tf[i]],n,'ingot',st(.13,.86,.19,.99))
        face([back[i],low[i],high[i],end[i]],(-n[0],0,0),'ingot',st(.3,.86,.395,.99))
    face(b+rear[::-1],D,'ingot',st(.1,.76,.78,.98))
    face(rear+back[::-1],Y,'sign',st(1,45/108,0,1))
    face(b+front[1:]+low[::-1]+front[:1],F,'sign',[(0,1),(1,1),(1,45/108),(.864,45/108),(.136,45/108),(0,45/108)])
    panel(lambda x,y,z:(.5+x,.19+y*2.9),'oak',low+back[::-1],Z)
def load(far):
    # A stepped continuous mould around the courses. No coincident contact faces.
    if far:
        half=[(1,0),(1,.149),(.14,1)]
    else:
        half=[(1,0),(.979,.269),(.912,1/3),(.61,1/3),(.604,.382),(.58,.604),(.516,2/3),(.2,2/3),(.195,.718),(.179,.951),(.127,1)]
    profile=half+[(-x,z) for x,z in half[::-1]]
    # The long edges retreat below each new course, leaving a folded seam.
    depth=[.60,.595,.555] if far else [.60,.598,.551,.551,.591,.588,.54,.54,.578,.572,.524]
    lengths=depth+depth[::-1]
    front=[(x,-w,z) for (x,z),w in zip(profile,lengths)]
    back=[(x,w,z) for (x,z),w in zip(profile,lengths)]
    for r,n in ((front,F),(back,Y)):
        for i in range(len(half)-1):
            if half[i][1]==half[i+1][1]:continue
            row=[r[i],r[i+1]]
            if not far and i in (1,5):row+=[r[i+2],r[-3-i]]
            row+=[r[-2-i],r[-1-i]]
            panel(lambda x,y,z:(.5+x*.5,1-z),'ends',row,n)
    # trim path measured down from the top edge of the last pig
    vals=[360,302,292,214,204,156,146,68,58,12,0] if not far else [360,292,0]
    v=vals+vals[::-1]
    for i,(x,z) in enumerate(profile[:-1]):
        j=i+1
        q=bridge(front,back,i)
        if i==len(half)-1:
            face(q,Z,'ingot',[(.04,.035),(.04,.402),(.88,.402),(.88,.035)])
        else:
            # The narrow bevel above each course carries the broken light of its casting.
            a=v[i]/360
            b=v[j]/360
            u,w=(.008,.975) if i<len(half) else (.975,.008)
            if far and i in (1,3):
                if i==1:a,b=.89,0
                else:a,b=0,.89
            face(q, (profile[j][1]-z,0,x-profile[j][0]),'steps',[(u,a),(u,b),(w,b),(w,a)])
    face(bridge(front,back,len(profile)-1),D,'steps',st(.993,.05,.007,.96)[1:]+st(.993,.05,.007,.96)[:1])
def floor(far):
    top=flat(1.5,1.5,.062)
    toe=flat(1.448,1.448,-.05)
    for i,n in enumerate((F,X,Y,L)):outside(toe,top,i,n,'ingot',st(.018,.752,.982,.999))
    face(toe,D,'steps')
    if far:
        centre=flat(.675,.675,.08)
        pr=lambda x,y,z:(x/3+.5,.5-y/3)
        join_rect(top,centre,range(4),[Z]*4,'casts',pr)
        panel(pr,'casts',centre,Z)
        return
    # Coordinates traced on the lead painting before resizing.
    xy=[];edges=[];heights=[]
    def line(points,ht,closed=True):
        start=len(xy)
        for p in points:
            xy.append(Vector((p[0]/1024,(p[1]-395)/1141)))
            heights.append(ht)
        edges.extend((i,i+1) for i in range(start,len(xy)-1))
        if closed:edges.append((len(xy)-1,start))
    line([(0,395),(1024,395),(1024,1536),(0,1536)],.062)
    line([(38,817),(32,697),(96,559),(211,452),(334,438),(448,468),(530,528),(427,551),(391,610),(275,616),(200,711),(101,729)],.069)
    line([(259,504),(122,589),(87,676)],.08,False)
    line([(275,637),(315,737),(381,860),(354,900),(313,884),(296,846)],.068,False)
    line([(569,484),(871,484),(962,475),(964,813),(871,795),(871,842),(556,841),(582,752)],.073)
    line([(615,535),(812,527),(806,778),(613,775)],.022)
    line([(884,563),(931,528),(927,736),(883,735)],.063)
    line([(204,1104),(171,1052),(211,981),(290,951),(379,965),(422,1021),(423,1102)],.077,False)
    line([(32,1142),(85,1132),(165,1190),(219,1141),(296,1123),(310,1077),(332,1117),(413,1162),(456,1241),(445,1346),(384,1416),(208,1408),(122,1347),(96,1262)],.067)
    line([(192,1247),(334,1213),(355,1330)],.08)
    line([(544,1435),(574,1220),(553,1208),(552,1164),(620,1131),(615,932),(727,905),(892,927),(865,1118),(877,1202),(898,1370),(861,1387),(810,1223),(838,1435),(796,1441),(773,1225),(630,1234),(581,1442)],.066)
    line([(661,1125),(661,991),(851,976),(821,1113)],.026)
    line([(591,1186),(826,1177)],.08,False)
    for p in [(46,1017),(474,983),(524,861),(496,1294),(698,1483),(950,906),(675,1307),(461,718)]:line([p],.016,False)
    xyz,_,tri,ids,_,_=mathutils.geometry.delaunay_2d_cdt(xy,edges,[],0,1.e-6,True)
    vs=[(3*u-1.5,1.5-3*v,heights[k[0]] if k else .061) for (u,v),k in zip(xyz,ids)]
    for t in tri:face([vs[k] for k in t],Z,'casts',[tuple(xyz[k]) for k in t])
def save(name,limit,texbytes):
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(list(pts.keys()),[],faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    uv=mesh.uv_layers.new(name='UVMap')
    for i,p in enumerate(loops):uv.data[i].uv=p
    obj=bpy.data.objects.new('hard',mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    mesh.calc_loop_triangles()
    # A minimal glTF writer uses Blender's actual triangulation and per-loop UVs.
    # Keep image payload identical even on Blender builds that would re-encode.
    verts={};inds=[];ed=Counter();deg=0
    for tri in mesh.loop_triangles:
        if tri.area<1e-8:deg+=1
        n=tri.normal
        for i,li in enumerate(tri.loops):
            k=mesh.loops[li].vertex_index
            ed[(k,tri.vertices[(i+1)%3])]+=1
            x,y,z=mesh.vertices[k].co
            u,v=uv.data[li].uv
            inds.append(verts.setdefault((x,z,-y,n.x,n.z,-n.y,u,1-v),len(verts)))
    border=[a for a,b in ed if not ed[b,a]]
    nt=len(inds)//3
    print(name,nt,'tri / cap',limit,'open',len(border),'bad',deg,[(a,b) for a,b in ed if ed[a,b]>1],flush=True)
    assert nt<=limit and deg==0 and max(ed.values())==1
    assert len(border)==len(set(border))
    data=bytearray()
    views=[]
    def add(raw,target=None,stride=None):
        d={'buffer':0,'byteOffset':len(data),'byteLength':len(raw)}
        if target:d['target']=target
        if stride:d['byteStride']=stride
        data.extend(raw);data.extend(bytes(-len(data)%4))
        views.append(d)
    add(b''.join(struct.pack('<8f',*p) for p in verts),34962,32)
    add(struct.pack('<%dH'%len(inds),*inds),34963)
    add(texbytes)
    dims=list(zip(*verts))[:3]
    acc=[dict(bufferView=0,byteOffset=i,componentType=5126,count=len(verts),type=t) for i,t in [(0,'VEC3'),(12,'VEC3'),(24,'VEC2')]]
    acc[0].update(min=list(map(min,dims)),max=list(map(max,dims)))
    acc.append(dict(bufferView=1,componentType=5123,count=len(inds),type='SCALAR'))
    gltf=dict(asset=dict(version='2.0',generator='Blender / Low Pan'),scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[dict(indices=3,material=0,attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2))])],
        extensionsUsed=['KHR_materials_unlit'],materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions=dict(KHR_materials_unlit={}))],
        textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
        images=[dict(name='Low Pan',bufferView=2,mimeType='image/jpeg')],buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=acc)
    header=json.dumps(gltf,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    length=28+len(header)+len(data)
    (O/(name+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,length,len(header),b'JSON')+header+struct.pack('<I4s',len(data),b'BIN\0')+data)
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh)
def build():
    global pts,faces,loops,tiles,mat
    clear()
    script('atlas.py')
    tiles=json.loads((T/'book.json').read_text())
    texbytes=(T/'set.jpg').read_bytes()
    mat=bpy.data.materials.new('set')
    mat.use_nodes=True
    tx=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tx.image=bpy.data.images.load(str(T/'set.jpg'))
    mat.node_tree.links.new(tx.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
    for n,fn,cap,lo in [('halfdoor',door,60,12),('lowwindow',window,60,12),('brace',brace,60,12),
         ('pane',lambda f:pane(f,'dust'),40,8),('pane-clean',lambda f:pane(f,'clean'),40,8),('pane-dark',lambda f:pane(f,'dead'),40,8),
         ('lowsign',sign,44,12),('load',load,120,20),('oldfloor',floor,200,24)]:
        for far in (False,True):
            pts,faces,loops={},[],[]
            fn(far)
            save('sw-'+n+('-far' if far else ''),lo if far else cap,texbytes)
def main():
    actions=argv or ['build','verify','catalogue','street','finish']
    for a in actions:
        if a=='build':build()
        elif a in ('street','catalogue','review'):
            clear()
            import exhibit
            getattr(exhibit,a)()
        elif a in ('verify','finish'):script(a+'.py')
        else:raise KeyError(a)
if __name__=='__main__':main()
