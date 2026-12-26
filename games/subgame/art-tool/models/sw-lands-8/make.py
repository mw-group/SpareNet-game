"""Build from refs, using only numpy, Pillow and the Python standard library."""
from pathlib import Path
from collections import Counter
from itertools import combinations
from math import sin, cos, pi, radians, atan2
from io import BytesIO
import hashlib, json, struct
import numpy as np
from PIL import Image

REF = Path("refs")
OUT = Path("out")
SRC = REF / 'traces.jpg'
TARGET = OUT / 'sw-keepsakes.glb'
V = lambda *t: np.array(t, dtype=float)
up = V(0,1,0)
def unit(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)

def direction(deg):
    t = radians(deg)
    return V(cos(t),0,sin(t))

# In centimetres, with +Z at the near edge of the plan.
D = direction(-36)
H = np.cross(up,D)
O = V(-28.6,0,22.7)
def place(right,near):
    return O+H*right+D*near

def circle(n, start=0):
    a=np.arange(n)*2*pi/n+radians(start)
    return np.stack([np.cos(a),np.sin(a)],1)

class Object:
    def __init__(self, name):
        self.name = name
        self.p, self.f, self.uv = [], [], []
    def points(self,p):
        beg=len(self.p)
        self.p.extend(p)
        return np.arange(beg,len(self.p))
    def ring(self,o,h,k,c):
        return self.points(o+c[:,:1]*h+c[:,1:]*k)
    def face(self,i,t):
        self.f.append(tuple(i))
        self.uv.append(np.array(t,float))
    def quad(self,i,t):
        for pick in [(0,1,2),(0,2,3)]:
            self.face([i[j] for j in pick],[t[j] for j in pick])
    def cap(self,r,uv,rev=False):
        # Alternate ears to avoid slivers in flat caps
        a,b=0,len(r)-1
        while b-a>=2:
            if a+b==len(r)-1:
                k=[a,a+1,b]
                a+=1
            else:
                k=[a,b-1,b]
                b-=1
            if rev: k.reverse()
            self.face(r[k],uv[k])
    def finish(self,at):
        self.p=np.array(self.p)+at
        self.p[:,1]-=self.p[:,1].min()
        self.p/=100
        self.f=np.array(self.f)
        self.uv=np.array(self.uv)/1024
        return self

def strip(m,a,b,uv1,uv2):
    for i in range(len(a)):
        j=(i+1)%len(a)
        m.quad([a[i],a[j],b[j],b[i]],[uv1[i],uv1[i+1],uv2[i+1],uv2[i]])

def line(n,x1,y1,x2,y2):
    return np.linspace([x1,y1],[x2,y2],n+1)

def bowl():
    m=Object("Bowl")
    D=direction(-77)
    H=np.cross(up,D)
    rim=circle(10,-72)
    base=circle(5,-90)
    depth=11.45
    foot=7.35
    # Tangent to the boards at the bottom of the lip and the heel.
    a=atan2(-13*rim[0,1]-foot,depth)
    axis=D*cos(a)+up*sin(a)
    rise=up*cos(a)-D*sin(a)
    l=m.ring(V(0,0,0),H*13,rise*13,rim)
    i=m.ring(-axis*.38,H*10.28,rise*10.28,rim)
    b=m.ring(-axis*depth,H*foot,rise*foot,base)
    c=m.points([-axis*9.05-H*.40-rise*.40])[0]
    # Worn, broken brushstroke following the entire turned edge.
    for j in range(10):
        k=(j+1)%10
        x=10+37.5*j
        a1,a2,c1,c2=(x,301),(x+37.5,301),(x,337),(x+37.5,337)
        m.quad([l[j],l[k],i[k],i[j]],[a1,a2,c2,c1])
    inner=V(224,701)+rim*V(40,-57)
    for j in range(10):
        k=(j+1)%10
        m.face([i[j],i[k],c],[inner[j],inner[k],(240,668)])
    # Ten facets easing into a five-sided foot. Separate the end grain.
    for j in range(5):
        a1,a2=b[j],b[(j+1)%5]
        p,q,r=l[(2*j-1)%10],l[2*j],l[(2*j+1)%10]
        u=703+j*34
        va,vb=(u,236),(u+34,236)
        vp,vq,vr=(u-8.5,297),(u+8.5,297),(u+25.5,297)
        m.face([a1,a2,q],[va,vb,vq])
        m.face([a1,q,p],[va,vq,vp])
        m.face([a2,r,q],[vb,vr,vq])
    m.cap(b,V(52,262)+base*V(28,31),True)
    return m.finish(O+V(0,0,-1.8))

