"""Bake the ink paintings into the shared atlas. Coordinates are upper-left pixels."""
import numpy as np

# Elliptical footprint of one XY projection, centred between the existing trims.
# Both projections (near, far) use the same origin and texels per metre.
X,Y,U,V=516.,382.,2.25,1.86
lip=(12,12,1012,74)
house=(12,785,318,910)
shade=(12,928,318,1012)
longhouse=(12,660,264,764)
rail=(12,550,200,638)
step=(12,427,129,530)
wood=(12,284,51,406)
link=(879,462,1010,740)
bar=(808,582,858,740)
metal=(968,314,1010,441)
cap=(760,761,1010,1011)
turn=(677,838,737,1011)
pair=(625,904,656,1011)
shank=(747,650,784,742)

def sample(img,x,y):
    x,y=np.broadcast_arrays(x,y)
    x=np.clip(x,0,img.shape[1]-1.001)
    y=np.clip(y,0,img.shape[0]-1.001)
    i=x.astype('i'); j=y.astype('i')
    a=x-i; b=y-j
    return (1-b)*((1-a)*img[j,i]+a*img[j,i+1])+b*((1-a)*img[j+1,i]+a*img[j+1,i+1])

def sat(a):return np.clip(a,0,1)
def smooth(x):
    x=sat(x)
    return x*x*(3-2*x)


# Each entry describes one pull of a flat brush in the already mapped plane.
# Across the brush, start along it, end, loaded width (all metres), bundles.
# Positive width is silver, negative is the dark ink.
ANGLE = 55.
STROKES = [
    (-110, -69,  70, -12, 4),
    ( -97, -35,  61,   6, 3),
    ( -87, -95,  47,  11, 5),
    ( -74, -82,  95, -12, 4),

    ( -60,-103,  62,  11, 4),
    ( -46,-126,  51,  12, 5),
    ( -33,-111,  67,  11, 4),
    ( -22, -66,  76,   7, 4),
    (  -7, -78, 102, -12, 6),

    (  10,-131, -33,   9, 4),
    (  26, -42, 127, -11, 5),
    (  13,  30, 127,   7, 4),
    (  42, -78, 102, -12, 4),

    (  55,-121,  58,  12, 5),
    (  66, -87,  92,  11, 5),
    (  80, -65,  88,   8, 4),
    (  91, -94,  74, -12, 4),
    ( 108, -72,  66,  12, 5),
    ( 120, -34,  47,   8, 3),
    (  22,-130, -53,   9, 3),
]


def coordinates(x,y):
    a=np.deg2rad(ANGLE)
    c,s=np.cos(a),np.sin(a)
    return c*x-s*y,s*x+c*y


def brush_grain(along,across):
    """Straighten the source's inclined bristles before filtering.

    Work in the brush frame. Keep the long fibres of the iron painting
    without letting the source picture define any contours on the pan.
    """
    from pathlib import Path
    from PIL import Image
    pic=Image.open(Path(__file__).resolve().parent/'art'/'body.jpg')
    src=np.asarray(pic.convert('L'),np.float32)
    y,x=np.mgrid[-600:600,-480:480].astype('f')
    fibres=sample(src,543+x-.097*y,724+y)

    def running(a,axis,half):
        widths=[(0,0),(0,0)]
        widths[axis]=(half+1,half)
        c=np.cumsum(np.pad(a,widths,mode='edge'),axis=axis)
        n=2*half+1
        return ((c[n:]-c[:-n]) if axis==0 else (c[:,n:]-c[:,:-n]))/n

    def field(a,scale,sign):
        return sample(a,480+across*scale*sign,600-along*3.2*sign)

    # Remove the overall change of light across the original painting.
    # Smear the remainder lengthwise to avoid spots in the wash.
    wide=running(fibres,0,23)
    grain=running(fibres,0,3)
    grit=grain-running(grain,1,8)
    span=wide-running(wide,1,46)
    veil=field(span,2.68,1)-.48*field(span,1.91,-1)
    lines=field(grit,2.68,1)+.62*field(grit,2.4,-1)
    bristle=fibres-running(fibres,1,5)
    dry=field(bristle,2.85,-1)
    return np.tanh(veil/25),np.tanh(lines/11),np.tanh(dry/18)


