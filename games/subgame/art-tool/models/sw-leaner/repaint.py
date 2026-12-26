"""Repaint the existing unlit GLB in place. No Blender or mesh export."""
import io, struct, json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
import form
from paint import read, paint, sm, lerp, grain
from player import Model

FILE = Path('out/sw-leaner.glb')
ORIGINAL = '914b0eed0511d546a16ac166233adfbce4eee2d4af26ec7f590c34e02bde8088'
UNCHANGED = 'd9158e0d2c096ee55a433c6ed8f4d71222bb102d4267c0aa29cf577554075675'


def glb_data(b):
    h = struct.unpack_from('<4sIII4s', b)
    assert h[:3] == (b'glTF', 2, len(b)) and h[-1] == b'JSON'
    g = json.loads(b[20:20+h[3]])
    start = 28 + h[3]
    assert struct.unpack_from('<I4s', b, start-8) == (len(b)-start, b'BIN\0')
    assert len(g['images']) == 1 and g['images'][0]['mimeType'] == 'image/jpeg'

    def view(i):
        item = g['bufferViews'][i]
        a = start + item.get('byteOffset', 0)
        return slice(a, a+item['byteLength'])

    return g, view, view(g['images'][0]['bufferView'])


def surface(m):
    # Index the original projection guides by exact position on the accepted
    # mesh. All triangle, UV, normal and pose data come from the GLB.
    b = FILE.read_bytes()
    g, view, img = glb_data(b)
    normal = g['meshes'][0]['primitives'][0]['attributes']['NORMAL']
    n = np.frombuffer(b[view(g['accessors'][normal]['bufferView'])], '<f4')
    n = n.reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]
    c = form.build()
    guide = np.asarray(c.v)
    pos = (guide*[1, 1, -1] + [0, 0, 922])*1.8/(922-guide[:, 2].min())
    by_pos = {tuple(p): i for i, p in enumerate(pos.astype('f'))}
    index = np.array([by_pos[tuple(p)] for p in m.pos[:, [0, 2, 1]]*[1, -1, 1]])
    tags = ('body', 'head', 'sleeve', 'fore', 'hand', 'pants', 'shin', 'foot')
    masks = np.asarray(c.tag)[index, None] == tags
    extra = np.column_stack((guide[index], n, np.asarray(c.tex)[index],
                             m.pose('idle', 7), masks))
    ys, xs, values = [], [], []
    for tri, uv in zip(m.F, m.UV*1024-.5):
        lo = np.ceil(uv.min(0)).astype(int)
        hi = np.floor(uv.max(0)).astype(int)
        y, x = np.mgrid[lo[1]:hi[1]+1, lo[0]:hi[0]+1].reshape(2, -1)
        st = np.stack([x, y], axis=1) - uv[2]
        uv2 = st @ np.linalg.inv(uv[:2]-uv[2])
        bary = np.column_stack((uv2, 1-uv2.sum(axis=1)))
        sel = (bary >= -1e-7).all(axis=1)
        if sel.any():
            ys.append(y[sel])
            xs.append(x[sel])
            values.append(bary[sel] @ extra[tri])
    y, x, data = (np.concatenate(a) for a in (ys, xs, values))
    assert len(np.unique(y*1024+x)) == len(y)
    return y, x, data


def pack(y, x, v):
    # Grow edge pixels into gutters for the mip chain before JPEG compression.
    img = np.zeros((1024, 1024))
    mask = np.zeros_like(img, bool)
    img[y, x] = np.clip(v, 12, 249)
    mask[y, x] = True
    for _ in range(12):
        count = np.zeros_like(img)
        color = np.zeros_like(img)
        for axis, shift in ((0, 1), (0, -1), (1, -1), (1, 1)):
            count += np.roll(mask, shift, axis)
            color += np.roll(img, shift, axis)
        use = (count > 0) & ~mask
        img[use] = color[use]/count[use]
        mask |= use
    img[~mask] = 54
    rgb = img[:, :, None] + np.minimum(img[:, :, None]/50, 1)*[4, .8, -4.8]
    return np.clip(rgb, 0, 255).round().astype('uint8')


def base(data):
    return paint(data[:, :20], read('concept.png'), read('portrait.png'), underpainting=True)


