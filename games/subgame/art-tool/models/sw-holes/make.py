"""Run python3 make.py. No Blender, no texture edits.
source/*.bin are the two original GLB prefixes, ending just before the JPEG.
Use the actual GLBs on first run. Retain the prefixes for a clean rebuild.
"""
from pathlib import Path
import json, struct, hashlib
import numpy as np

base = Path(__file__).resolve().parent
refs, src, out = (base/d for d in ('refs','source','out'))
names = ('sw-holes','sw-holes-far')
atlas = (refs/'walls.jpg').read_bytes()
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(atlas)=='775847b70c8fe4361758dde5a4048cca68d5e7f0676b320ef4a5a1293c2810d2'
original = ['7a8bd1de2634f1e5b770fd820a48ddbd7ec30abad46c0ae84c3ac9ed07a57a20',
            'cc6bd4cb5c691308894797230c3fda08c707e4ff01d43ada7513c8ce19b51863']

class GLB:
    # Direct views into the original files. Positions in glTF X, height, depth
    # towards viewer. Pixel y is measured downwards from the top of the JPEG.
    def __init__(self,raw):
        self.raw=bytearray(raw)
        magic,ver,total,n,tag=struct.unpack_from('<4sIII4s',raw)
        assert (magic,ver,total,tag)==(b'glTF',2,len(raw),b'JSON')
        j=self.j=json.loads(raw[20:20+n])
        self.views=[memoryview(self.raw)[28+n+d.get('byteOffset',0):][:d['byteLength']]
                    for d in j['bufferViews']]
        def array(i):
            d=j['accessors'][i]
            return np.frombuffer(self.views[d['bufferView']], {5126:'<f4',5123:'<u2'}[d['componentType']]).reshape(d['count'],-1)
        prim=j['meshes'][0]['primitives'][0]
        self.p,self.norm,self.uv=[array(prim['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
        self.t=array(prim['indices']).reshape(-1,3)
        self.image=self.views[j['images'][0]['bufferView']]
    def set_uv(self,faces,uv):
        ids=self.t[faces]
        self.uv[ids]=np.array(uv)/1024
        assert np.allclose(self.uv[ids]*1024,uv,atol=.0001,rtol=0)

def approved(far):
    path=out/(names[far]+'.glb')
    raw=path.read_bytes() if path.exists() else b''
    if sha(raw)!=original[far]:
        raw=(src/('far.bin' if far else 'near.bin')).read_bytes()+atlas+b'\0'*3
    assert sha(raw)==original[far]
    model=GLB(raw)
    model.image[:]=atlas
    return model

def unfold(faces,parents=None):
    # Flatten adjoining stone planes without changing local lengths.
    pos={}
    prev=[]
    for i,f in enumerate(faces.astype(float)):
        if parents and i: pos=prev[parents[i]].copy()
        keys=list(map(tuple,f))
        if not pos:
            pos[keys[0]]=np.zeros(2)
            pos[keys[1]]=np.array((np.linalg.norm(f[1]-f[0]),0))
        for k in range(3):
            if keys[k] in pos: continue
            a,b=pos[keys[k-2]],pos[keys[k-1]]
            edge=f[k-1]-f[k-2]
            v=f[k]-f[k-2]
            d=(b-a)/np.linalg.norm(b-a)
            x=v@(edge/np.linalg.norm(edge))
            pos[keys[k]]=a+x*d+np.sqrt(max(0,v@v-x*x))*np.array([-d[1],d[0]])
        prev.append({k:pos[k] for k in keys})
    return np.array([list(p.values()) for p in prev])

def tile(coords, origin, scale, angle=0):
    c,s=np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))
    return (coords-(coords.min((0,1))+coords.max((0,1)))*.5)@np.array([[c,s],[-s,c]])*scale+origin

# Four samples of the darkest broad shadows and of the chalky edge
# below the cliff painting. Shared by both LODs.
shadow=[(1019.25,796.3),(1001.5,796.3),(1003.75,416),(1019.8,420.3)]
near_light=[(86,934,1,-5),(220,931.5,-1,180),(310,932,-1,185),(44,933,-1,185)]
far_light=[(87,931.5,-1,5),(222,931.5,1,-5),(314,933,1,175),(45,932,-1,175)]

def lip_uv(coords,place,scale):
    x,y,mirror,deg=place
    return tile(coords,[0,0],scale,deg)*[mirror,1]+[x,y]

def near_uv(m):
    for i in range(4):
        lip=slice(15*i,15*i+4)
        m.set_uv(lip,lip_uv(unfold(m.p[m.t[lip]]),near_light[i],66))
        # Begin at the rear plane. Unfold through shared edges, with cuts
        # radiating out to the mouth to keep the facets at equal density.
        ids=15*i+np.array([6,5,9,12,4,8,11,7,10,13,14])
        unrolled=unfold(m.p[m.t[ids]],[-1,0,0,0,1,2,3,5,6,2,3])
        m.set_uv(ids,tile(unrolled,shadow[i],[17,17,14,14][i],[190,350,330,10][i]))

def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]

