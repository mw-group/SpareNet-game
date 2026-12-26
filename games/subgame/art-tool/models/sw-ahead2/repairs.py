"""Repaint only the scraps and their old stitch impressions. Units inside
each seam are millimetres on the cloth, using the accepted rest-pose UVs.
"""
import numpy as np
from PIL import Image
from raster import buffer

def sat(x):
    return np.clip(x,0.,1.)

def fall(x):
    t=sat(x)
    return t*t*(3-2*t)

def mix(a,b,t):
    return a+(b-a)*t

def sample(im,x,y):
    i=x.astype(int)
    j=y.astype(int)
    return mix(mix(im[j,i],im[j,i+1],x-i),mix(im[j+1,i],im[j+1,i+1],x-i),y-j)

grain=np.random.default_rng(3967).uniform(-1.,1.,(512,512))
def brush(x,y):
    return sample(grain,x%510,y%510)

def chart(pos,uv,faces,box,aa):
    i,j,w,h=box
    st=uv*1024-[i,j]
    keep=((st>=-0.001)&(st<=[w+.001,h+.001])).all(1)
    pts=np.c_[st*aa-.5,np.ones(len(st))]
    mask,xy=buffer(pts,pos[:,:2]*1000,faces[keep[faces].all(1)],w*aa,h*aa,False)
    assert mask.mean()>.98
    yy,xx=np.mgrid[:h*aa,:w*aa].reshape(2,-1)
    return ((xx+.5)/(w*aa),(yy+.5)/(h*aa),*xy.T)

def old_square(u,y,cx,cy,w,h,angle,span,mid):
    dx=(u-mid)*span-cx
    dy=y-cy
    a,b=np.cos(angle),np.sin(angle)
    X=a*dx+b*dy
    Y=a*dy-b*dx
    p=np.array([[-w,-h],[w,-h],[w,h],[-w,h]])*.5
    return X,Y,p

# The square scraps are the first lifetime's repairs. These are still under
# the diagonals. Coordinates are the same as refs/wash.py and wash.py.
def scraps(k,u,t,x,y):
    if k=='skirt':
        for i,(cx,cy,w,h,a,value) in enumerate((
            (89,838,148,146,.28,175),(-83,759,111,110,-.15,149),
            (106,817,109,112,-.17,144),(-103,788,137,140,.14,164))):
            yield (i,value,*old_square(u,y,cx,cy,w,h,a,1408 if i<2 else 1440,.25 if i<2 else .75))
    if k=='mantle':
        for i,(cx,cy,w,h,a,value) in enumerate((
            (72,1254,133,130,.22,121),(-103,1323,99,104,-.30,113),
            (82,1294,151,147,-.25,105),(-26,1118,110,107,.21,120))):
            X,Y,P=old_square(u,y,cx,cy,w,h,a,1472,.25 if i<2 else .75)
            yield (i+4,value,X,np.where(t>.33,Y,-999.),P)
        yield (8,152,x,np.where((u<.5)&(t>.332),y-1301.,-999.),
               [(-147,-16),(-114,-89),(101,8),(137,82),(120,109),(-104,17)])
        yield (9,145,x,np.where((u>.5)&(t>.333),y-1245.,-999.),
               [(-84,-4),(-62,-94),(103,-139),(144,-87),(148,44),(95,66),(-59,58)])
        hood=(t>.077)&(t<.33)
        yield (10,168,x,np.where((u>.5)&hood,(.215-t)*941,-999.),
               [(-93,6),(-68,-45),(72,-41),(89,19),(54,48),(-84,40)])
        yield (11,179,x,np.where((u<.5)&hood,(.202-t)*735,-999.),
               [(-9,-29),(8,-43),(86,-19),(96,22),(71,37),(-4,28)])
    if k=='legR':
        yield (12,157,((u+.5)%1-.5)*420,y-500.,
               [(-73,-62),(46,-81),(83,-36),(65,67),(-49,85),(-79,53)])
    if k=='armL':
        yield (13,173,(u-.328)*290,(.572-t)*635,[(-48,-19),(-35,-67),(31,-57),(47,56),(-27,74)])
    if k=='armR':
        sx=(u-.239)*219+.13*(t-.6)*620
        sy=(t-.567)*632-.08*sx
        yield (14,176,sx-36,40-sy,[(-36,-40),(36,-40),(36,40),(-36,40)])

def pieces(k,coords):
    for seed,shade,X,Y,P in scraps(k,*coords):
        poly=np.asarray(P,float)
        left,base=poly.min(0)-31
        right,top=poly.max(0)+31
        q=np.flatnonzero((X>=left)&(X<right)&(Y>=base)&(Y<=top))
        yield seed,shade,X[q],Y[q],poly,q

