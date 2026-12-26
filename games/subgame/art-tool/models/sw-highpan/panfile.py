"""Patch the two finished GLBs. All UVs are stored in glTF's top-down convention."""
from pathlib import Path
from io import BytesIO
from hashlib import sha256
import json
import struct
import numpy as np
from PIL import Image
import bake
from jpeg_blocks import splice

ROOT = Path(__file__).resolve().parent
SOURCE, OUT = ROOT/'art/projection', ROOT/'out'
NAMES = ('sw-highpan.glb','sw-highpan-far.glb')
DIGESTS = ('bee25ec91dec3f1ebc2094df9b563bb2fd6973810abe1aa9ad76af223d7bd039',
           '8df8b21f327fef28624c1b183b8caf222af716b52ebf91ebb2c5ea5afb25bc54')


class Pan:
    def __init__(self, path):
        self.path = path
        self.data = path.read_bytes()
        magic, ver, size, n, tag = struct.unpack_from('<4s4I',self.data)
        assert magic==b'glTF' and ver==2 and size==len(self.data) and tag==0x4e4f534a
        self.start = 28+n
        self.js = self.data[20:20+n]
        d = self.doc = json.loads(self.js)
        assert struct.unpack_from('<I4s',self.data,20+n)==(size-self.start,b'BIN\0')
        self.buf = self.data[self.start:]
        assert 0 <= len(self.buf) - d['buffers'][0]['byteLength'] < 4
        p, = d['meshes'][0]['primitives']
        assert d['nodes']==[{'mesh':0,'name':'hard'}] and d['meshes'][0]['name']=='hard'
        assert p['attributes']==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2) and p['indices']==3
        assert d['images'][0]['bufferView']==4
        self.views = d['bufferViews']
        self.off = self.views[4]['byteOffset']
        self.end = self.off+self.views[4]['byteLength']
        assert self.end == d['buffers'][0]['byteLength'] and not any(self.buf[self.end:])
        self.jpg = self.buf[self.off:self.end]
        self.atlas = np.asarray(Image.open(BytesIO(self.jpg)))
        assert self.atlas.shape == (1024,1024,3)
        self.xyz = np.frombuffer(self.view(0),'<f4').reshape(-1,3)
        self.uv = np.frombuffer(self.view(2),'<f4').reshape(-1,2)
        self.f = np.frombuffer(self.view(3),'<u2').reshape(-1,3)
        # Identify the two main slopes geometrically. The boss and the lip
        # have their own vertices at the same positions along the join.
        h = self.xyz[self.f,1]
        self.bowl = (h.max(1)<=20) & (h.max(1)>8.3) & (h.min(1)<12)
        self.rows = np.unique(self.f[self.bowl])
        self.rest = np.unique(self.f[~self.bowl])
        self.far = len(self.f) == 118
        assert (len(self.f), self.bowl.sum(),len(self.rows)) == ((118,40,33) if self.far else (420,56,48))
        assert len(np.intersect1d(self.rows,self.rest)) == 0
        assert len(self.rows)+len(self.rest) == len(self.uv)

    def view(self,i):
        v = self.views[i]
        return self.buf[v['byteOffset']:v['byteOffset']+v['byteLength']]

    def flat_uv(self):
        # glTF +Z points toward the viewer, hence -Z goes down the page
        # when viewed from directly below with +X to the right.
        xy = self.xyz[self.rows][:,[0,2]].astype(float)
        return ((xy*[bake.U,-bake.V] + [bake.X,bake.Y])/1024).astype('<f4')

    def prefix(self,length):
        # Keep the literal JSON and its spacing. Only the image length
        # and the buffer/container length fields need to change.
        n = self.off+length
        js = self.js
        for old, new in [(len(self.jpg),length), (self.end,n)]:
            key = b'"byteLength":'+str(old).encode()
            assert js.count(key)==1 and len(str(old))==len(str(new))
            js = js.replace(key,b'"byteLength":'+str(new).encode())
        n += -n%4
        return (self.data[:8]+struct.pack('<I',self.start+n)+self.data[12:20]+
                js+struct.pack('<I',n)+b'BIN\0')

    def write(self,jpg):
        # No unpacking or serialising of mesh data, including the UVs.
        mesh = self.buf[:self.off]
        (OUT/self.path.name).write_bytes(self.prefix(len(jpg))+mesh+jpg+b'\0'*(-len(jpg)%4))


def source(i):
    p = Pan(SOURCE/NAMES[i])
    assert sha256(p.data).hexdigest()==DIGESTS[i]
    return p


def disc_tiles():
    # Distance to the nearest point of each 4:2:0 JPEG tile. Leave at
    # least 9 texels outside the disc for minification and filtering.
    j,i = np.mgrid[0:1024:16,0:1024:16]
    dx = np.maximum(abs(i+8-bake.X)-8,0)/bake.U
    dy = np.maximum(abs(j+8-bake.Y)-8,0)/bake.V
    return np.hypot(dx,dy) < 151.25


def patch():
    OUT.mkdir(exist_ok=True)
    a,b = source(0),source(1)
    assert a.jpg==b.jpg
    jpg = splice(a.jpg,bake.paint(),disc_tiles())
    for level in (a,b):
        level.write(jpg)