def wash(d, v):
    """Dry cloth, brushed skin and the single worn contact plane."""
    from paint import at
    a = read('concept.png')
    x,y,h,nx,ny,nz,fx,fy,bx,by,sx,sy,sd,fb,rim,head,shade,ax,ay,az,body,portrait,upper,fore,hand,pants,shin,foot=d.T
    side = np.sign(x)
    u = abs(x)
    nx,ny,nz=np.array([nx,ny,nz])/np.maximum(.0001,np.sqrt(nx**2+ny**2+nz**2))
    def between(z,a,b,c,e):
        return sm(a,b,z)*sm(e,c,z)
    def swatch(x,y):
        return at(a,x,y)
    def curve(x,*points):
        return np.interp(x,*np.array(points).T)
    # Pressure changes on the stroke, across and along the grain.
    q = .94*x + .62*y - .38*h
    brush = grain(q/9,h/24)+.53*grain(q/3.1,h/11)
    broad = grain((x+.52*y)/24,h/31)
    bristles = grain((x-.46*y+.19*h)/3.4,h/15)+.32*grain(q/1.4,h/5.8)
    rough = 4*brush + 4.2*broad + 2*bristles
    arms = upper+fore+hand
    # The side of the shirt wraps into the armpit. Keep the hem, leather
    # strap, and belt dark. Wrap another length of the plait around the flank.
    trunk = sm(.12,.9,body)
    flank = trunk*sm(.49,.93,abs(nx))*between(h,245,300,511,566)
    sx = 1404 - .68*y + .12*(h-331)
    cot = swatch(sx,np.clip(h+2-6*side,256,366))
    cot = .62*cot + rough
    wrap = h+6*side + 1.4*broad
    cord = swatch(1300+side*y*.94, 400+1.06*(wrap-411)+.073*y)
    wrapshade = .79-.13*sm(45,0,abs(y))
    panel = swatch(1230+.45*y-.14*(h-456),h-5)*.82
    strip = lerp(lerp(cot,cord*wrapshade,sm(362,378,wrap)),panel,sm(420,438,wrap))
    v = lerp(v,strip,flank)
    # Correct the edges of the projections where the loose knee turns away
    # from the camera. The new samples stay inside the painted pleats.
    fold = sm(.24,.84,pants)*between(h,560,615,667,683)
    width = curve(h,(557,164),(590,162),(619,153),(644,134),(665,114),(677,110))
    front_x = 358+side*(width-.56*abs(y+10))
    back_x = 1331-side*(width-.37*abs(y+10))
    skirt = lerp(swatch(front_x,fy),swatch(back_x,by),sm(-49,31,y))
    skirt = .86*skirt + rough*.86
    v = lerp(v,skirt,fold*sm(98,147,u))
    # Break up the old vertical light on the cloth bellows with one turning
    # shadow, continuing the darker fold from the front around the knee.
    leg = np.clip(pants+body*sm(402,431,h),0,1)
    turn = h + .37*y + .22*(u-150)+rough*.5
    v *= 1-.27*leg*sm(94,161,u)*between(turn,589,606,621,656)
    # Wool falls off to a dull half-tone. Retain the woven cord and its knot.
    pleats = leg*between(h,422,454,662,683)
    outside = sm(100,141,u)
    v = lerp(v,np.minimum(v,85+rough*1.2),pleats*outside)
    v = lerp(v, .90*v + 3 + 2*broad, pleats)
    cotton = trunk*between(h,162,230,362,380)
    # Small, round enamel dial is a separate value from the shirt.
    dial = sm(26,20,np.hypot(fx-431,fy-216))*sm(-35,-76,y)
    v = lerp(v,np.minimum(.84*v+3+2*broad,147+rough),cotton*(1-dial))
    v = lerp(v, v*.86, dial)
    # Reduce contrast on bare shins. Accentuate the compression at the
    # turnback, the channel behind the tibia and the weight on the heel.
    low = sm(.03,.76,shin+foot)
    outer = nx*side
    bone = u - 102 - .061*(h-790) + .19*y + .28*rough
    tendon = sm(-14,-42,y)*between(bone,-23,-12,-4,10)
    hollow = sm(.0,.46,outer)*sm(1,34,y)*between(h,762,796,844,870)
    calftone = .75*v+9+rough*.53+10*nz-13*hollow-12*tendon
    calftone -= 16*sm(762,741,h+rough*.28)+11*sm(897,918,h)
    calftone += 9*sm(851,887,h)*sm(-36,-105,y)
    # Dry ink where the split calf feeds into the heel cord.
    split = u - 100 + .32*(h-792) + .29*rough
    calfhead = sm(17,46,y)*between(h,740,761,798,832)
    calftone += calfhead*(15*sm(1,18,split)-18*sm(13,1,abs(split)))
    calftone -= 12*low*sm(882,917,h)*sm(-73,-25,y)
    calftone += 9*low*sm(885,896,h)*sm(-89,-119,y)*sm(922,905,h)
    calftone += 11*sm(-12,-41,y)*between(bone,2,6,13,19)*between(h,739,760,819,855)
    # Rope-dark occlusion directly under the cuff, fading unevenly.
    lip = h-.035*(u-103)+rough*.18
    calftone -= 17*sm(756,742,lip)
    calftone += 9*between(lip,753,761,769,783)*sm(-8,-39,y)
    v = lerp(v,calftone,low)
    # Dark shoulder and arm. Redistribute the light over the deltoid,
    # triceps, brachioradialis and the heel of the hand in distinct planes.
    left = sm(39,95,x)*sm(0,.94,arms+body*sm(218,145,h))
    left = np.maximum(left,sm(70,106,x)*sm(204,137,h)*(1-portrait))
    proj = sm(.42,.96,outer)*between(h,185,230,291,349)
    colour = .52*v+8
    # The guide ends on the profile of the biceps. Pull pigment around
    # this outside plane, reserving the pocket of ink under the deltoid.
    shadow = h - .30*y - .19*(x-212)+rough*.49
    triceps = 71+12*ny+8*nz+rough*1.32+9*brush
    triceps -= 10*between(shadow,199,230,240,278)
    triceps += 14*between(shadow,239,265,291,317)*sm(14,-21,y)
    colour = lerp(colour,triceps,proj)
    colour += 7*nz + .83*rough + 5*sm(-5,-70,y)
    # The crest has a very dark core, broad angular upward-facing planes.
    mound = sm(221,132,h+.15*y+rough*.96)
    rake = h+.3*y-.26*(x-126)
    crest = 21 + .21*v + 12*nz - 7*ny + 1.2*rough
    crest += 18*sm(154,126,rake+rough)*sm(56,140,x)
    crest -= 13*sm(73,114,h-.13*y+rough)*sm(173,119,x)
    colour = lerp(colour,crest,mound)
    # Pool ink under each mass, not over the elbow or tendons.
    roll = h-.39*y+.28*(x-209)+rough*.62
    colour -= 8*between(roll,240,264,269,291)*sm(138,188,x)
    colour -= 10*between(roll,310,334,349,371)
    tendon = h + 1.39*y - .68*x + rough
    colour += 9*between(tendon,97,133,154,173)*between(h,331,368,413,472)
    colour += 7*sm(476,529,h)*sm(.34,.92,nx)
    # Broken planes following the rise of the hump and run of the
    # extensor muscles. Work around the arm in a single, seam-free space.
    across = h + .53*y - .30*(x-130)
    def slash(u,w,start,end,k,width,n,alpha=1.):
        # u, w are local coordinates along and across the dab.
        i=(u>start-12)&(u<end+12)&(np.abs(w)<width*1.6)&(left>0)
        r=u[i]; s=w[i]
        dry=grain(s/2.5,k+r/10)+.49*grain(s/1.05, r/8)
        st=(r-start+5*dry)/(end-start)
        weight=sm(-.08,.16,st)*sm(1.,.45,st)
        cut=sm(-width,width*.32,s+2.6*dry)*sm(width,.68*width,s+1.5*dry)
        return i,weight*cut*alpha*(n+dry*6)
    # Top facet leans forward over a dark, concave lower edge.
    rake = h+.56*x
    fleck = grain((rake+.24*y)/4,(y-.4*h)/23)+.6*grain((rake-.21*y)/2,y/7)
    ridge = h+.07*y-.26*(x-125)
    soft = sm(132,93,ridge+4*fleck)*sm(77,113,x)
    colour += soft*(12+12*fleck)
    colour += sm(110,84,h+5*fleck)*sm(61,130,x)*16
    colour -= 11*between(across,116,148,159,185)*sm(125,179,x)
    marks = [
        (x, h-.14*y-.51*(x-130)-86, 80,196, 1,14,27),
        (x, h-.29*y-.92*(x-160)-116, 127,215, 2,16,28),
        (x, h-.19*y-.89*(x-160)-135, 152,216, 3,10,16),
        (h, y+.81*(h-156)-38, 109,206, 6,21,25),
        (h, y+.71*(h-183)+2, 141,225, 7,17,23),
        (h, y+.66*(h-172)-26, 150,224, 5,14,-19),
        (h, y-.52*(h-189)+42, 167,246, 9,14,27),
        (h, y-.45*(h-205)+47, 169,241, 5,10,14),
        (h, y-.62*(h-217)-6, 175,275, 3,20,-26),
        (h, y-.63*(h-273)+25, 244,318, 3,19,29),
        (h, y-.77*(h-268)+7, 254,312, 7,9,22),
        (h, y-.41*(h-276)-37, 234,322, 2,21,24),
        (h, y-.06*(h-287)-21, 235,317, 4,10,-19),
        (h, y+.62*(h-327)+11, 315,385, 3,19,29),
        (h, y+.72*(h-357)-13, 324,444, 9,19,31),
        (h, y+.61*(h-365)-28, 345,440, 5,11,23),
        (h, y+.51*(h-369)-3, 352,453, 3,9,-24),
        (h, y+.52*(h-410)-6, 382,490, 6,17,15),
        (h, y+.28*(h-396)-22, 381,489, 6,11,-13),
        (h, y+.41*(h-451)+36, 418,508, 5,13,17),
        (h, y+.26*(h-460)+5, 454,539, 3,14,20),
    ]
    for mark in marks:
        sel, add = slash(*mark)
        colour[sel] += add*sm(.13,.88,nx[sel]+nz[sel]*.62)
    # Follow the ceiling light around the big upper planes. The top
    # stays dark relative to the white shoulder on the other side.
    f = (h-.52*x-.08*y)
    strand = grain((f+.12*y)/3,(h-.74*y)/15)+.62*grain(f/1.7,y/7)
    peak = sm(110,87,h+.13*y+3*strand)*sm(65,97,x)
    colour += peak*(6+13*strand)
    for j,off in enumerate([29,42,46,54,71]):
        dull = between(f+2*strand,off-11,off-3,off+1,off+4)
        turnface = sm(75,2,y)*sm(-90,-32,y)*between(x,124,152,186,229)
        colour += dull*turnface*[14,-17,-9,15,-19][j]
    # Dark line of the insertion and a broad plane over the biceps.
    b = h-.43*x+.30*y+rough*.46
    colour += sm(-5,-48,y)*between(b,136,161,177,202)*(18+5*brush)
    colour -= sm(143,181,x)*between(b,117,130,133,147)*(17+rough)
    colour += 12*sm(25,63,y)*between(h-.21*x,171,191,218,243)
    v = lerp(v,np.clip(colour,13,157),left)
    # A cool, abraded upper arm on the load side, then a distinctly
    # darker forearm. The tarred striking hand stays close to ink.
    right = sm(-35,-112,x)*sm(.02,.87,arms + body*sm(215,159,h))
    polish = sm(171,202,v)*sm(315,244,h+rough*1.3)
    forearm = sm(229,322,h+rough)*sm(477,391,h)
    mid = v*(.92-.255*forearm)+rough*.44+5*nz
    mid = lerp(mid, .78*v+58+.3*rough, polish)
    v = lerp(v,mid,right)
    # The leather saddle crosses the top of the right shoulder. Follow
    # the torn lip down to the existing strap, leaving the contact bare.
    lip = h-.32*np.maximum(u-147,0)-.20*np.maximum(121-u,0)
    jag = grain((y-.5*u)/4,lip/9) + .62*grain(u/7,y/19)
    edge = lip+2.1*jag
    surround = sm(-47,-82,x)*sm(212,174,u)*sm(114,64,abs(y))
    border = sm(161,149,edge)
    nap = grain((u+.14*y)/4.5,y/27)+.41*grain(u/2.7,(h-.52*y)/8)
    hide = 41+8*nap+rough+27*nz+14*sm(-5,56,y)
    hide += 12*sm(147,165,u)
    hide -= 26*sm(119,111,u+.09*y)
    hide += 34*between(u+.09*y+nap,102,106,108,111)
    hide += 45*between(edge,143,148,151,154)*sm(-.93,.28,nap+.68*jag)
    hide -= 20*sm(151,155,edge)
    v = lerp(v,hide,surround*border)
    # Small facets on the four knuckles. The old guide included a fleck
    # of background on the inside of the dark wrist.
    palm = sm(.04,.78,hand)*sm(470,499,h)
    back = sm(.1,.86,outer)
    v = lerp(v,np.where(v>49,49+.29*(v-49)+rough*1.2,v),right*sm(408,466,h))
    joints = np.zeros_like(h)
    gaps = np.zeros_like(h)
    for j in range(4):
        cy = -31+(j-1.5)*23
        r = y-cy+rough*.12 + .08*(h-536)
        z = h+[2,0,4,7][j]+.31*rough
        high = between(z,512,523,531,539)
        ridge = between(z,475,507,522,540)*.47
        bend = between(z,542,553,559,567)*.88
        joints += (ridge+high+bend)*between(r,-10,-3,4,10)
        if j<3:gaps+=between(r,3,9,13,18)*sm(504,541,z)
    glaze = v+back*(21*joints-17*gaps+1.24*rough)
    glaze += 12*sm(.18,.75,nz) - 11*sm(-.28,-.71,nz)
    glaze -= 4*between(h+.29*y,518,521,524,531)
    glaze += 12*sm(-35,-73,y)*sm(230,266,u)*sm(556,519,h)
    v = lerp(v,glaze,palm)
    return v


