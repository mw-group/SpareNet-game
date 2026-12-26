"""Rebuild the three Dropfields distance meshes and proof sheet. Python + NumPy + Pillow."""
from pathlib import Path
import hashlib
import io
import json
import struct
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
REF, OUT = ROOT / "refs", ROOT / "out"
NAMES = ("sw-chairs", "sw-crest-a", "sw-crest-b")
ATLAS = (REF / "drop.jpg").read_bytes()
SIZE = 1024


def read_glb(path):
    data = path.read_bytes()
    tag, v, total, n, kind = struct.unpack_from('<4sIII4s', data)
    assert tag == b'glTF' and v == 2 and total == len(data) and kind == b'JSON'
    gl = json.loads(data[20:20+n])
    length, kind = struct.unpack_from('<I4s', data, 20+n)
    assert kind == b'BIN\0' and length == len(data)-28-n
    binary = data[28+n:]

    def view(i):
        b = gl['bufferViews'][i]
        offset = b.get('byteOffset', 0)
        return binary[offset:offset + b['byteLength']]

    def array(i):
        a = gl['accessors'][i]
        return np.frombuffer(view(a['bufferView']), {5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],
                             offset=a.get('byteOffset', 0)).reshape(a['count'], -1)

    prim = gl['meshes'][0]['primitives'][0]
    p,n,t = [array(prim['attributes'][s]).astype(float) for s in ('POSITION','NORMAL','TEXCOORD_0')]
    f = array(prim['indices']).reshape(-1,3)
    jpg = view(gl['images'][0]['bufferView'])
    return p,n,t,f,jpg


def components(p, f):
    """Face components after joining positions across UV splits."""
    groups = []
    for i, face in enumerate(f):
        pts = set(map(tuple, p[face].round(5)))
        faces = [i]
        keep = []
        for other, ids in groups:
            if other & pts:
                pts.update(other)
                faces.extend(ids)
            else:
                keep.append((other,ids))
        groups = keep + [(pts,faces)]
    return sorted([sorted(ids) for _,ids in groups])


class Mesh:
    """Face corners are written in glTF axes. Atlas coordinates are pixel edges from top left."""
    def __init__(self):
        self.corners = {}
        self.indices = []
        self.reverse = False
        self.reflect_x = None

    def tri(self, a, b, c, uv):
        if self.reflect_x is not None:
            a,b,c = [(2*self.reflect_x-x,y,z) for x,y,z in (a,b,c)]
        if self.reverse != (self.reflect_x is not None):
            b,c,uv = c,b,[uv[0],uv[2],uv[1]]
        n = np.cross(np.subtract(b,a), np.subtract(c,a))
        assert np.linalg.norm(n) > 0.0001
        n /= np.linalg.norm(n)
        for xyz, st in zip((a,b,c),uv):
            v = (*xyz, *n, st[0]/SIZE, st[1]/SIZE)
            self.indices.append(self.corners.setdefault(v, len(self.corners)))

    def quad(self, a,b,c,d, box, flip=False):
        if np.ndim(box)==1:
            l,t,r,bottom = box
            box = [(l,bottom),(r,bottom),(r,t),(l,t)]
        q = [a,b,c,d]
        for f in ([(0,1,3),(1,2,3)] if flip else [(0,1,2),(0,2,3)]):
            self.tri(*(q[i] for i in f), [box[i] for i in f])

    def write(self, name):
        views, access, blob = [], [], bytearray()

        def append(raw, target=None):
            blob.extend(bytes(-len(blob) % 4))
            v = dict(buffer=0, byteOffset=len(blob), byteLength=len(raw))
            if target:
                v.update(target=target)
            blob.extend(raw)
            views.append(v)
            return len(views)-1

        verts = np.array(list(self.corners), dtype='<f4')
        for a,kind in [(verts[:,:3],'VEC3'), (verts[:,3:6],'VEC3'), (verts[:,6:],'VEC2'),
                       (np.array(self.indices,dtype='<u2'),'SCALAR')]:
            element = kind=='SCALAR'
            item = dict(bufferView=append(a.tobytes(), 34963 if element else 34962),
                        componentType=5123 if element else 5126, count=len(a),type=kind)
            if not access:
                item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            access.append(item)
        image = append(ATLAS)
        prim = dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0,mode=4)
        mat = dict(name='set',doubleSided=True,extensions={'KHR_materials_unlit':{}},
                   pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))
        g = dict(asset=dict(version='2.0',generator='Dropfields / make.py'),
                 scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='hard',mesh=0)],
                 meshes=[dict(name='hard',primitives=[prim])], materials=[mat],
                 extensionsUsed=['KHR_materials_unlit'],textures=[dict(source=0)],
                 images=[dict(bufferView=image,mimeType='image/jpeg')],accessors=access,
                 bufferViews=views, buffers=[dict(byteLength=len(blob))])
        js = json.dumps(g,separators=(',',':')).encode('utf8')
        js += b' ' * (-len(js) % 4)
        blob.extend(bytes(-len(blob) % 4))
        data = struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')
        path = OUT / (name+'-far.glb')
        path.write_bytes(data + js + struct.pack('<I4s',len(blob),b'BIN\0') + blob)
        return path