def signed(x,y,poly):
    d=np.full(x.shape,-1.e4)
    for (x0,y0),(x1,y1) in zip(poly,np.roll(poly,-1,axis=0)):
        delta=np.hypot(x1-x0,y1-y0)
        d=np.maximum(d,((x-x0)*(y1-y0)-(y-y0)*(x1-x0))/delta)
    return d

def lift(k,coords,source,ref,box,aa):
    """Unpick the previous white thread. Keep the original hood folds and
    bandages from the first atlas. Continue the adjacent brush wash into
    the narrow channel underneath the old stitch shadows on the tunic.
    """
    i,j,w,h=box
    orig=source[j:j+h,i:i+w]
    v=orig.repeat(aa,0).repeat(aa,1).ravel()
    m=np.zeros_like(v)
    for seed,_,X,Y,P,q in pieces(k,coords):
        d=signed(X,Y,P)
        extent=20 if seed<8 else 24
        if seed==14:extent=13
        m[q]=np.maximum(m[q],fall((extent-d)/5))
    def reduce(a):return a.reshape(h,aa,w,aa).mean((1,3))
    def up(a):return a.repeat(aa,0).repeat(aa,1).ravel()
    if k in ('mantle','skirt'):
        # Diffuse edge colour along the warp, in successive broader
        # washes. Ignore the ivory thread and its old black keyline.
        rows,cols=np.mgrid[:h,:w]
        coverage=reduce(m)
        def soften(a,r):
            for axis,kernel in ((1,r),(0,int(r*1.45))):
                q=a.swapaxes(0,axis)
                padded=np.pad(q,((kernel+1,kernel),(0,0)),mode='reflect')
                integ=np.cumsum(padded,axis=0,dtype='f8')
                a=((integ[kernel*2+1:]-integ[:-kernel*2-1])/(kernel*2+1)).swapaxes(0,axis)
            return a
        weight=1-fall(coverage*3)
        if k=='mantle': weight[:106]=0
        b=orig.astype(float)
        for r in (4,7,11,17,21):
            den=soften(weight,r)
            washed=soften(weight*b,r)/np.maximum(den,.001)
            b=mix(b,washed,(1-weight)*fall(den*6))
            weight=np.maximum(weight,fall(den*3))
        b=b+13*brush(.17*cols,.034*rows)+7*brush(.58*cols,.17*rows)
        b+=8*brush(.082*cols,.046*rows)+5*brush(.79*cols,.73*rows)
        if k=='mantle':
            b[:101]=ref[j:j+101,i:i+w]
        fill=up(b)
    elif k=='legR':
        fill=up(source[j:j+h,207:207+w])
    else:
        # This part of the two bindings is cut from the same strip.
        b=ref[j:j+h,615:615+w].copy()
        light=source[j:j+h,408:408+w]
        b[:,77:]=np.maximum(light[:,77:],b[:,77:])
        fill=up(b)
    return mix(v,fill,m),m

def stitch(v,x,y,p,a,b,width,half,angle,shade,warp):
    # A single short tacking stitch. Taper the thread on either end into
    # a dull pin hole, leaving torn or folded runs entirely unstitched.
    X=x-p[0]
    Y=y-p[1]
    sel=(np.abs(X)<13)&(np.abs(Y)<13)
    X=X[sel]
    Y=Y[sel]
    s=X*a+Y*b
    t=Y*a-X*b-2.46
    s+=angle*t+.66*(t/half)**2+.39*warp[sel]
    d=np.maximum(np.abs(s)-width*(1-.34*(t/half)**2),np.abs(t)-half)
    pin=np.hypot(s+.22,np.abs(t)-half+.5)
    alpha=np.maximum(.95*fall((1.04-d)/2.05),.88*fall((2.05-pin)/1.56))
    v[sel]=mix(v[sel],shade-13*fall((2.2-pin)/2.2)+4*warp[sel],alpha)