def crests(d, v):
    """Single broken strokes on selected silhouette edges. Widths in metres."""
    q = np.asarray(form.build().v)
    p = d[:, :3]
    scale = 1.8 / (922-q[:, 2].min())
    # In the front/back view each run follows part of an exposed ridge. Keep
    # separate strokes on different folds, and taper before the plane turns.
    out = v.copy()
    def stroke(value, width, *points, fade=0.5):
        line = np.array([q[j] if isinstance(j,int) else j for j in points])
        radius = .5*width/scale
        lengths = np.linalg.norm(np.diff(line,axis=0),axis=1)
        length = lengths.sum()
        used = 0
        for a,b,span in zip(line[:-1],line[1:],lengths):
            lo = np.minimum(a,b)-radius*2.8
            hi = np.maximum(a,b)+radius*2.8
            i = np.flatnonzero((p[:,0]>lo[0])&(p[:,0]<hi[0])&
                               (p[:,1]>lo[1])&(p[:,1]<hi[1])&
                               (p[:,2]>lo[2])&(p[:,2]<hi[2]))
            t = (b-a)/span
            local = p[i]-a
            proj = np.clip(local@t,0,span)
            across = local-proj[:,None]*t
            s = (proj+used)/length
            z = proj+used
            seed = .12*line[0].sum()
            dx = across @ [.93,1.15,.58]
            dry = grain(dx/1.8+seed,z/8) + .68*grain(dx/3.5,z/17+seed)
            press = .50+.5*sm(-.06,.24,s+.14*dry)*sm(1.04,.35,s+.19*dry)
            dist = np.linalg.norm(across,axis=1)/radius
            # A little dragged pigment beyond the brush tip integrates the
            # edge into the adjacent painted plane. Only the lip is pale.
            br = sm(1.32,.23,dist+.84*(1-press)+.37*dry)
            drag = sm(2.82,.06,dist+1-press+.52*dry)
            load = (.52+.48*press)*(.62+.38*sm(-.7,.52,dry))
            pigment = v[i]+(value-v[i])*np.maximum(br,drag*fade)*load
            out[i] = np.maximum(out[i],pigment)
            used += span
    # Hair, crest of the left deltoid, lip of the leather.
    x,y,h = p.T
    # The hair breaks the skylight into short tufts.
    locks = grain((x-.22*y+.52*h)/3.7, (y+h)/12)
    tip = sm(18,5,h+5*locks)*sm(.8,-.46,grain(x/13, y/16)+.45*locks)
    out = lerp(out, np.maximum(out,186+20*locks),tip*.83)
    stroke(220,.029,456,475,495)
    stroke(237,.029,496,502,489)
    stroke(183,.026,487,467)
    stroke(157,.025,469,449)
    stroke(154,.018,510,512)
    stroke(174,.018,526,528)
    stroke(168,.025,180,179)
    stroke(209,.027,165,(-91,54,133))
    stroke(187,.022,1287,(-160,47,145))
    stroke(206,.028,176,159)
    stroke(217,.029,(125,39,83),158,(131,-14,81))
    stroke(173,.024,(166,4,98),792,(185,3,117))
    # Lift the upper turns without continuing a stripe down the side.
    stroke(164,.022,(195,-10,135),804)
    stroke(164,.026,(260,-5,352),876,(280,18,381))
    stroke(137,.024,(289,-20,475),(287,-40,497))
    stroke(140,.023,(286,-36,519),948)
    stroke(176,.025,1335,1336)
    stroke(160,.025,1360,1372)
    stroke(164,.024,1419,1431)
    stroke(148,.024,1424,(-241,-72,505))
    stroke(136,.019,1433,1459)
    stroke(109,.018,1443,1483)
    stroke(123,.022,1442,1495)
    # Small facets of the shirt, belt and pleats.
    stroke(112,.022,(129,-4,315),116)
    stroke(142,.026,124,108)
    stroke(153,.024,52,36)
    stroke(116,.024,60,44,(-145,-9,450))
    stroke(102,.025,12,(-157,0,538))
    stroke(135,.020,(-145,-27,448),(-147,-19,463))
    stroke(131,.024,(133,-30,435),(141,-12,442))
    stroke(145,.024,1021,1033)
    stroke(100,.025,1045,1057)
    stroke(135,.024,537,(157,-53,579))
    stroke(112,.022,(179,-16,616),560)
    # Calf heads and the change of angle at the ankle.
    stroke(183,.027,645,657)
    stroke(152,.021,692,704)
    stroke(182,.026,1129,1141)
    stroke(144,.023,1164,1176)
    # A few high points from the rear light across the turned-away
    # upper edges. Leave the shadow-facing planes untouched.
    cap = h-.19*(x-128)+.025*y
    scuff = grain((x+.49*y-.17*h)/3.7,(x-y)/17)+.5*grain((x+.71*y)/1.7,h/8)
    peak = sm(87,77,cap+6*scuff)*sm(93,127,x)*sm(171,147,x)
    peak *= sm(-.45,.45,grain(x/21,y/23)+.46*scuff)*sm(59,28,y)
    out = lerp(out,np.maximum(out,195+12*scuff),.90*peak)
    # Very short broken light on the serrated tips of the upper rims.
    # The falloff is measured down from the crest rather than from a seam.
    speck = grain((x+.27*y)/2.31, h/10)+.38*grain(y/4,x/11)
    crown = sm(12,4,h+3*speck)*sm(-.36,.08,grain(x/12,y/20)+.30*speck)
    out = lerp(out,np.maximum(out,214+7*speck),crown)
    high = sm(88,77,h+5*speck)*sm(88,121,x)*sm(169,139,x)
    out = lerp(out,np.maximum(out,210+7*speck),high*.86)
    return out


