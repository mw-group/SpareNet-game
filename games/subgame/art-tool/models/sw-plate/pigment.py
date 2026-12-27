"""Wet washes, dry edges and marks in developed sheet coordinates. Scalar values in sRGB."""
from form import *
def clip(q):return np.clip(q,0,1)
def soft(q):
 q=clip(q);return q*q*(3-2*q)
def bell(x,w):return np.exp(-np.square(x/w))
def sample(a,x,y):
 i=np.floor(x).astype(int);j=np.floor(y).astype(int);u=x-i;v=y-j
 i=np.minimum(np.maximum(i,0),a.shape[1]-2);j=np.minimum(np.maximum(j,0),a.shape[0]-2)
 return mix(mix(a[j,i],a[j,i+1],u),mix(a[j+1,i],a[j+1,i+1],u),v)
class Brush:
 def __init__(b,tag,seed,concept,scale=2):
    b.key=tag
    b.rng=rng=np.random.default_rng(seed)
    _,_,w,h=charts[tag];b.w=w;b.h=h;b.scale=scale
    b.y,b.x=y,x=(np.mgrid[:scale*h,:scale*w]+.5)/scale
    b.u=x/w;b.v=y/h
    def noise(rx,ry,tilt=0):
        X=(x+y*tilt)/rx;Y=y/ry
        X-=X.min()
        return sample(rng.standard_normal((int(Y.max()+3),int(X.max()+3))),X,Y)
    b.grain=noise(.94,1.3)
    b.dry=noise(1.3,6,-.11)*.76+.43*b.grain
    b.fiber=noise(2.4,16,.29)
    b.wash=noise(9,27,-.07)
    b.rub=noise(6,4,.4)
    b.waver=noise(4,11,.22)+b.grain*.3
    b.drag=noise(13,1.4,-.15)*.75+b.grain*.32
    # Mix pigment samples from six broad, unmarked passages of the concept painting.
    b.paint=0
    for p,(left,top,W,H) in enumerate([(208,247,38,52),(258,38,21,29),(217,495,54,39),(224,580,46,49),(1027,99,39,56),(1060,477,42,41)]):
        X=x*.95+y*rng.uniform(-.4,.4)+b.wash*1.8
        Y=y*1.06-x*.31
        c=sample(concept,left+abs((X+seed*21)%(2*W)-W),top+abs((Y+seed*18)%(2*H)-H))
        b.paint+=.89*np.clip(c-np.mean(c),-27,27)*(.35 if p!=1 else .63)
    b.paint+=b.fiber*3.9+b.grain*2.7+b.dry*2.3+b.wash*6+b.rub*4
    # Directional scumbles. Broken facets within broad planes of wash.
    b.chalk=noise(4.2,19,.37)
    b.clot=noise(8.7,13,-.58)
    b.cross=noise(18,3.9,-.48)
    b.flake=soft(.20+(b.chalk+.36*b.rub+.27*b.grain)*2)
    b.paint=b.paint*.57+8*(b.flake-.4)+11*(soft(b.clot*3.9+.6)-.46)+6*(soft(.25+b.cross*4)-.5)
    b.paint+=3*b.grain+3*b.dry+2*b.fiber
    # Wide, flat brushes loaded lightly with opaque grey. The angle and
    # chisel edge vary at each lift, like the dry work on the original painting.
    sc=np.zeros_like(x)
    strokes=np.random.default_rng(seed+401)
    for _ in range(round(w*h/87)):
        X=strokes.uniform(-4,w+9)
        Y=strokes.uniform(-21,h+1)
        ln=strokes.uniform(7,29)
        radius=strokes.uniform(1.1,6.8)
        tilt=strokes.uniform(-.58,.47)
        if strokes.random()<.19:tilt*=3
        a=max(0,int((X+min(0,ln*tilt)-radius-5)*scale))
        c=max(0,int((Y-4)*scale))
        e=int((X+max(0,ln*tilt)+radius+5)*scale)
        f=max(0,int((Y+ln+6)*scale))
        ix=np.s_[c:f,a:e]
        v=y[ix]-Y;u=x[ix]-X-v*tilt
        t=v+u*strokes.uniform(-1,.92)+.7*b.dry[ix]
        edge=radius*(1-v/ln*strokes.uniform(-.3,.8))-abs(u)+.57*b.grain[ix]+.52*b.dry[ix]
        alpha=soft(np.minimum(edge+.3,np.minimum(t,ln-t)))*soft(1.13+.42*b.dry[ix]+.49*b.fiber[ix])
        sc[ix]=mix(sc[ix],strokes.uniform(-21,23),alpha*.92)
    b.paint=b.paint*.63+sc*1.14
    b.A=np.full_like(x,74.)+b.paint
 def glaze(b,mask,tone):
    b.A=mix(b.A,tone,clip(mask))
 def rim(b,d,width,strength=1):
    # d measures distance inward from a rubbed corner.
    cut=width-d+b.waver*1.64+b.grain*.82
    b.glaze(soft(.55+cut*.16)*strength*.59,174+b.paint)
    b.glaze(soft(.3+cut*.7)*soft(1.35+b.rub*.65+b.fiber*.38+b.grain*.39)*strength,237+b.paint*.63)
 def lap(b,place,edge=1,depth=1):
    d=b.y-place*b.h+b.grain*.33+b.dry*.49+b.waver*.6
    b.glaze(soft((d+1)/1.8)*soft(1.1-d/(19*depth)+b.dry*.23)*.82,15+b.paint*.26)
    b.glaze(soft(d+1.2)*soft(4.5*depth-d+.88*b.dry),14+.28*b.paint)
    b.glaze(soft(1.2-abs(d+.64)),19+b.paint*.32)
    b.glaze(soft(1.1-abs(d+2.65)*.68+b.grain*.45)*soft(.24+b.wash*.72+b.rub*.45+b.grain*.5)*edge,213+b.paint*.75)
    b.glaze(soft(1.18-abs(d+4)*.42)*.26,149+b.paint)
 def stroke(b,ax,ay,dx,dy,width,col,opacity=1,rough=.24):
    # a single tapered brushstroke, local bounds for small stitches
    r=width*2+3;ss=b.scale
    a=max(0,int((min(ax,ax+dx)-r)*ss));c=max(0,int((min(ay,ay+dy)-r)*ss))
    e=int((max(ax,ax+dx)+r)*ss)+1;f=int((max(ay,ay+dy)+r)*ss)+1
    if min(e,f)<0:return
    ii=np.s_[c:f,a:e]
    x=b.x[ii]-ax;y=b.y[ii]-ay
    l=clip((x*dx+y*dy)/(dx*dx+dy*dy+.0001))
    d=np.hypot(x-l*dx,y-l*dy)
    b.A[ii]=mix(b.A[ii],col+b.grain[ii]*4,opacity*soft(width*(1-.17*l)+.6-d+rough*b.grain[ii]))
 def incision(b,x1,x2,y):
    # isolated, broken gouges. No alphabet, glyphs or atlas tiles.
    rng=b.rng
    n=rng.integers(2,4)
    drift=rng.uniform(-.12,.09)
    for i in range(n):
        t=(i+rng.uniform(.1,.85))/n
        ax=mix(x1,x2,t);ay=y+(ax-x1)*drift+rng.uniform(-1.8,1.8)
        dx=rng.uniform(3.2,7.8);dy=rng.uniform(-6,4)
        if i%3==1:dx+=3.4;dy*=.33
        r=rng.uniform(.67,1.35)
        b.stroke(ax-.26,ay+1.57,dx,dy,r,173,.67,.49)
        b.stroke(ax,ay,dx,dy,r,29,.77,.32)
 def stitch(b,x,y,angle,len0=12,w=2.25):
    dx=len0*cos(angle);dy=len0*sin(angle);x-=dx/2;y-=dy/2
    for a,c in [(x,y),(x+dx,y+dy)]:
        b.stroke(a,c+.77,0,.2,w+1.58,142,.73)
        b.stroke(a,c,0,.3,w+1.24,10)
    b.stroke(x+.8,y+1.45,dx,dy,w+1.44,14,.76)
    b.stroke(x,y,dx,dy,w+.45,10)
    b.stroke(x+.5,y-.6,dx*.89,dy*.89,w*.62,36,.94)
    b.stroke(x+1,y-1.2,dx*.63,dy*.63,.51,87,.81)
 def cord(b,dist,length,width):
    r=dist/width
    u=length/(width*1.68)+.5*r+.09*r*r+b.grain*.012
    lobe=np.cos((u%1-.5)*pi)
    profile=1-r*r
    mask=soft((profile+.25*(lobe-.5))*.45*width+.3)
    b.glaze(soft(1.74-abs(r-.27))*.92,8+.15*b.paint)
    b.glaze(mask,9+clip(profile)*lobe*(28+15*bell(r+.4,.39))+3.6*b.dry+3*b.grain+
       16*bell(u%1-.3,.055)*bell(r+.34,.55)+14*bell(r+.82,.09)*lobe)
 def lower(b,place,inside,scale=1):
    # Dark thickness, pooled shadow with a broken edge and the paper tooth on the lip.
    d=(b.v-place)*b.h+.33*b.grain+.35*b.waver
    a=(inside-place)*b.h
    b.glaze(soft(d+1)*soft((a+12*scale-d+b.clot*3)/(10*scale))*.89,20+.32*b.paint)
    b.glaze(soft(d+.95)*soft(a+.4-d),16+b.paint*.23)
    b.glaze(soft(1.42-abs(d+.85)*1.15+b.dry*.4),29+b.paint*.55)
    b.glaze(soft(1.27-abs(d+1.9)*.92+b.grain*.43)*soft(.33+b.wash*.38+b.clot*.69+b.rub*.35),144+b.paint*.83)
    b.glaze(soft(1.4-abs(d+1.8)*1.2+b.grain*.57)*soft(-.33+b.rub*.75+b.wash*.5),192+b.paint*.58)
 def chips(b,c,span,strength=1):
    layer=soft(.4+.74*b.wash+.59*b.rub+.47*b.grain+.43*b.chalk)
    b.glaze(soft(1-(abs(c)+b.waver*1.2-span)*.79)*strength*layer,202+.9*b.paint)
    b.glaze(soft(.46-(abs(c)+b.dry*1.7-span*.46))*strength*layer,242+b.paint*.55)
 def plane(b,tones):
    return np.interp(b.u+.004*b.waver+.003*b.dry,*zip(*tones))
 def nail(b,x,y,r=1.8):
    # Short flattened nails, with a dark socket and a nick on the peened head.
    for dx,dy,t,c in [(.4,1.1,1.6,31),(.1,.54,1.24,14),(0,-.21,.97,89),(-.3,-.73,.77,135),(-.68,-1.03,.42,205)]:
        b.stroke(x+dx,y+dy,.16,.23,r*t,c,1,.23)
 def tiles(b):
    x,y,w,h,u,v=b.x,b.y,b.w,b.h,b.u,b.v
    # Edge of each lap, in order round the head from the nape.
    b.A=b.plane([(0,77),(.1,87),(.144,47),(.214,56),(.28,91),(.36,77),(.403,55),(.49,80),(.56,92),(.605,97),(.64,65),(.74,90),(.83,117),(.86,94),(.892,49),(.95,63),(1,77)])+.98*b.paint
    b.A+=soft((.38-v)*5+.5*b.rub)*17-13*soft((v-.59)*9+.33*b.chalk)
    b.glaze(soft((.167-v)*50),86+12*np.sin(u*17)+1.18*b.paint)
    # Rub only the shoulders of the fold, leaving wide passages of dry lead.
    b.rim(y,.9,.13+.62*soft(.21+b.clot))
    b.lower(.16,.245,.55)
    b.chips(y-6.5,1.3,.31)
    for j in [3,10,17,24]:
        d=(u-j/28)*w+.32*b.grain+.52*b.waver
        mask=soft((v-.177)*30)*soft((.78-v)*55)
        b.glaze(mask*soft((d+7)*.16)*soft(1.4-d*.21),21+.45*b.paint)
        b.glaze(mask*soft(.9-abs(d-4)*.42),17+.4*b.paint)
        b.chips(d-6,1.55,mask*.68)
        b.stitch(w*(j+.43)/28,h*(.48+.033*sin(j)),.18*sin(3*j),10,1.44)
        b.nail(w*(j+1.56)/28,h*.663,1.42)
    b.lower(.755,.873,.4)
    b.glaze(soft((v-.854)*54),18+.51*b.paint+4*b.dry+7*b.wash)
    b.chips((v-.717)*h+.5*b.dry,1.38,.59)
    for j in [2,8,13,19,23,26]:
        b.nail(w*(j+.15)/28,h*(.39+.05*cos(j)),1.66)
    for j in [1,6,9,12,16,19,22,27]:
        b.nail((j+.16)*w/28,4.31,1.71)
    for j in [1.97,7,8,20,21,26.03]:
        b.stitch(j*w/28,h*.731,1.51+.18*cos(j),9,1.53)
    for j in [4,11.9,16.3,20,24]:
        b.chips((u-j/28)*w+1.1*b.waver+v*4,1.62,soft((.6-v)*6)*.70)
    # Carry the broken fore-aft seam of the flat crown down its turned lip.
    for at in [.5,13.5]:
        seam=(u-at/28)*w+.37*b.waver+.33*b.grain
        strength=soft((.172-v)*76)
        b.glaze(strength*soft(1.49-abs(seam)*.69),24+.24*b.paint)
        b.chips(seam-2.06,1.07,strength*.76)
 def top(b):
    x,y,u,v,w,h=b.x,b.y,b.u,b.v,b.w,b.h
    cut=w*.54+1.26*b.waver+.39*b.grain
    d=x-cut
    edge=(1-np.hypot((u-.5)*2.1,(v-.5)*2.03))*w*.5
    b.A=121+b.paint*1.12+13*b.rub+10*b.wash
    b.glaze(soft(-(d-2)*.38),101+.98*b.paint+6*b.chalk)
    b.glaze(soft((.56-v)*4+.38*b.clot)*.55,164+b.paint)
    b.glaze(soft(1.2-abs(d+2)/8)*.87,31+.28*b.paint)
    b.glaze(soft(1.7-abs(d)*.73),21+.34*b.paint)
    b.rim(edge,1.6+1.86*soft((.49-v)*12),.74)
    b.chips(d-2.8,2.2,.89)
    b.chips((x-24)+.19*(y-36),4.6,soft((.38-v)*6)*.75)
    b.chips(y-19+.3*x,4,soft((.68-u)*5)*.73)
    for t in [.19,.78]:b.stitch(w*.54,t*h,-.29 if t>.5 else .17,12,2.1)
    for xx,yy in [(.617,.43),(.179,.46),(.745,.234),(.418,.925),(.892,.563),(.34,.107)]:b.nail(w*xx,h*yy,2.1)
 def apron(b):
    back=b.key=='nape'
    x,y,u,v,w,h=b.x,b.y,b.u,b.v,b.w,b.h
    d=(.5-abs(u-.5)-(.082 if back else .145))*w
    if back:
        b.A=b.plane([(0,54),(.18,74),(.33,83),(.57,85),(.71,106),(.84,86),(1,54)])+1.11*b.paint
        b.A+=14*soft((v-.39)*7+.3*b.clot)
        b.glaze(soft((.315-v)*5.11+.22*b.wash),25+.39*b.paint)
        b.glaze(soft((.115-v)*19+.13*b.dry),25+.41*b.paint)
        b.chips(d-3+1.8*b.chalk,2.73,.65)
        b.chips(x-73+4*b.wash,3,soft((v-.25)*4)*.6)
        b.chips((v-.625)*h+.66*b.clot,2.75,.74)
        b.incision(39,61,48)
    else:
        b.A=82+1.04*b.paint-19*u+9*b.chalk
        b.glaze(soft((.32-v)*7+.16*b.dry),34+b.paint*.41)
        b.chips(d-1.36,1.42,.71)
        b.nail(.67*w,h*.54,1.49)
    b.glaze(soft(.63-d),28+.48*b.paint)
    b.glaze(soft(1.2-abs(d+.5)),17+.27*b.paint)
    b.glaze(soft(((.081 if back else .14)-v)*22+.17*b.grain),18+b.paint*.18)
    b.lower(.68,.76,.4)
    b.glaze(soft((v-.74)*33),21+.29*b.paint)
    b.chips(y-h*.64,1.76,.92)
    for i,x0 in enumerate([.215,.79] if back else [.38,.62]):
        b.stitch(w*x0,8 if back else 5,1.7 if i else 1.37,16 if back else 11,2.57 if back else 1.47)
    if back:
        for i in [.161,.842]:b.nail(i*w,.564*h,2.25)