def pull(index,along,across,fibre,tooth):
    """Continuous loaded contact, breaking up lengthwise into 3–6 dry ends."""
    v,start,end,width,count=STROKES[index]
    w=abs(width)
    rng=np.random.default_rng(217+index)
    t=(along-start)/(end-start)
    n=(across-v)/w
    # The chisel edge lands at a different rake on each stroke.
    rake=rng.uniform(.055,.225)*rng.choice([-1,1])
    edge=np.linspace(-.5,.5,count+1)
    edge[1:-1]+=rng.uniform(-.27,.27,count-1)/count
    axis=.5*(edge[:-1]+edge[1:])
    entry=rng.uniform(0,.105,count)+rake*axis
    entry-=entry.min()
    split=rng.uniform(.33,.64,count)+.096*np.cos(index*1.83)
    stops=rng.uniform(.72,1.,count)-.11*abs(axis)
    stops[rng.integers(count)]=1.
    opacity=np.zeros_like(t)
    for k,mid in enumerate(axis):
        span=edge[k+1]-edge[k]
        # Splay at the root, run dry unevenly along each bundle. Gaps open
        # between neighbouring filaments without interrupting their lengths.
        narrow=rng.uniform(.40,.69)
        lift=smooth((t-split[k])/.24)
        tail=smooth((t-(stops[k]-.16))/.16)
        width=span*(1.21-(1.21-narrow)*lift)*(1-.76*tail)
        # A bristle follows the straight stroke with a little side play.
        sway=np.interp(t,np.linspace(0,1,8),rng.uniform(-.155,.155,8))
        side=abs(n-mid+(lift*sway*span)+(.23*fibre+.07*tooth)/w)
        tufts=np.linspace(-.5,.5,6)*span+mid
        bite=np.interp(n,tufts,rng.uniform(0,.074,len(tufts)))
        touch=entry[k]+bite+rake*(n-mid)
        toe=smooth((t-touch)/rng.uniform(.022,.078))
        last=stops[k]-side*.12/span
        length=smooth((last-t)/rng.uniform(.018,.073))
        contact=smooth((width*.5-side)*w/.40+.5)
        # The valley between two bundles catches less pigment. Long
        # grooves are present even in the loaded half of the stroke.
        groove=smooth((side/span-.28)*6)*smooth((t-.16)/.23)
        contact*=1.-groove*rng.uniform(.06,.34)*(1-lift)
        a=toe*length*contact*(1-.18*lift)*rng.uniform(.98,1.09)
        opacity=np.maximum(opacity,a)
    outer=smooth((.5-abs(n))*w/.96+.22+fibre*.53+tooth*.16)
    return np.minimum(opacity,1)*outer


def layers(x,y):
    radius=np.hypot(x,y)
    along,across=coordinates(x,y)
    broad,fibre,tooth=brush_grain(along,across)
    band=smooth((radius-93)/30)
    wash=75.6-30*band+(11*broad+11*fibre+9*tooth)*(1-.42*band)
    values=wash.copy()
    mask=np.zeros_like(wash)
    for i,(v,start,end,b,_) in enumerate(STROKES):
        m=(abs(across-v)<abs(b)*.5+.5)&(along>=start)&(along<=end)
        a=pull(i,along[m],across[m],fibre[m],tooth[m])
        mask[m]=np.maximum(mask[m],a)
        if b>0:
            pigment=174+12*broad[m]+19*fibre[m]+15*tooth[m]+6*np.sin(1.8*i)
        else:
            pigment=29+3*broad[m]+4*fibre[m]+3*tooth[m]+1.8*np.cos(1.3*i)
        values[m]+=(pigment-values[m])*a
    return values,mask,wash


def paint():
    # Pixel centres in the original glTF projection. The JPEG splice
    # selects only tiles on the bowl and its bleed.
    y,x=np.mgrid[.5:1024,.5:1024].astype('f')
    g,_,_=layers((x-X)/U,(y-Y)/V)
    d=np.interp(g,[27,57,136,218],[1.9,3.8,6.5,7.0])
    return np.stack((g+d,g,g-d*1.12),-1).round().astype('uint8')