def yarn():
    m=Object("Yarn")
    # Wind around an oblique axis. Cross-wind the two exposed ends.
    front=unit(.75*D+.66*up)
    high=np.cross(front,H)
    axis=unit(high*.74-H*.50-1.22*front)
    lateral=unit(np.cross(axis,front))
    outward=np.cross(lateral,axis)
    # outward x lateral = axis
    low=circle(6,-95)
    high=circle(6,-65)
    a=m.ring(-3.45*axis,7.965*outward,7.965*lateral,low)
    b=m.ring( 3.45*axis,7.965*outward,7.965*lateral,high[[0,1,2,3,5]])
    b=dict(zip([0,1,2,3,5],b))
    lo,hi=m.points([-8.53*axis,8.53*axis])
    # Flatten the bottom millimetre of the yarn where it bears on the floor.
    for idx in [a[5],b[5]]:
        m.p[idx][1]=-7.35
    near=V([966,209],[947,165],[959,99],[993,80],[1015,123],[1006,189])
    far=V(734,145)+high*V(-38,-71)
    shadow=V(221,213)+high*V(31,-40)
    for j in range(6):
        k=(j+1)%6
        # Unroll the central wrap into the band of thread, along the fibres.
        x=705+78*j
        ta=(x,64)
        tb=(x+39,8)
        tc=(x+78,64)
        td=(x+117,8)
        if j>=3:
            # Dark hatching in the shadow on the underside
            y=161+(j-3)*31
            ta,tb,tc,td=(130,y),(157,y+15.5),(130,y+31),(157,y+46.5)
        # Skip the buried fourth vertex of the far winding on the underside.
        if j!=4:
            m.face([a[j],a[k],b[j]],[ta,tc,tb])
        if j not in (3,4):
            m.face([a[k],b[k],b[j]],[tc,td,tb])
        m.face([lo,a[k],a[j]],[(982,143),near[k],near[j]])
        if j<3:
            m.face([hi,b[j],b[k]],[(715,123),far[j],far[k]])
        elif j==5:
            m.face([hi,b[j],b[k]],[(219,218),shadow[j],shadow[k]])
    m.face([b[3],a[4],a[5]],[(157,176.5),(130,192),(130,223)])
    m.face([b[3],a[5],b[5]],[(157,176.5),(130,223),(157,238.5)])
    m.face([hi,b[3],b[5]],[(219,218),shadow[3],shadow[5]])
    return m.finish(place(-18.1,12.6))

def spool():
    m=Object("Reel")
    axis=direction(18)
    across=np.cross(up,axis)
    ends=circle(6,0)
    middle=circle(4,-45)
    left=m.ring(-7*axis,5.42*across,5.42*up,ends)
    right=m.ring(7*axis,5.42*across,5.42*up,ends)
    a=m.ring(-4.56*axis,2.92*across,2.92*up,middle)
    b=m.ring(4.56*axis,2.92*across,2.92*up,middle)
    for s,(outer,waist,x0) in enumerate([(left,a,15),(right,b,197)]):
        def side(t,uv):
            if s: m.face(t[::-1],uv[::-1])
            else: m.face(t,uv)
        hub=V(654.75,758.35)+ends*V(18,-15)
        if not s:
            hub=V(745.5,616.8)+ends*V(12,-15)
        m.cap(outer,hub,rev=not s)
        # Join loops by increasing polar angle. Keep the wear line at the rim.
        def edge(j): return (x0+27*j,94)
        def root(j): return (x0+27*(.25+1.5*j),119)
        j,w=0,0
        while j<6 or w<4:
            end0,end1=outer[(j+4)%6],outer[(j+5)%6]
            wa,wb=waist[w%4],waist[(w+1)%4]
            if w>=4 or (j<6 and (j+1)*60-30<=(w+1)*90-45):
                side([end0,end1,wa],[edge(j),edge(j+1),root(w)])
                j+=1
            else:
                side([wa,end0,wb],[root(w),edge(j),root(w+1)])
                w+=1
    strip(m,a,b,line(4,277,806,277,658),line(4,310,806,310,658))
    return m.finish(place(18.65,7.85))