# Broken runs of stitches, from the first corner counterclockwise. A pause
# at the fraying corner and a small double tack on the load-bearing edge.
runs={
    8:[[.18,.39,.79],[.07,.16,.3,.60,.71,.88],[.16,.63,.84],[],[.07,.17,.41,.48,.57,.87],[.2,.52]],
    9:[[.09,.32,.44,.85],[.12,.22,.44,.72,.83],[.35,.76],[.11,.22,.62,.8],[],[.11,.36,.5,.61,.92],[.27,.43]],
    10:[[.42],[.09,.23,.64,.82],[],[.39,.71],[.16,.47,.6,.84],[.44]],
    11:[[],[.25,.6],[.53],[],[.08,.25,.68],[.18,.41]],
    12:[[.12,.33,.67,.80],[.23],[.1,.51,.68,.87],[.19,.38,.87],[],[.13,.29,.58,.86]],
    13:[[.43],[.27,.53,.83],[.18,.30,.62],[.34,.72],[.22,.63,.8]],
    14:[[.18,.73],[.27,.46,.85],[.24,.43],[.09,.48,.64]]}

def linen(v,under,x,y,poly,seed,shade,cloth,swatch):
    """Broad tonal washes, old linen, an angled pass of a drying brush,
    then an intermittent picked edge and the few visible tacking stitches.
    """
    rng=np.random.default_rng(560+seed*31)
    X,Y=x,y
    ishood=seed in (10,11)
    # Warp and nap follow each cut, rather than the vertical atlas axis.
    angle=[.21,-.28,.31,-.38,.12,-.37,-.27,-.51,.42,-.31,.20,.39,.14,-.19,.05][seed]
    a,b=np.cos(angle),np.sin(angle)
    u,vv=a*x+b*y,a*y-b*x
    s=seed*20.35
    fibre=brush(.4*u+s,.068*vv)+.63*brush(.13*vv,.5*u-s)
    drag=brush(.122*u-s,.024*vv)+.65*brush(.24*u+.028*vv,.036*vv+s)
    soft=brush(.035*u+s,.017*vv)
    tooth=brush(x*.45,y*.42+s)
    # Rough selvage, shorter fibres on the bias. Tugged corners sit proud
    # of the dark fabric while the inner seam disappears into the weave.
    r=x+4*brush(.043*x+s,.019*y)+1.58*fibre+.94*tooth
    t=y+3.25*brush(.039*x-s,.042*y)+1.76*drag+tooth
    d=signed(r,t,poly)
    width,height=np.ptp(poly,axis=0)
    m=(u/width+.5)
    n=(vv/height+.5)
    # Sample quiet interiors of the reference's light patches, avoiding
    # the old stitching. Use the dry folds from the existing cloth study.
    sx,sy=[(150,404),(320,439),(148,402)][seed%3]
    thread=sample(swatch,sx+12*np.sin(4*m+2*n+s),sy+20*np.sin(3*n-.57*m+s))
    interior=d<-4
    thread-=thread[interior].mean()
    thread=np.tanh(thread/31)*31
    tu=.5+(.72*(m-.5) if seed%2 else -.72*(m-.5))+.036*soft
    tv=.5-.69*(n-.5)+.03*drag
    if seed%3==0:tu,tv=tv,tu
    raw=sample(cloth,650+585*sat(tu),650+575*sat(tv))
    raw-=raw[interior].mean()
    value=shade+.36*raw+.63*thread+10*soft+8*drag+6*fibre+6*tooth+16*(n-.5)-11*(m-.5)
    if ishood:
        # The patch takes the shadow of the fold it sits in.
        value+=.43*(under-114)
        value=np.maximum(value,under*.57+84+5*drag+3*fibre)
    elif seed>=12:
        value+=.23*(under-113)
        value=np.maximum(value,under*.76+36+6*fibre)
    else:
        value+=.23*(under-(88 if seed<4 else 55))
        if seed in (8,9):
            value+=8*fall((v-80)/42)
        # Some of the older mend is lighter where the overlaid strip has
        # protected it. Keep the edges of each underpatch visible.
        if 4<=seed<8:
            value=np.maximum(value,shade-18+.21*(under-52)+7*drag+4*tooth)
    # A few dry, directional skips in the pigment.
    streak=brush(.026*u,.135*vv+.025*u+s)+.6*fibre+.38*soft
    value+=19*fall((streak-.54)*2)-12*fall((-streak-.56)*3)
    # Buffs and flakes in the direction of the weave. Accentuate a few
    # frayed centres, never a white band around the perimeter.
    scratch=brush(u*.052,vv*.22+s)+.65*brush(u*.09,vv*.46)
    worn=fall((9-np.abs(d+4))/7)
    fray=fall((scratch+.5*drag-.35)*2.3)*fall((8-d)/8)
    value+=fray*(10+worn*11)
    d-=fray*worn*3.2
    value+=worn*(8*drag+17*fall((soft+.3)*2)+10*fibre)
    value-=16*fall((3.8-np.abs(d+.5))/3.8)
    value=np.clip(value,69,211 if seed<10 else 226)
    # Cast a narrow, broken shadow into the supporting cloth.
    shadow=fall((6-d+.67*drag)/5)*sat(.31+.18*soft+.18*drag)
    v=mix(v*(1-shadow),value,fall((2.1-d)/4.15))
    for j,(p,q) in enumerate(zip(poly,np.roll(poly,-1,axis=0))):
        length=np.linalg.norm(q-p)
        a,b=(q-p)/length
        if seed in runs:
            places=runs[seed][j]
        else:
            places=np.arange(.10,.99,22/length)
            places=[loc+rng.uniform(-.036,.045) for loc in places if rng.random()>.32]
        lean=rng.uniform(-.4,.4)
        for h in places:
            loc=p+h*(q-p)+rng.uniform(-.9,1.8)*np.array([-b,a])
            thick=rng.uniform(1.10,1.93)
            reach=rng.uniform(5.0,7.8)
            angle=lean+rng.uniform(-.36,.35)
            ink=rng.uniform(36,63) if seed<10 else rng.uniform(53,82)
            if seed in (8,9,12):
                thick+=.18
                reach+=.72
            if (seed,j,h) in ((8,1,.71),(9,3,.62),(12,2,.51),(10,1,.23),(13,2,.30)):
                angle=.54
                stitch(v,X,Y,loc+2.2*np.array([a,b]),a,b,thick*.8,reach*.95,-.48,ink+13,tooth)
            stitch(v,X,Y,loc,a,b,thick,reach,angle,ink,tooth)
    return v