def outlines(m,rect):
    # Use an integer grid which is exact in float32 even at the upper border.
    # Coordinates along the long rock diagonals are integer multiples of
    # their direction vectors. The crown and lip joins cannot drift apart.
    q=2**25
    def mm(x):return int(round(x*q/1000))
    def step(d,n):return round(d/n)*n
    w=[];h=[]
    for k in range(4):
        p=m.p[m.t[15*k+4:15*k+15],:2].astype(float).reshape(-1,2)
        a,b=np.ptp(p,0)*1.1
        w.append(round(q*a))
        h.append(round(q*b))
    tl=np.rint(rect[3]*q).astype(int)
    slope=np.array([[7,16],[3,7],[10,21],[5,11]])
    lip=[s*step(mm(height)/s[1],4) for s,height in zip(slope,[68.57,69.99,63,66])]
    widths=[x+2*r[0] for x,r in zip(w,lip)]
    dy=step((mm(84)-tl[1])/32,4)
    dz=step(tl[1]+15*dy-mm(89),16)
    dx=round((dz*7/16-widths[0])/17)
    a0=tl+np.array([dx,dy])*32
    a2=tl+np.array([dx,dy])*15
    b0=a2+[dz*7//16,-dz]
    b2=a2+[widths[2],step(mm(9),4)]
    a1=np.array([mm(-22),step(mm(538),4)])
    b1=a1+[widths[1],step(mm(-13),4)]
    b3=a1+np.array([3,7])*step(mm(899)/7,4)
    a3=b3+[-widths[3],step(mm(-6),4)]
    # Align the last arch with the line to the upper left corner.
    shift=next(t for t in range(32) if (b3[1]+11*t-tl[1])%32==0)
    offset=(tl[0]-b3[0]+5*shift)%8
    for v in (a1,b1,a3,b3):v[0]+=offset
    rows=[]
    for i,(a,b) in enumerate([(a0,b0),(a1,b1),(a2,b2),(a3,b3)]):
        l=a+lip[i]
        r=b+lip[i]*[-1,1]
        crown=min(l[1],r[1])+h[i]
        def shoulder(pt,sign,z):
            v=slope[i]*[sign,1]
            return pt+v*step((z-pt[1])/v[1],16)
        dl,dr=[(49,0),(0,32),(0,73),(0,63)][i]
        left=shoulder(a,1,crown-mm(dl))
        right=shoulder(b,-1,crown-mm(dr))
        row=[a,b,l,r,left,right]
        if i==3:
            p=shoulder(b,-1,(8*crown-tl[1])/7)
            p+=np.array([-5,11])*(((shift-(p[1]-b[1])//11+16)%32)-16)
            row[4]=shoulder(a,1,crown-mm(54))
            row[5]=p
            row.append(p+(tl-p)//8)
        rows.append(np.array(row)/q)
    return rows

def far_geometry(m,near):
    # Remap only the interior of the original rectangle. All four corners,
    # both side returns and the original rock UV projection stay in place.
    rect=m.p[[37,45,46,39],:2].copy()
    rows=outlines(near,rect)
    rock=np.vstack([rect]+[r[[0,1,4,5]] for r in rows]+[r[6:] for r in rows[2:]])
    faces=np.array([
        (0,1,5),(0,5,4),(0,4,3),(4,6,12),(6,7,12),(3,12,14),
        (5,8,12),(1,9,8),(5,1,8),(1,2,9),(9,2,17),(9,17,11),(11,17,10),
        (12,8,13),(8,17,13),(13,17,16),(13,16,15),(14,15,3),(15,16,3),
        (3,16,18),(3,18,20),(3,19,2),(19,17,2)])
    tri=rock[faces]
    assert (cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])>0).all()
    m.t[17:40]=faces+39
    m.p[39:60,:2]=rock
    m.uv[39:60]=(rock*[235,-240]+[311,885])/1024
    ft=vt=0
    for k,row in enumerate(rows):
        # Reuse the existing 60 front attribute slots, including UV splits.
        order=[0,1,2,3,2,3,5,4,2]
        tri=[[0,1,3],[0,3,2],[4,5,6],[8,6,7]]
        if k in [0,1]:
            order.append(5)
            tri[3][1]=9
        if k==3:
            order.append(6)
            tri.append([7,6,9])
        m.p[vt:vt+len(order),:2]=row[order]
        m.t[ft:ft+len(tri)]=np.array(tri)+vt
        lip=slice(ft,ft+2)
        dark=slice(ft+2,ft+len(tri))
        m.set_uv(lip,lip_uv(m.p[m.t[lip],:2].astype(float),far_light[k],57))
        m.set_uv(dark,tile(m.p[m.t[dark],:2].astype(float),[shadow[0],shadow[1],(1005,419),shadow[3]][k],[24,22,20,20][k]))
        ft+=len(tri)
        vt+=len(order)
    return rows

def build():
    out.mkdir(exist_ok=True)
    near,far=[approved(i) for i in [0,1]]
    near_uv(near)
    rows=far_geometry(far,near)
    for name,m in zip(names,[near,far]):
        (out/(name+'.glb')).write_bytes(m.raw)
    return rows

if __name__=='__main__':
    import sys
    sys.modules['make']=sys.modules[__name__]
    from audit import check, write_notes
    from render import publication
    build()
    results=check()
    publication()
    write_notes(*results)