def button():
    m=Object("Button")
    u=direction(60)
    v=np.cross(up,u)
    # The entire face lies on a single plane. Two points inside the rim
    # anchor the ink marks, with no inset, extra layer or raised lip.
    crest=1.8*up
    top=m.ring(crest,4.5*u,4.5*v,circle(12))
    right,left=m.points([crest+1.11*u,crest-1.11*u])
    # Each wedge runs from a dark join in the wood to a worn stroke.
    # The last two triangles bridge the holes across a grey area.
    patches=V(
        [239.88,189.02,225.41,160.36,218.58,170.49],
        [317.80,139.48,334.29,148.82,337.89,141.80],
        [317.79,531.37,314.85,515.03,306.80,519.75],
        [10.69,23.09,23.44,25.97,23.57,5.60],
        [162.95,136.16,182.45,145.32,184.35,135.62],
        [347.18,423.52,333.40,411.55,329.62,419.95],
        [94.01,491.95,77.55,497.04,75.44,505.94],
        [177.46,547.09,174.06,505.22,169.23,509.28],
        [243.50,133.60,202.39,142.44,199.37,152.48],
        [695.51,667.74,649.03,666.62,649.52,679.64],
        [399.29,847.34,417.76,847.07,419.65,832.95],
        [135.87,519.05,146.61,530.94,150.43,518.30],
        [343.00,628.41,355.39,636.53,332.41,646.16],
        [291.46,483.49,283.78,475.65,306.04,465.94]
    ).reshape(14,3,2)
    for j in range(12):
        k=[0,4,8,9,5,1,2,6,10,11,7,3][j]
        uv=patches[k]
        if j%6>=3: uv=uv[[0,2,1]]
        m.face([right if j<3 or j>=9 else left,top[j],top[(j+1)%12]],uv)
    m.face([left,right,top[3]],patches[12])
    m.face([right,left,top[9]],patches[13])

    # Stagger the two twelve-sided loops by half a step. The floor
    # hides the entire underside, so only the wall runs down to Y = 0.
    base=m.ring(V(0,0,0),4.39*u,4.39*v,circle(12,15))
    for j in range(12):
        k=(j+1)%12
        x=13+17*j
        m.face([base[j],top[k],top[j]],[(x+8.5,396),(x+17,374),(x,374)])
        m.face([base[j],base[k],top[k]],[(x+8.5,396),(x+25.5,396),(x+17,374)])
    return m.finish(place(3.2,23))

def marble():
    m=Object("Marble")
    axis=unit(D+up*(3+np.sqrt(5))/4)
    k=np.cross(axis,H)
    f=circle(5,-18)
    g=circle(5,18)
    r=3.50
    back=m.ring(-r/np.sqrt(5)*axis,H*r*2/np.sqrt(5),k*r*2/np.sqrt(5),g)
    face=m.ring( r/np.sqrt(5)*axis,H*r*2/np.sqrt(5),k*r*2/np.sqrt(5),f)
    hi=m.points([r*axis])[0]
    for idx in [back[3],back[4]]:
        m.p[idx][1]=-r*axis[1]
    cap=V(965,629)+f*V(37,-24)
    dark=V(291,840)+g*V(15,-15)
    for j in range(5):
        n=(j+1)%5
        m.face([hi,face[j],face[n]],[(969,628),cap[j],cap[n]])

        x=191+13.5*j
        m.face([back[j],face[n],face[j]],[(x+6.75,846),(x+13.5,778),(x,778)])
        m.face([back[j],back[n],face[n]],[(x+6.75,846),(x+20.25,846),(x+13.5,778)])
    # Close the shadowed rear pentagon directly, keeping its outline.
    m.cap(back,dark,True)
    return m.finish(place(-8.0,20.65))