# Atlas swatches in the supplied Dropfields sheet. Repeated joinery shares UVs.
SPINDLES = (407.5,459.5,528.5,546.5)
BOARDS = (392,686,529,873)
LEG = (985,9,1015,192)
POST = (929,9,965,192)
SMALL = (56,890,88,1014)
DARK = (759,691,830,1011)
WARM = (683,735,738,969)


def chairs():
    m = Mesh()
    # Horizontal centre, rear/seat/crown half-width, height, rake, toe, back painting.
    chairs = [
        (-1.627,.292,.310,.323,1.065,-.408,.417, SPINDLES),
        (-.523,.302,.320,.268,.980,-.373,.435, (238,559,519,674)),
        (.425,.264,.282,.308,1.100,-.450,.450, BOARDS),
        (1.619,.297,.315,.304,1.022,-.390,.408, (528.5,459.5,407.5,546.5))]
    for i,(x,w,s,k,h,z,reach,print_uv) in enumerate(chairs):
        # The diagonals give the back a shallow fold and the seat a rolled lip.
        # Alternate the leading fold so the profiles still read when aligned.
        m.reflect_x = x if i%2 else None
        a,b = (x-w,.403,-.100), (x+w,.434,-.194)
        c,d = (x+s,.630,.232), (x-s,.598,.291)
        l,r = (x-k,h,z), (x+k,h,z+.121)
        m.quad(a,b,r,l,print_uv)
        m.quad(d,c,b,a, (232,1000,380,982))
        # A foot at each corner, with opposing tapers in each pair.
        m.tri(d,(x-s+.125,.476,.072),(x-s+.065,0,reach-.039),
              [(6,887),(42,887),(23,1016)])
        m.tri(c,(x+s-.016,0,reach),(x+s-.128,0,reach-.187),
              [(23,887),(6,1017),(42,1017)])
        m.tri(a,(x-w+.007,0,-.141),(x-w+.137,0,-.065),
              [(1000,6),(983,196),(1018,196)])
        m.tri(b,(x+w-.108,.419,.012),(x+w-.074,0,-.135),
              [(983,6),(1018,6),(1000,196)])
    return m


def turned(m, foot, tip, uv):
    """A three-sided shaft, with the lower ends buried in the crest."""
    for i in range(3):
        j = (i+1)%3
        m.quad(foot[i],foot[j],tip[j],tip[i],uv)


