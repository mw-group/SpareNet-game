"""Pixel-centre renders from the shipped GLB. Run python3 strand_proof.py after export."""
import io, json, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from verify import matrix

VIEWS = {'front': 0, 'left-45': 45, 'right-45': -45,
         'left-90': 90, 'right-90': -90, 'back': 180}
W, H = 1280, 720
BG = (184, 179, 171)


class Asset:
    def __init__(self, path):
        data = Path(path).read_bytes()
        size, = struct.unpack_from('<I', data, 12)
        self.g = g = json.loads(data[20:20+size])
        self.views = []
        for v in g['bufferViews']:
            start = 28 + size + v.get('byteOffset', 0)
            self.views.append(data[start:start+v['byteLength']])
        self.textures = [np.array(Image.open(io.BytesIO(self.views[a['bufferView']])))
                         for a in g['images']]

    def accessor(self, i):
        a = self.g['accessors'][i]
        kind = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}
        return np.frombuffer(self.views[a['bufferView']], kind[a['componentType']]).reshape(a['count'], -1)

    def skin(self, action):
        g, read = self.g, self.accessor
        skin = g['skins'][0]
        nodes = [n.copy() for n in g['nodes']]
        if action != 'rest':
            clip = next(a for a in g['animations'] if a['name'] == action)
            for c in clip['channels']:
                target = c['target']
                value = read(clip['samplers'][c['sampler']]['output'])[0]
                nodes[target['node']][target['path']] = value.astype(float)
        world = {}
        def visit(i, parent):
            world[i] = parent @ matrix(nodes[i])
            for j in nodes[i].get('children', []):
                visit(j, world[i])
        for i in g['scenes'][0]['nodes']:
            visit(i, np.eye(4))
        bind = read(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        transforms = np.array([world[i] for i in skin['joints']]) @ bind
        for mesh in g['meshes']:
            for p in mesh['primitives']:
                a = {k:read(v) for k,v in p['attributes'].items()}
                mat = g['materials'][p['material']]
                cut = mat['name'] == 'hair_cut'
                if cut:
                    assert mat['alphaMode'] == 'MASK' and mat['alphaCutoff'] == .5 and mat['doubleSided']
                xyz = a['POSITION']
                pts = np.einsum('ni,nijk,nk->nj', a['WEIGHTS_0'], transforms[a['JOINTS_0']],
                                np.column_stack((xyz, np.ones(len(xyz)))))
                yield pts[:,:3], read(p['indices']).reshape(-1,3), a['TEXCOORD_0'], cut


def camera(parts, yaw):
    # glTF +Z faces the viewer. Place the camera on a 2.9 m radius circle.
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    rot = np.array([[c,0,s],[0,-1,0],[-s,0,c]])
    center = max(p[:,1].max() for p,*_ in parts) * .5
    coords = []
    for p,*_ in parts:
        camera_xyz = (p - [0,center,0]) @ rot
        d = 2.9 - camera_xyz[:,2]
        coords.append(np.column_stack((camera_xyz[:,:2]/d[:,None], 1/d)))
    y = np.concatenate([q[:,1] for q in coords])
    # Off-axis framing to fit exactly 576 pixels between crown and toe.
    f = H*.80/np.ptp(y)
    for q in coords:
        q[:,:2] *= f
        q[:,:2] += [W*.5, H*.5-f*(y.min()+y.max())*.5]
    return coords


def mipmaps(img):
    levels = [img.astype(np.float32)/255]
    c = levels[0][:,:,:3]
    c[:] = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
    while min(levels[-1].shape[:2]) > 1:
        h,w,k = levels[-1].shape
        levels.append(levels[-1].reshape(h//2,2,w//2,2,k).mean((1,3)))
    return levels


def sample(levels, uv, lod):
    # Texture filtering as in the GLB sampler, with no alpha-to-coverage or AA.
    lod = np.clip(lod, 0, len(levels)-1)
    color = np.zeros((len(uv), levels[0].shape[2]), np.float32)
    for i,tex in enumerate(levels):
        ids = np.flatnonzero(abs(lod-i) < 1)
        if not len(ids):
            continue
        h,w = tex.shape[:2]
        pos = uv[ids]*[w,h] - .5
        base = np.floor(pos).astype(int)
        (x,y), (u,v) = base.T, (pos-base).T
        a,b = (x+1)%w, (y+1)%h
        x,y = x%w, y%h
        u,v = u[:,None],v[:,None]
        col = ((1-u)*tex[y,x]+u*tex[y,a])*(1-v) + ((1-u)*tex[b,x]+u*tex[b,a])*v
        color[ids] += col*(1-abs(lod[ids]-i))[:,None]
    return color


def fragments(screen, faces, uv, levels, mip):
    # Evaluate one perspective-correct sample at each pixel centre in a
    # triangle. Keep the source triangle ID for per-strand continuity tests.
    tri = screen[faces]
    lo = np.maximum(0, np.ceil(tri[:,:,:2].min(1)-.5).astype(int))
    hi = np.minimum([W,H], np.floor(tri[:,:,:2].max(1)-.5).astype(int)+1)
    counts = np.maximum(0, hi-lo).prod(1)
    k = np.repeat(np.arange(len(tri)), counts)
    idx = np.arange(len(k)) - (np.cumsum(counts)-counts)[k]
    y,x = np.divmod(idx, (hi-lo)[k,0])
    x += lo[k,0]
    y += lo[k,1]
    a,b,c = tri.transpose(1,0,2)[:,:,:2]
    u,v = a-c,b-c
    det = u[:,0]*v[:,1]-u[:,1]*v[:,0]
    det[abs(det)<1.e-14] = np.nan
    dx = np.column_stack((v[:,1],-u[:,1]))/det[:,None]
    dy = np.column_stack((-v[:,0],u[:,0]))/det[:,None]
    ab = dx[k]*(x+.5-c[k,0])[:,None] + dy[k]*(y+.5-c[k,1])[:,None]
    bc = np.column_stack((ab,1-ab.sum(1)))
    ok = (bc >= -1.e-10).all(1)
    x,y,k,bc = x[ok],y[ok],k[ok],bc[ok]
    rw = tri[:,:,2]
    weights = bc*rw[k]
    depth = weights.sum(1)
    tex = uv[faces]
    coords = np.einsum('ij,ijk->ik',weights,tex[k])/depth[:,None]
    lod = np.zeros(len(k))
    if mip:
        scale = levels[0].shape[1::-1]
        for da in (dx,dy):
            delta = np.column_stack((da,-da.sum(1)))*rw
            dt = np.einsum('ij,ijk->ik',delta,tex)[k]-coords*delta.sum(1)[k,None]
            lod = np.maximum(lod, np.linalg.norm(dt*scale,axis=1)/depth)
        lod = np.log2(np.maximum(1,lod))
    color = sample(levels, coords, lod)
    if color.shape[1]==4:
        ok = color[:,3] >= .5
        x,y,k,depth,color = x[ok],y[ok],k[ok],depth[ok],color[ok,:3]
    return x,y,k,depth,color


def render(parts, levels, yaw, mip=True, only_cut=False):
    coord = camera(parts, yaw)
    depth = np.zeros((H,W))
    rgb = np.full((H,W,3),BG,dtype='uint8')
    mask = np.full((H,W), -1, int)
    for screen,(_,faces,uv,cut) in zip(coord,parts):
        if only_cut and not cut:
            continue
        x,y,k,d,color = fragments(screen, faces, uv, levels[int(cut)], mip)
        np.maximum.at(depth,(y,x),d)
        keep = d == depth[y,x]
        x,y = x[keep],y[keep]
        c = color[keep]
        srgb = np.where(c <= .0031308, 12.92*c, 1.055*c**(1/2.4)-.055)
        rgb[y,x] = np.rint(255 * srgb).astype('uint8')
        mask[y,x] = k[keep] if cut else -1
    return Image.fromarray(rgb), mask


def connected(x, y):
    """Does the projected stroke have a single eight-connected component?"""
    pixels = set(zip(x.tolist(),y.tolist()))
    if not pixels:
        return False
    queue = [pixels.pop()]
    for u,v in queue:
        for i in range(u-1,u+2):
            for j in range(v-1,v+2):
                if (i,j) in pixels:
                    pixels.remove((i,j))
                    queue.append((i,j))
    return not pixels


def widths(xyz, uv, alpha):
    # Measure the narrowest silhouette perpendicular to the strand. A
    # three-point section projects to a triangle. Its smallest width over
    # all azimuths is the altitude opposite the longest projected edge.
    span, tapers = [], []
    for lane in range(5):
        ids = np.flatnonzero(np.rint((uv[:,0]*256-32)/48)==lane)
        ids = ids[np.lexsort((uv[ids,0],uv[ids,1]))]
        rows = ids[:-1].reshape(-1,3)
        q = xyz[rows] * 1000
        line = np.vstack([q.mean(1), xyz[ids[-1]]*1000])
        step = np.diff(line,axis=0)
        length = np.linalg.norm(step,axis=1)
        n = len(rows) - (2 if lane < 2 else 1)
        tapers.append(length[n-1:].sum())
        corners = uv[rows[:n]].reshape(-1,2)*[256,512]
        a,b = np.floor(corners.min(0)).astype(int)
        r,t = np.ceil(corners.max(0)).astype(int)
        assert alpha[b-1:t+1,a-1:r+1].min() >= 128
        direction = (step/length[:,None])[:n-1]
        for fraction in np.linspace(0,1,21):
            p = (1-fraction)*q[:n-1]+fraction*q[1:n]
            edges = np.roll(p,1,axis=1)-p
            area = np.abs((np.cross(edges[:,0],edges[:,1])*direction).sum(1))
            longest = np.linalg.norm(np.cross(edges,direction[:,None]),axis=2).max(1)
            span.append((area/longest).min())
    return min(span), max(tapers)


def test(asset):
    # Isolate each stroke before depth testing. A sleeve or another lock
    # passing in front of a strand should not count as a mask failure.
    levels = mipmaps(asset.textures[1])
    total = 0
    for action in ['rest','lamp','you','give','closed','stand']:
        parts = list(asset.skin(action))
        idx = next(i for i,part in enumerate(parts) if part[3])
        xyz,faces,uv,_ = parts[idx]
        width, taper = widths(xyz,uv,asset.textures[1][:,:,3])
        print(action, 'minimum width %.3f mm, longest taper %.3f mm' % (width,taper))
        assert width >= 6 and taper <= 60
        lanes = np.rint((uv[faces,0]*256-32)/48).astype(int)
        assert np.all(lanes==lanes[:,:1]) and set(lanes.flat)==set(range(5))
        angles = range(0,360,5) if action in ('lamp','you') else VIEWS.values()
        for yaw in angles:
            screen = camera(parts,yaw)[idx]
            for mip in (True,False):
                x,y,k,*_ = fragments(screen,faces,uv,levels,mip)
                for lane in range(5):
                    keep = lanes[k,0]==lane
                    assert connected(x[keep], y[keep]), (action,yaw,mip,lane)
                    total += 1
    print(total, 'continuous strand projections at 720p')


def proofs(asset, directory, action='lamp', mip=True):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    parts = list(asset.skin(action))
    levels = [mipmaps(im) for im in asset.textures]
    images = {}
    for name, yaw in VIEWS.items():
        img, mask = render(parts, levels, yaw, mip)
        isolated,_ = render(parts, levels, yaw, mip, only_cut=True)
        images[name] = img, isolated
        img.save(directory/(name+'.png'))
        img.resize((W*3,H*3), Image.Resampling.NEAREST).save(directory/(name+'-3x.png'))
        print(action,name,'visible hair_cut pixels', (mask>=0).sum(), flush=True)
    return images


def sheet(images, path):
    # All crops use the original pixel grid. Only duplicate whole pixels.
    views = [('front','Front',604),('back','Back',692),
             ('right-45','Right three quarters',600),('left-45','Left three quarters',639),
             ('right-90','Right profile',625),('left-90','Left profile',646)]
    paper, dust = '#e6e0d5', '#b8b1a5'
    board = Image.new('RGB',(2000,4580),'#22211f')
    pen = ImageDraw.Draw(board)
    def label(x,y,text,size=23,anchor='lm',title=False):
        face = 'Baskerville' if title else 'GillSans'
        file = Path('/System/Library/Fonts/Supplemental')/(face+'.ttc')
        font = ImageFont.truetype(str(file),size) if file.exists() else ImageFont.load_default(size)
        pen.text((x,y),text,font=font,fill=paper if title else dust,anchor=anchor)
    label(32,49,'The Guide',56,title=True)
    label(1966,34,'LAMP     /     2.9 m     /     1,280 × 720     /     576 px figure',24,'rm')
    label(1966,70,'Alpha cutoff 0.5     /     No antialiasing     /     3× nearest neighbour',23,'rm')
    for i,(name,caption,cx) in enumerate(views):
        main,mask = images[name]
        rect = (cx-166,46,cx+166,462)
        x,y = 2+1000*(i%2), 106+1306*(i//2)
        board.paste(main.crop(rect).resize((996,1248),Image.Resampling.NEAREST),(x,y))
        label(x+498,y+1277,caption,24,'mm')
        sx = 1+333*i
        board.paste(mask.crop(rect),(sx,4104))
        label(sx+166,4548,caption,19,'mm')
    label(32,4061,'Five strokes',44,title=True)
    label(1966,4064,'hair_cut alone     /     Same cameras     /     Native pixels',22,'rm')
    board.save(path)


if __name__ == '__main__':
    guide = Asset('out/sw-guide.glb')
    test(guide)
    sheet(proofs(guide,'out/strands'),'out/strands.png')