def pencil():
    m=Object("Pencil")
    axis=direction(38)
    v=np.cross(up,axis)
    sq=V([1,1],[-1,1],[-1,-1],[1,-1])
    a=m.ring(-10*axis,1.5*v,1.5*up,sq)
    b=m.ring(6.05*axis,1.5*v,1.5*up,sq)
    tip=m.points([10*axis+up*.08])[0]
    m.cap(a,V(250,42)+sq*V(17,-13),True)
    # Light on the upper arris, exposed pale wood at the sharpened end.
    patches=[(309,153,257,290),(44,417,12,620),(772,641,812,668),(217,419,188,616)]
    for j,(u,v,x,y) in enumerate(patches):
        k=(j+1)%4
        m.quad([a[j],a[k],b[k],b[j]],[(u,v),(x,v),(x,y),(u,y)])
    for j in range(4):
        k=(j+1)%4
        y=[763,770,778,783,791]
        m.face([b[j],b[k],tip],[(993,y[j]),(993,y[j+1]),(1022,785)])
    return m.finish(place(6,39))

def glb(objects):
    binary=bytearray()
    views,access=[],[]
    def add(data,target=None):
        while len(binary)%4: binary.append(0)
        views.append(dict(buffer=0,byteOffset=len(binary),byteLength=len(data)))
        if target: views[-1]['target']=target
        binary.extend(data)
        return len(views)-1
    def acc(data,kind,component=5126):
        ar=np.array(data,dtype='<f4' if component==5126 else '<u2')
        v=add(ar.tobytes(),34962 if component==5126 else 34963)
        a=dict(bufferView=v,componentType=component,count=len(ar),type=kind)
        if not access: a.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        access.append(a)
        return len(access)-1
    P,N,T,I=[],[],[],[]
    lut={}
    for m in objects:
        tris=m.p[m.f]
        norm=unit(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]))
        for fi,(t,uv) in enumerate(zip(tris,m.uv)):
            for p,tex in zip(t,uv):
                n=norm[fi]
                key=tuple(np.round(np.r_[p,n,tex],8))
                if key not in lut:
                    lut[key]=len(P)
                    P.append(p)
                    N.append(n)
                    T.append(tex)
                I.append(lut[key])
    attrs=dict(POSITION=acc(P,'VEC3'),NORMAL=acc(N,'VEC3'),TEXCOORD_0=acc(T,'VEC2'))
    prim=dict(attributes=attrs,indices=acc(I,'SCALAR',5123),material=0)
    tex=add(SRC.read_bytes())
    gltf=dict(asset=dict(version="2.0",generator="Keepers' Room / make.py"),
              scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name="hard",mesh=0)],
              meshes=[dict(name="hard",primitives=[prim])],
              extensionsUsed=['KHR_materials_unlit'],
              materials=[dict(name="set",extensions=dict(KHR_materials_unlit={}),
                     pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],
              textures=[dict(source=0)],images=[dict(bufferView=tex,mimeType="image/jpeg")],
              accessors=access,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    meta=json.dumps(gltf,separators=(',',':')).encode()
    meta+=b' '*((-len(meta))%4)
    binary+=b'\0'*((-len(binary))%4)
    TARGET.write_bytes(struct.pack('<4s3I4s',b'glTF',2,28+len(meta)+len(binary),len(meta),b'JSON')+
                       meta+struct.pack('<I4s',len(binary),b'BIN\0')+binary)

def load(path):
    data=path.read_bytes()
    magic,ver,size,n,kind=struct.unpack_from("<4s3I4s",data)
    assert magic==b'glTF' and ver==2 and len(data)==size and kind==b'JSON'
    doc=json.loads(data[20:20+n])
    def buf(i):
        view=doc['bufferViews'][i]
        pos=28+n+view.get('byteOffset',0)
        return data[pos:pos+view['byteLength']]
    def values(i):
        acc=doc['accessors'][i]
        cc={'VEC2':2,'VEC3':3,'SCALAR':1}[acc['type']]
        dt={5126:'<f4',5123:'<u2',5125:'<u4'}[acc['componentType']]
        return np.frombuffer(buf(acc['bufferView']),dt,acc['count']*cc,offset=acc.get('byteOffset',0)).reshape(-1,cc)
    p=doc['meshes'][0]['primitives'][0]
    i=values(p['indices']).reshape(-1,3)
    v,t,normals=[values(p['attributes'][name])[i].astype(float) for name in ['POSITION','TEXCOORD_0','NORMAL']]
    jpeg=buf(doc['images'][0]['bufferView'])
    assert jpeg==SRC.read_bytes()
    return v,t,normals,jpeg

def verify_uv(uv):
    # Pixel distances between triangles of disconnected UV charts.
    # Use edge normals to test for overlaps, then vertex-to-edge distances.
    def query(a,b):
        edge=np.roll(a,-1,1)-a
        delta=b[:,None,:,:]-a[:,:,None,:]
        projected=(edge[:,:,None,:]*delta).sum(-1)/np.sum(edge**2,-1)[:,:,None]
        residual=delta-edge[:,:,None,:]*np.clip(projected,0,1)[...,None]
        gap=np.linalg.norm(residual,axis=-1).min((1,2))
        norm=edge[...,::-1]*[-1,1]
        heights=(norm[:,:,None,:]*delta).sum(-1)
        tip=(norm*(np.roll(a,1,1)-a)).sum(-1)
        assert np.abs(tip).min()>1e-6
        sep=np.maximum(heights.min(-1)-np.maximum(0,tip),
                       np.minimum(0,tip)-heights.max(-1)).max(-1)
        return gap,sep
    assert uv.min()>0 and uv.max()<1
    i,j=np.tril_indices(len(uv),-1)
    x,y=uv[i]*1024,uv[j]*1024
    dx,sx=query(x,y)
    dy,sy=query(y,x)
    assert np.maximum(sx,sy).min()>-1e-5, 'UV overlap'
    gap=np.minimum(dx,dy)
    ids=np.arange(len(uv))
    seam=gap<1e-4
    for a,b in zip(i[seam],j[seam]):
        ids[ids==ids[b]]=ids[a]
    margin=gap[ids[i]!=ids[j]].min()
    assert margin>=8
    print(f'{len(set(ids))} UV islands, {margin:.2f} px margin')
    return margin

def clearance(parts):
    # A positive interval between any pair of support planes proves clearance
    # for the entire objects, including the hollow of the bowl.
    lower_bound=np.inf
    for a,b in combinations(parts,2):
        axes=unit(np.array([a.mean(0)-b.mean(0),*[x-y for x in a for y in b]]))
        gaps=(a@axes.T).min(0)-(b@axes.T).max(0)
        lower_bound=min(lower_bound,gaps.max())
    assert lower_bound>.01
    print(f'Guaranteed separation {lower_bound*100:.2f} cm')

def audit(objects):
    p,t,n,jpeg=load(TARGET)
    im=np.asarray(Image.open(BytesIO(jpeg))).mean(2)
    assert len(p)<=176 and im.shape==(1024,1024)
    assert np.abs(p[:,:,0]).max() <= .45
    assert np.abs(p[:,:,2]).max()<=.4
    print(len(p),'triangles, bounds',p.min((0,1)),p.max((0,1)))
    margin=verify_uv(t)
    offset=0
    w=48
    u,v=np.mgrid[0:w,0:w].reshape(2,-1)/w+0.5/w
    mix=np.stack([1-np.sqrt(u),np.sqrt(u)*(1-v),np.sqrt(u)*v],1)
    stats=[]
    parts=[]
    for m in objects:
        span=slice(offset,offset+len(m.f))
        offset+=len(m.f)
        x=p[span]
        edges=np.roll(x,-1,1)-x
        normal=np.cross(edges[:,0],edges[:,1])
        area=np.linalg.norm(normal,axis=1)/2
        volume=np.sum(normal*x[:,0])/6
        assert volume>0 and (unit(normal)*n[span,0]).sum(1).min()>.9999
        assert np.linalg.norm(edges,axis=2).min()>=.02
        verts,ids=np.unique(x.reshape(-1,3),axis=0,return_inverse=True)
        assert verts[:,1].min()==0
        parts.append(verts)
        f=ids.reshape(-1,3)
        # Weld coincident corners across UV seams for manifold tests.
        counter=Counter((i,j) for face in f for i,j in zip(face,np.roll(face,-1)))
        # For the button the only permitted open loop is flush with the floor.
        boundary=[(i,j) for i,j in counter if (j,i) not in counter]
        assert all(count==1 for count in counter.values())
        if m.name=='Button':
            assert len(boundary)==12 and np.all(verts[boundary,1]==0)
            assert len(set(i for i,j in boundary))==12
        else:
            assert not boundary
        assert len(verts)-(len(counter)+len(boundary))//2+len(f)==2-bool(boundary)
        reached={0}
        while True:
            more={j for i,j in counter if i in reached}-reached
            if not more: break
            reached.update(more)
        assert len(reached)==len(verts)
        iy=(mix@t[span]*1024).astype(int)
        light=im[iy[:,:,1],iy[:,:,0]]
        y=(mix@x)[:,:,1]
        avg=np.average(light.mean(1),weights=area)
        peak=light[y>y.max()*.55].max()
        if m.name=='Button':
            on_top=(x[:,:,1]==verts[:,1].max()).all(1)
            top_mean=np.average(light[on_top].mean(1),weights=area[on_top])
            print('Top average',top_mean)
        assert 45<=avg<=80 and peak>120
        stats.append((m.name,len(f),avg))
        print(f'{m.name:8} {len(f):2} tris, mean {avg:.1f}, peak on upper side {peak:.0f}')
    assert offset==len(p) and len(parts)==6
    clearance(parts)
    source=hashlib.sha256(SRC.read_bytes()).hexdigest()
    extracted=hashlib.sha256(jpeg).hexdigest()
    assert source==extracted
    print('Verified JPEG',extracted)
    entries='\n'.join(f'| {name} | {count} | {mean:.1f} |' for name,count,mean in stats)
    (OUT/'notes.md').write_text(f"""# sw-keepsakes

{len(p)} triangles · {len(parts)} closed shells · one mesh `hard` · one unlit material `set`  
1024 × 1024 JPEG · {margin:.0f} px minimum UV island gap · no UV overlaps

| Piece | Triangles | Mean RGB / 255 |
| --- | ---: | ---: |
{entries}

Brightness is sampled from the JPEG and weighted by surface area. All six pieces rest at Y = 0. I kept the original origin and used the new dimensions because the 26 cm bowl alone exceeds the old 20 cm group width.

**JPEG verification**  
`make.py` reads the image buffer view back from the GLB and compares all {len(jpeg):,} bytes.

- Source SHA-256 `{source}`
- Embedded SHA-256 `{extracted}`

**What still shows**  
The reel flares taper sharply, and the yarn's facets show in close-up. At 7 m the button holes merge into one light mark.

Rebuild from the workspace root with `python3 make.py` using NumPy and Pillow.
""",encoding='utf-8')
    return p,t,n,jpeg

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    objects=[bowl(),yarn(),spool(),button(),marble(),pencil()]
    glb(objects)
    new=audit(objects)
    from sheet import make_sheet
    make_sheet(new,load(REF/TARGET.name))