def crest_a():
    m = Mesh()
    # Inverted chair. Backrest folds into the seat along its original hinge.
    a,b = (-1.876,-.242,-.083), (-1.300,-.291,-.243)
    c,d = (-1.283,.301,-.357),(-1.842,.350,-.020)
    e,f = (-1.649,.285,.379),(-1.084,.212,.133)
    g = (-1.068,.330,.145)
    m.quad(b,a,d,c,(411,465,525,544))
    m.quad(d,e,g,c,[(545,933),(545,771),(739,771),(739,933)])
    m.tri(e,f,g,[(237,1006),(376,1014),(376,981)])
    # Splayed feet. Each is biased across both axes, with a twist through the stem.
    stems = [
        (d,(-1.779,.355,-.169),(-1.874,.951,-.186),(-1.750,.950,-.129)),
        ((-1.349,.328,-.196),c,(-1.312,.934,-.479),(-1.181,.939,-.417)),
        (e,(-1.576,.365,.226),(-1.664,1.014,.327),(-1.530,1.018,.390)),
        ((-1.145,.356,-.014),g,(-1.102,.927,.112),(-.974,.923,.052))]
    for bl,br,tl,tr in stems:
        m.quad(bl,br,tr,tl,LEG)

    # Raked headboard. Cut the curved top of the original illustration to the rail.
    a,b = (-.984,-.282,-.109),(.366,-.282,.105)
    c,d = (-.277,1.160,-.015),(.582,.842,.133)
    l,r = (-.197,1.446,.033),(.702,1.110,.166)
    apex = (.258,1.477,.127)
    m.quad(a,b,d,c,[(546,986),(738,932),(722,692),(562,692)])
    m.tri(c,d,apex,[(240,672),(520,672),(380,562)])
    m.tri(c,apex,l,[(240,672),(380,562),(240,601)])
    m.tri(apex,d,r,[(380,562),(520,672),(520,601)])
    # Outside faces run the full depth of each post.
    for side,(base,joint,neck,high,inner,heel,back) in enumerate([
            (a,c,l,(-.205,1.896,.006),(-.063,1.928,-.017),(-.959,-.282,-.265),(-.167,1.845,-.158)),
            (b,d,r,(1.001,1.500,.223),(.842,1.538,.171),(.391,-.282,-.051),(.988,1.333,-.007))]):
        m.reverse = bool(side)
        u,v = (930,965) if not side else (965,930)
        m.tri(base,joint,neck,[(u,192),(v,110),(v,73)])
        m.tri(base,neck,high,[(u,192),(v,73),(u,9)])
        m.tri(high,neck,inner,[(u,9),(v,73),(v,9)])
        m.quad(heel,base,high,back, POST)

    m.reverse = False

    # Buried corner and turned table leg.
    a,b = (.746,-.290,-.077),(.804,-.290,.074)
    c,d = (1.796,-.290,-.480),(1.854,-.290,-.329)
    top = (1.203,.717,-.146)
    m.tri(b,d,top,[(545,743),(545,960),(738,831)])
    m.tri(c,a,top,[(545,960),(545,743),(738,831)])
    m.tri(a,b,top,[(237,1011),(237,984),(376,998)])
    m.tri(d,c,top,[(237,1011),(237,984),(376,998)])
    turned(m, [(1.429,-.291,.468),(1.623,-.291,.498),(1.548,-.291,.293)],
              [(1.722,1.174,.372),(1.890,1.174,.392),(1.804,1.174,.216)],LEG)
    return m