def underside_stats(pan,load,radius,angle):
    # Texel centres inside the actual projected polygons. The near boss is
    # a separate piece of iron. The far bowl fills that small central gap.
    def polygon(n,r):
        half = np.pi/n
        return radius*np.cos(angle%(2*half)-half) <= r*np.cos(half)
    cover = polygon(24 if pan.far else 32,146)
    if not pan.far:
        cover &= ~polygon(8,14)
    gray = pan.atlas.mean(2)
    core = cover & (load>.85)
    bare = cover & (load==0)
    on_disc = load[cover]
    stats = dict(
        mean=gray[cover].mean(),
        wash=gray[bare & (radius<93)].mean(),
        rim_band=gray[bare & (radius>=123)].mean(),
        silver=gray[core & (gray>100)].mean(),
        ink=gray[core & (gray<100)].mean(),
        stroke_fraction=(on_disc>=.5).mean(),
        opacity_weighted_fraction=on_disc.mean())
    assert 60 <= stats['mean'] <= 80
    for area,expected in [('wash',75), ('rim_band',45), ('silver',170), ('ink',30)]:
        assert abs(stats[area]-expected) < 4, stats
    assert .25 <= stats['stroke_fraction'] <= .30
    return {k:round(float(v),5) for k,v in stats.items()}


def matched(before,after):
    assert before==after
    return dict(bytes=len(before),before_sha256=sha256(before).hexdigest(),
                after_sha256=sha256(after).hexdigest())


def prove():
    # The entire BIN chunk up to the JPEG is fixed, with no UV exceptions.
    # Compare the header and original JSON literally, allowing only the four
    # lengths that depend on the size of the JPEG.
    strokes=np.array(bake.STROKES)
    _,start,end,width,tips=strokes.T
    length=end-start
    assert 10 <= (width>0).sum() <= 14 and 5 <= (width<0).sum() <= 7
    for values,lo,hi in [(length,60,180),(abs(width),4,12),(tips,3,6)]:
        assert np.all((lo<=values)&(values<=hi))
    spec=dict(angle_from_horizontal=bake.ANGLE,
              pale_strokes=int((width>0).sum()),ink_strokes=int((width<0).sum()),
              lengths_m=[int(length.min()),int(length.max())],
              widths_m=[int(min(abs(width))),int(max(abs(width)))],
              bristle_groups=[int(tips.min()),int(tips.max())])
    records=[]
    shared=None
    j,i = np.mgrid[.5:1024,.5:1024].astype('f')
    x,y=(i-bake.X)/bake.U,(j-bake.Y)/bake.V
    _,load,_ = bake.layers(x,y)
    radius,angle = np.hypot(x,y),np.arctan2(y,x)
    paint = disc_tiles().repeat(16,0).repeat(16,1)
    # Chroma upsampling from 4:2:0 can affect one extra pixel on each edge.
    bleed = np.logical_or.reduce([np.roll(paint,(y,x),axis=(0,1))
                                  for y in (-1,0,1) for x in (-1,0,1)])
    for i,name in enumerate(NAMES):
        old,new = source(i),Pan(OUT/name)
        assert old.start==new.start and old.off==new.off
        assert old.prefix(len(new.jpg))==new.data[:new.start]
        payload = matched(old.buf[:old.off],new.buf[:new.off])
        views = {key:matched(old.view(k),new.view(k))
                 for k,key in enumerate(('POSITION','NORMAL','TEXCOORD_0','indices'))}
        assert new.uv[new.rows].tobytes()==old.flat_uv().tobytes()
        assert old.jpg != new.jpg
        assert shared is None or new.jpg==shared
        shared=new.jpg
        # Protect even the bounding boxes of non-bowl triangles with
        # eight additional pixels of mip bleed in every direction.
        protect=np.zeros((1024,1024),bool)
        for tri in old.uv[old.f[~old.bowl]]*1024:
            u,v=np.floor(tri.min(0)).astype(int)-8
            r,b=np.ceil(tri.max(0)).astype(int)+8
            protect[v:b,u:r]=True
        assert np.array_equal(old.atlas[~bleed],new.atlas[~bleed])
        fixed = matched(old.atlas[protect].tobytes(),new.atlas[protect].tobytes())
        stats = underside_stats(new,load,radius,angle)
        rec = dict(file=name,source=str(old.path.relative_to(ROOT)),
                   source_sha256=sha256(old.data).hexdigest(),
                   result_sha256=sha256(new.data).hexdigest(),
                   header_changes='Only GLB, BIN, buffer and JPEG view lengths',
                   mesh=payload,views=views,uv_pairs=len(new.uv),changed_uv_pairs=0,
                   other_islands_rgb_with_8px_border=fixed,
                   texels_checked_outside_paint=int((~bleed).sum()),
                   jpeg_sha256=sha256(shared).hexdigest(),brush=spec,underside=stats)
        print(name, payload['bytes'], 'identical mesh bytes,', len(new.uv),'unchanged UV pairs')
        print(stats)
        records.append(rec)
    (ROOT/'proof.json').write_text(json.dumps(records,indent=2)+'\n')
    return records


if __name__=='__main__':
    prove()