def fit_jpeg(rgb, length):
    """High quality 4:4:4 JFIF at exactly the accepted bufferView size."""
    im = Image.fromarray(rgb[::-1])

    def encode(**kw):
        f = io.BytesIO()
        im.save(f, format='JPEG', subsampling=0, **kw)
        return f.getvalue()

    # Tune the quantization between Pillow's 98 and 99 quality tables.
    # Give improvements to the low frequencies first.
    def tables(quality):
        with Image.open(io.BytesIO(encode(quality=quality))) as sample:
            return np.array(list(sample.quantization.values()), int)
    table = tables(98)
    finer = tables(99)
    steps = [(j,k) for j,k in zip(*np.where(table > finer))
             for _ in range(table[j,k]-finer[j,k])]
    steps.sort(key=lambda x: (sum(divmod(x[1],8)), x[0], x[1]))

    def jpeg(n):
        qt = table.copy()
        for j,k in steps[:n]:
            qt[j,k] -= 1
        return encode(qtables=qt.tolist())

    msg = b'SW / The Leaner / Base Color'
    room = length-4-len(msg)
    lo, hi = 0, len(steps)
    assert len(jpeg(lo)) <= room
    while hi-lo > 1:
        mid = (lo+hi)//2
        if len(jpeg(mid)) <= room:
            lo = mid
        else:
            hi = mid
    raw = jpeg(lo)
    # Let one standards-compliant COM marker take up the remaining space.
    # JFIF stays first, the scan and end marker are untouched.
    size = length-len(raw)
    assert len(msg)+4 <= size < 65536
    assert raw[:4] == b'\xff\xd8\xff\xe0'
    off = 4 + struct.unpack_from('>H',raw,4)[0]
    comment = struct.pack('>HH',0xfffe,size-2)+msg.ljust(size-4,b' ')
    data = raw[:off]+comment+raw[off:]
    assert len(data) == length and data[-2:] == b'\xff\xd9'
    with Image.open(io.BytesIO(data)) as verify:
        verify.load()
        assert verify.size == (1024,1024) and verify.format == 'JPEG'
    print('JPEG',len(data),'bytes, comment including marker',size)
    return data


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_bytes(data):
    # tmp/ash.jpg is the saved JPEG from the previous delivery. Reinstalling
    # it in memory must reproduce the known SHA-256 of the entire input file.
    g,view,region = glb_data(data)
    a,b = region.start,region.stop
    original_image = Path('tmp/ash.jpg').read_bytes()
    assert b-a == len(original_image)
    original_file = data[:a]+original_image+data[b:]
    assert sha(original_file) == ORIGINAL, 'Expected the accepted sw-leaner GLB'
    assert len(data) == len(original_file)
    changed = [i for i in range(len(g['bufferViews']))
               if data[view(i)] != original_file[view(i)]]
    assert changed == ([] if data == original_file else [g['images'][0]['bufferView']])
    rest = data[:a]+data[b:]
    assert sha(rest) == UNCHANGED
    print(f'Changed buffer views {changed} of {len(g["bufferViews"])}')
    print(f'JPEG [{a},{b}), {len(rest)} bytes outside it unchanged, SHA-256 {sha(rest)}')
    print('Restored input SHA-256',sha(original_file))
    print('Current GLB SHA-256   ',sha(data))
    return region