def crest_b():
    m = Mesh()
    # Wardrobe. Door rails follow the cropping of the tilted cabinet, not the ground.
    a,b,c,d = (-.827,-.298,.060),(.375,-.298,.035),(-.838,-.298,-.456),(.365,-.298,-.481)
    e,f,g,h = (-1.860,1.784,.122),(-.773,2.300,.087),(-1.885,1.777,-.456),(-.787,2.300,-.498)
    m.quad(a,b,f,e,[(649,269),(806,330),(806,8),(649,8)])
    m.quad(b,d,h,f,(620,702,710,996))
    m.quad(d,c,g,h,[(548,1011),(729,951),(729,691),(548,691)])
    m.quad(c,a,e,g,WARM)
    m.quad(e,f,h,g,(396,749,526,811))

    # Clock. The painted cornice takes the place of the projecting bonnet.
    a,b,c,d = (.606,-.265,-.060),(1.088,-.265,.016),(.667,-.265,-.446),(1.149,-.265,-.369)
    e,f,g,h = (.929,1.500,.030),(1.460,1.366,.128),(.994,1.492,-.416),(1.571,1.369,-.334)
    m.quad(a,b,f,e,(819,10,911,303))
    m.quad(b,d,h,f,(620,702,710,996))
    m.quad(d,c,g,h,WARM)
    m.quad(c,a,e,g,DARK)
    m.quad(e,f,h,g,(396,742,526,818))

    # Bentwood chair: three spindle folds, pierced through to sky, tied by one bow.
    low = [(.024,-.185,.267),(.098,-.185,.130),(.283,-.185,.259),
           (.356,-.185,.137),(.549,-.185,.279),(.623,-.185,.142)]
    mid = [(.012,.766,.348),(.158,.766,.411),(.293,.814,.358),
           (.413,.814,.414),(.531,.766,.370),(.671,.766,.435)]
    for i in (0,2,4):
        m.quad(low[i],low[i+1],mid[i+1],mid[i],SMALL)
    left,right = (.078,.946,.461),(.639,.965,.487)
    tex = [(412,488),(431,485),(461,482),(475,482),(504,485),(523,488)]
    for i in (0,1,3,4):
        high,uv = (left,(412,464)) if i<2 else (right,(523,464))
        m.tri(mid[i],mid[i+1],high,[tex[i],tex[i+1],uv])
    m.quad(mid[2],mid[3],right,left,[tex[2],tex[3],(523,464),(412,464)])
    turned(m, [(1.668,-.238,.113),(1.848,-.238,.155),(1.795,-.238,-.051)],
              [(1.695,.969,.159),(1.878,.969,.071),(1.697,.969,-.042)],POST)
    return m