def paint(concept,original):
 from headpiece import patches,portrait_uv,xs,ys,us,vs
 from PIL import Image
 atlas=np.array(Image.open('garments.png'))
 for i,tag in enumerate([*patches,'tiles','crown','nape','jawR','jawL','lining']):
    x,y,w,h=charts[tag]
    if tag in patches:
        src,_=portrait_uv(tag)
        yy,xx=np.mgrid[:h,:w]+.5
        if tag=='face':
            U=np.interp(xx/w,us,xs);V=np.interp(yy/h,vs,ys)
        else:
            a,c=src.min((0,1));d,e=src.max((0,1))
            U=mix(a,d,xx/w);V=mix(c,e,yy/h)
        area=np.stack([sample(original[:,:,k],U-.5,V-.5) for k in range(3)],2)
    else:
        b=Brush(tag,551+i,concept,3)
        if tag=='tiles':b.tiles()
        elif tag=='crown':b.top()
        elif tag=='lining': 
            # Damp cloth. The pleat opens into two ridges and a sunken centre.
            d=b.u+.026*b.waver+.037*np.sin(6*b.v)
            b.A=np.interp(d,[0,.16,.28,.334,.39,.494,.58,.71,.78,.84,1],
                [15,20,36,53,24,16,32,49,21,32,14])+.64*b.paint+3*b.grain
            b.glaze(soft(1.33-b.v*3+.32*b.clot)*.64,16+.41*b.paint)
            b.glaze(soft((b.v-.91)*19),14+.26*b.paint)
            b.glaze(soft(1.4-abs(b.v-.91)*25+.36*b.grain)*.46,66+.62*b.paint)
        else:b.apron()
        tone=b.A.reshape(h,3,w,3).mean((1,3)).clip(7,248)
        q=clip((tone-6)/122)
        area=np.stack([tone+6*q,tone+.25*q,tone-4*q],2)
    atlas[y-5:y+h+5,x-5:x+w+5]=np.pad(np.uint8(area+.5),((5,5),(5,5),(0,0)),mode='edge')
 return atlas
if __name__=='__main__':
 from PIL import Image
 import io
 a=np.asarray(Image.open('concept.png').convert('L')).astype(float)
 b=np.asarray(Image.open(io.BytesIO(hero.raw(hero.g['images'][0]['bufferView']))).convert('RGB')).astype(float)
 Image.fromarray(paint(a,b)).save('tmp/ink.jpg',quality=98,subsampling=0)