def shells(m):
    # Reunite coincident positions at UV splits for topology counting only.
    xyz, index = np.unique(m.pos, axis=0, return_inverse=True)
    tris = index.ravel()[m.F]
    links = [set() for _ in xyz]
    for a,b,c in tris:
        links[a].update((b,c))
        links[b].update((a,c))
        links[c].update((a,b))
    todo = set(range(len(xyz)))
    count = 0
    while todo:
        count += 1
        work = [todo.pop()]
        for j in work:
            fresh = links[j] & todo
            todo -= fresh
            work.extend(fresh)
    return count


def repaint():
    before = FILE.read_bytes()
    region = verify_bytes(before)
    m = Model()
    y,x,d = surface(m)
    rgb = pack(y,x,crests(d,wash(d,base(d))))
    jpeg = fit_jpeg(rgb,region.stop-region.start)
    edited = before[:region.start]+jpeg+before[region.stop:]
    assert len(edited) == len(before)
    assert sha(edited) != ORIGINAL
    pending = Path('out/.sw-leaner.pending')
    pending.write_bytes(edited)
    assert pending.read_bytes() == edited
    pending.replace(FILE)
    written = FILE.read_bytes()
    assert written[region] == jpeg
    assert written[:region.start] == before[:region.start]
    assert written[region.stop:] == before[region.stop:]
    verify_bytes(written)


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--verify']:
        verify_bytes(FILE.read_bytes())
        model = Model()
        model.check()
        print('Connected shells',shells(model))
    else:
        repaint()
        import sheet
        sheet.sheet()