# Small CPU rasteriser. The input is the saved file, including its JPEG and UVs.
class Model:
    def __init__(self,path):
        self.path = path
        self.p,self.n,self.uv,self.faces,jpg = read_glb(path)
        assert jpg==ATLAS
        self.sha = hashlib.sha256(jpg).hexdigest()
        self.image = Image.open(io.BytesIO(jpg)).convert('RGB')
        assert self.image.size == (SIZE,SIZE)
        self.maps = [np.asarray(self.image)]
        while len(self.maps[-1])>1:
            a = self.maps[-1].astype(np.uint16)
            self.maps.append(((a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2]+2)//4).astype(np.uint8))

    def sample(self,st,level):
        tex = self.maps[level]
        x,y = (st*len(tex)-.5).T
        i,j = np.floor(x).astype(int),np.floor(y).astype(int)
        s,t = (x-i)[:,None],(y-j)[:,None]
        I,J = (i+1)%len(tex),(j+1)%len(tex)
        return (1-t)*((1-s)*tex[j,i]+s*tex[j,I])+t*((1-s)*tex[J,i]+s*tex[J,I])

    def render(self, angle, scale, w,h, center, pitch=0, distance=None, ink=False,
               aa=2, cull=False):
        # Project onto camera right, up, and towards observer. Pixel centres are at +0.5.
        a,b = np.deg2rad((angle,pitch))
        s,c = np.sin(a),np.cos(a)
        t,u = np.sin(b),np.cos(b)
        matrix = np.array([[c,0,-s],[-s*t,u,-c*t],[s*u,t,c*u]])
        p = (self.p-center)@matrix.T
        w,h = w*aa,h*aa
        inv_z = 1/(1-p[:,2]/distance) if distance else np.ones(len(p))
        xy = p[:,:2]*inv_z[:,None]*[aa*scale,-aa*scale]+[w/2-.5,h/2-.5]
        pix = np.zeros((h,w,4),dtype=np.uint8)
        depth = np.full((h,w),-np.inf)
        for face in self.faces:
            v = xy[face]
            x0,y0 = np.maximum(0,np.ceil(v.min(0)).astype(int))
            x1,y1 = np.minimum([w,h],np.floor(v.max(0)).astype(int)+1)
            if x0>=x1 or y0>=y1:
                continue
            (dx,dy),(ex,ey) = v[1:]-v[0]
            det = dx*ey-ex*dy
            if abs(det)<1e-6 or (cull and det>0):
                continue
            y,x = np.ogrid[y0:y1,x0:x1]
            i = (ey*(x-v[0,0])-ex*(y-v[0,1]))/det
            j = (dx*(y-v[0,1])-dy*(x-v[0,0]))/det
            mask = (i>=-1e-7)&(j>=-1e-7)&(i+j<=1.0000001)
            iy,ix = np.nonzero(mask)
            if not len(ix):
                continue
            bary = np.column_stack((1-i[mask]-j[mask],i[mask],j[mask]))
            if distance:
                bary *= inv_z[face]
                bary /= bary.sum(1)[:,None]
            iy,ix = iy+y0,ix+x0
            z = bary@p[face,2]
            win = z>depth[iy,ix]
            iy,ix = iy[win],ix[win]
            if not len(ix):
                continue
            depth[iy,ix] = z[win]
            if not ink:
                uv = self.uv[face]
                st = bary[win]@uv
                deriv = np.array([[ey,-dy],[-ex,dx]])@(uv[1:]-uv[0]) * SIZE/det
                footprint = np.sqrt(np.max((deriv*deriv).sum(1)))
                lod = min(9.99,math.log2(max(1,footprint)))
                level = int(lod)
                rgb = self.sample(st,level)
                rgb += (lod-level)*(self.sample(st,level+1)-rgb)
                pix[iy,ix,:3] = np.rint(rgb).astype(np.uint8)
            pix[iy,ix,3] = 255
        return Image.fromarray(pix).resize((w//aa,h//aa),Image.Resampling.LANCZOS)


def build():
    OUT.mkdir(exist_ok=True)
    models = []
    for name,fn,limit in zip(NAMES,(chairs,crest_a,crest_b),(32,38,38)):
        near = Model(REF/(name+'.glb'))
        far = Model(fn().write(name))
        assert len(far.faces)<=limit
        models.append((near,far))
    return models


def sheet(models):
    """All views in each pair share one projection, world centre and scale."""
    paper,ink,oxide = '#F7F4EC','#292722','#8F472F'
    quiet,rule = '#665F56','#CBC5B7'
    canvas = Image.new('RGB',(1600,1472),paper)
    draw = ImageDraw.Draw(canvas)

    def line(x0,y0,x1,y1,colour=rule,width=1):
        draw.line((x0,y0,x1,y1),fill=colour,width=width)

    def label(x,y,word,size,colour=ink,anchor='lm',font='sans',spacing=0):
        preferred = {'sans':'Arial.ttf','bold':'Arial Bold.ttf','book':'Georgia.ttf',
                     'italic':'Georgia Italic.ttf','mono':'Menlo.ttc'}[font]
        fallback = 'DejaVuSerif.ttf' if font in ('book','italic') else 'DejaVuSans.ttf'
        for path in (preferred,fallback):
            try:
                face = ImageFont.truetype(path,size)
                break
            except OSError:
                face = ImageFont.load_default(size)
        if not spacing:
            draw.text((x,y),word,fill=colour,font=face,anchor=anchor)
            return
        advance = [face.getlength(c)+spacing for c in word]
        x -= {'l':0,'r':1,'m':.5}[anchor[0]]*(sum(advance)-spacing)
        for char,dx in zip(word,advance):
            draw.text((x,y),char,font=face,fill=colour,anchor='lm')
            x += dx

    def put(model, x, y, angle, scale, frame, centre, reference, pitch=0, dist=None):
        img = model.render(angle,scale,*frame,centre,pitch=pitch,distance=dist,ink=bool(dist),
                           aa=4,cull=reference)
        canvas.paste(img,(int(x-img.width/2),int(y-img.height/2)),img)

    label(48,62,'Dropfields',57,font='book')
    line(352,37,352,89)
    label(378,50,'FAR FORMS',16,oxide,font='bold',spacing=2)
    label(378,79,'45–120 m',21,quiet,font='book')
    label(1552,50,'UNLIT   /   SHARED ATLAS',13,quiet,'rm','bold',2)
    label(1552,80,'drop.jpg     1024 × 1024',17,ink,'rm','mono')
    line(48,118,1552,118,ink,2)

    # Columns are proportionate to the horizontal span at each azimuth.
    panels=[(48,727,0,'FRONT',340),(743,1303,45,'45°',298),(1320,1552,90,'SIDE',116)]
    for l,r,angle,title,w in panels:
        label((l+r)/2,146,title,15,ink,'mm','bold',2)
        line(l,166,r,166)
        for j in range(2):
            label(l+(r-l)*(.25+.5*j),187,['NEAR','FAR'][j],12,[quiet,oxide][j],'mm','bold',2)
    for i,((near,far),top,mid,ht) in enumerate(zip(models,[221,412,693],[318,557,859],[122,218,248])):
        label(48,top,'0'+str(i+1),15,oxide,font='bold',spacing=1)
        label(87,top,far.path.stem,23,ink,font='book')
        label(1552,top,f'{len(near.faces)}  →  {len(far.faces)} triangles',16,quiet,'rm','sans')
        line(300,top,1360,top)
        center = (near.p.min(0)+near.p.max(0))*.5
        for l,r,angle,_,w in panels:
            for j,model in enumerate((near,far)):
                put(model,l+(r-l)*(.25+.5*j),mid,angle,77,(w,ht),center,j==0,pitch=4 if angle==45 else 0)
        for x in (735,1311):
            line(x,top+32,x,mid+ht//2-7,'#DED9CD')
    line(48,1002,1552,1002,ink,2)
    label(48,1043,'Silhouettes',30,font='book')
    label(1552,1045,'FRONT   /   70° HORIZONTAL FIELD OF VIEW',13,quiet,'rm','bold',1)
    for i,(near,far) in enumerate(models):
        center = (near.p.min(0)+near.p.max(0))*.5
        x=387+464*i
        label(x,1093,far.path.stem,19,ink,'mm','book')
        line(x-218,1114,x+218,1114)
        for j,model in enumerate((near,far)):
            cx = x+(-112 if not j else 112)
            label(cx,1136,['NEAR','FAR'][j],12,[quiet,oxide][j],'mm','bold',2)
            for y,d in [(1246,25),(1388,50)]:
                scale = 800/math.tan(math.radians(35))/d
                put(model,cx,y,0,scale,(224,162 if d==25 else 94),center,j==0,dist=d)
    for y,d in [(1246,25),(1388,50)]:
        label(48,y,str(d)+' m',23,quiet,font='book')
    line(48,1334,1552,1334)
    line(48,1450,1552,1450,ink)
    canvas.save(OUT/'sheet.png')


def verify(near, far):
    p, f = far.p, far.faces
    assert np.isfinite(p).all() and np.all((far.uv>=0) & (far.uv<=1))
    tri = p[f]
    edges = tri[:,[1,2,0]] - tri
    normals = np.cross(edges[:,0],edges[:,1])
    area2 = np.linalg.norm(normals,axis=1)
    assert np.all(area2 / np.linalg.norm(edges,axis=2).max(1) > .04)
    assert np.allclose(far.n[f], (normals / area2[:,None])[:,None,:], atol=1e-5)
    # Check winding and test each edge against the interior of every other triangle.
    seen = set()
    a, b = edges[:,0], -edges[:,2]
    for face in tri:
        for origin,end in zip(face,face[[1,2,0]]):
            directed = (tuple(origin),tuple(end))
            assert directed not in seen
            seen.add(directed)
            delta = end-origin
            h = np.cross(delta,b)
            det = (a*h).sum(1)
            offset = origin-tri[:,0]
            q = np.cross(offset,a)
            div = np.where(np.abs(det)>1e-10,det,np.inf)
            u,v,t = [(s*r).sum(1)/div for s,r in [(offset,h),(delta,q),(b,q)]]
            eps=1.e-6
            assert not np.any((u>eps)&(v>eps)&(u+v<1-eps)&(t>eps)&(t<1-eps))

    def bounds(m):
        parts=[]
        for ids in components(m.p,m.faces):
            points = m.p[m.faces[ids]].reshape(-1,3)
            parts.append([points.min(0),points.max(0),np.ptp(points,axis=0)])
        return np.array(parts)
    original, current = bounds(near), bounds(far)
    assert current.shape == original.shape
    error = np.max(np.abs(original-current))
    assert error < .03
    assert np.all(np.abs(current[:,2]/original[:,2]-1)<.05)

    # Evaluate visible, unlit sRGB luma with equal weight for eight azimuths.
    center = (near.p.min(0)+near.p.max(0))*.5
    def brightness(m):
        values=[]
        for angle in range(0,360,45):
            rgb = np.asarray(m.render(angle,72,320,210,center,cull=m is near))
            weight = rgb[:,:,3]/255
            values.append(np.average(rgb[:,:,:3]@[.2126,.7152,.0722],weights=weight))
        return np.array(values)
    a,b = brightness(near),brightness(far)
    change = b.mean()/a.mean()-1
    print(far.path.name, len(f),'triangles',len(current),'shells',
          f'max bounds/size deviation {error*1000:.2f} mm',
          'luma change (%)',((b/a-1)*100).round(2))
    assert abs(change) < .06
    return len(current),error*1000,change


def notes(models):
    text = ['# Dropfields · Far forms','',
            '| File | Triangles | Shells | Max. bounds or size error | Mean brightness change |',
            '| --- | ---: | ---: | ---: | ---: |']
    for near,far in models:
        count,err,change = verify(near,far)
        text.append(f'| `{far.path.name}` | {len(far.faces)} | {count} | {err:.2f} mm | {change:+.1%} |')
    text += ['', 'Shells are counted by shared positions across UV seams. Bounds include each piece below ground. Brightness compares unlit sRGB luma across eight views, 45° apart.',
             '', '## Shared atlas', '',
             f'Each `hard` mesh uses one unlit `set` material. The 1024 × 1024 JPEG is unchanged ({len(ATLAS):,} bytes). Repeated parts reuse the original atlas regions.',
             '', 'SHA-256 of the source and JPEG bytes extracted from each GLB', '', '```',
             f'{hashlib.sha256(ATLAS).hexdigest()}  refs/drop.jpg']
    for _,far in models:
        text.append(f'{far.sha}  {far.path.name}  image 0')
    text += ['```', '', '## Compromises','',
             'The row uses a single double-sided triangle per leg to keep all four feet on each chair within 32 triangles. These meet the seat at points and can thin out edge-on. Folded backs and spindles also use open surfaces instead of paired skins 3 cm apart. The headboard finials and clock cornice lose some shape.', '']
    (OUT/'notes.md').write_text('\n'.join(text),encoding='utf8')


if __name__ == '__main__':
    assets = build()
    notes(assets)
    sheet(assets)