panels=[('mantle',(504,6,514,304)),('skirt',(6,321,463,184)),('armR',(408,516,196,389)),
        ('armL',(615,516,196,389)),('legR',(6,516,190,502))]

def repaint(baseline,reference,aa=3):
    source=baseline.texture.mean(2)
    ref=reference.texture.mean(2)
    cloth=np.asarray(Image.open('materials.png').convert('L'),dtype=float)
    target=baseline.texture.copy()
    mask=np.zeros(source.shape,bool)
    v,n,uv,joints,weights,f=baseline.meshes[0]
    for k,box in panels:
        i,j,w,h=box
        coord=chart(v,uv,f,box,aa)
        bare,region=lift(k,coord,source,ref,box,aa)
        work=bare.copy()
        for seed,value,X,Y,P,q in pieces(k,coord):
            work[q]=linen(work[q],bare[q],X,Y,P,seed,value,cloth,ref)
        active=(region>0).reshape(h,aa,w,aa).any((1,3))
        grey=work.reshape(h,aa,w,aa).mean((1,3))
        target[j:j+h,i:i+w][active]=grey[active,None]*[1.021,1,.967]
        mask[j:j+h,i:i+w]=active
        # The knee wraps across both cropped edges of its island. Refill
        # only the affected part of the existing four-pixel bleed margin.
        if k in ('mantle','skirt'):
            edge=j+h-1
            # The lowest mantle block ends at row 311. Stop there so the
            # torso's guard pixels never undergo a second quantization.
            for offset in range(1,3 if k=='mantle' else 5):
                change=mask[edge,i:i+w]
                target[edge+offset,i:i+w][change]=target[edge,i:i+w][change]
                mask[edge+offset,i:i+w]=change
        if k=='legR':
            for off in range(1,5):
                for a,b in ((i-off,i),(i+w-1+off,i+w-1)):
                    change=mask[j:j+h,b]
                    target[j:j+h,a][change]=target[j:j+h,b][change]
                    mask[j:j+h,a]=change
    return np.rint(target.clip(0,255)).astype('uint8'),mask

def measure(model):
    """Luma in the file, measured inside the visible scrap and in a local
    band of exposed foundation cloth. Omit scraps obscured by later layers."""
    v,_,uv,_,_,f=model.meshes[0]
    marks={}
    for k,box in panels:
        i,j,w,h=box
        gray=model.texture[j:j+h,i:i+w].mean(2).ravel()
        coord=chart(v,uv,f,box,1)
        zones={}
        for seed,_,x,y,p,q in pieces(k,coord):
            d=np.full((h*w,),1.e4)
            d[q]=signed(x,y,p)
            zones[seed]=d
        bare=np.minimum.reduce(list(zones.values()))>6
        for seed,d in zones.items():
            inside=d<-8
            for later,z in zones.items():
                if later>seed:inside &= z>5
            outside=bare&(d<23)
            marks[seed]=(gray[inside].mean(),gray[outside].mean())
            print(k,seed,'repair / adjacent',*(round(a,1) for a in marks[seed]),'count',inside.sum(),outside.sum())
    return marks
