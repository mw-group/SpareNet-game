"""Colour and microrelief in head space, evaluated on the high surface at 4K."""
import numpy as np
from numpy import sin,cos,exp,sqrt,abs,arctan2,maximum as mx,minimum as mn,pi
from PIL import Image
def read(s):return np.asarray(Image.open('paint/'+s+'.png').convert('RGB'),np.float32)
def S(x):return np.clip(x,0,1)
def G(x):return exp(-x*x)
def fade(t):
    t=S(t)
    return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t[...,None]
def rgb(*c):return np.array(c,'f')
def dot(a,b):return (a*b).sum(2)
def unit(a):return a/mx(1e-6,np.linalg.norm(a,axis=2,keepdims=True))
plate=read('plate')
cartilage=read('helix')
sheet=read('fibre')
hair=sheet[6:-6,5:619]
skin=sheet[6:-6,638:-5]
skin=skin-skin.mean((0,1))
hair=hair-hair.mean((0,1))
def sample(sheet,u,v):
    h,w,_=sheet.shape
    a=abs((u.astype('i')+w)%(2*w)-w).clip(0,w-1)
    b=abs((v.astype('i')+h)%(2*h)-h).clip(0,h-1)
    return sheet[b,a]
def face(px,py,plate=plate):
    px=np.clip(px,0,1252);py=np.clip(py,0,1252)
    x=px.astype('i');y=py.astype('i')
    u=(px-x).astype('f')[...,None];v=(py-y).astype('f')[...,None]
    return (plate[y,x]*(1-u)+plate[y,x+1]*u)*(1-v)+(plate[y+1,x]*(1-u)+plate[y+1,x+1]*u)*v
def ip(v,k,r):return np.interp(v,k,r).astype('f')
def paint(idx,tag,wmm,hmm,hi,lo,U,V):
    x,y,z=[hi[:,:,i] for i in range(3)]
    X=abs(x);ao=hi[:,:,6];curv=hi[:,:,7]
    angle=arctan2(x/73,-(y+4)/99)
    t=abs(angle)
    # spatial pigment carries across the chin, throat and UV cuts
    skin_u=angle*844+x*1.28+y*.77
    skin_v=z*11.7-1.8*y
    pore=sample(skin,skin_u,skin_v)
    mottle=sample(skin,215+skin_u*.15,806+skin_v*.15)
    color=rgb(187,129,99)+pore*.58+mottle*.28
    depth=pore[:,:,1]*.0022
    rough=.565-pore[:,:,1]*.0015
    occ=1-(1-ao)*.8
    if tag in ('face','crown','jaw','neck','ear'):
        # Warm sheet under the cheeks, cooler in the submental plane.
        under=fade((1546-z)/36)
        color+=rgb(-11,-12,-9)*under[...,None]
        throat=fade((-y-12)/38)*fade((1545-z)/19)
        color-=rgb(15,16,14)*(throat*(.78*G((z-1524)/21)+.52*G((z-1514)/35)))[...,None]
        color+=rgb(3,-4,-4)*(G((X-42)/22)*G((z-1607)/20)*fade((-y-12)/28))[...,None]
        neck=fade((1540-z)/28)
        color+=(neck*G((X-24)/10)*6)[...,None]
        if tag=='ear':
            mask=G(((z-1610)/28)**4)*G(((y+7)/15)**4)*fade((X-67)/6)
            concha=(G((z-1607)/8)*G((y+10)/6)+.73*G((z-1619)/9)*G((y+4)/9)*fade((78-X)/2.5))*mask
            rim=G((X-80)/2.4)*mask
            color+=rgb(2,-9,-5)*mask[...,None]-rgb(54,50,44)*concha[...,None]
            color+=rgb(10,8,6)*rim[...,None]
            py=582-21.4*(z-1610)
            px=661+23.1*(y+7.2)-39*G((z-1589)/9)
            detail=face(px,py,cartilage)
            r=sqrt(((y+7.2-.194*(z-1611))/(14.75*(1+.17*(z-1610)/27)))**2+((z-1610)/27.2)**2)
            cover=fade((1.08-r)/.31)
            color=mix(color,detail*rgb(.953,.96,.926),cover)
            depth+=.0025*cover*(detail[:,:,0]-145)
            occ*=1-.04*mask
        if tag in ('face','crown','jaw','ear'):
            # The face plate has separate measured scales at the alae, eyes and lips.
            px=633+(x-.68*G((z-1567)/17))*(7.04+.06*G((z-1567)/13))
            py=ip(z,[1529,1541,1556,1567,1575,1589.8,1597,1613,1630,1646,1666,1696,1710],
                    [1250,1160,1054,976,911,785,722,599,481,364,225,14,0])
            pic=face(px,py)
            # blend out before projection grazes skin at temples, cheeks or under jaw
            blend=fade((-y-36)/34)*fade((67-X)/17)*fade((z-1528)/13)*fade((1704-z)/15)
            blend*=fade((1.035-(X/73)**2-(mx(0,1594-z)/67)**2)*3.2)
            blend*=1-fade((X-36)/15)*fade((1587-z)/30)
            color=mix(color,pic*.954+rgb(2,1,0),blend)+pore*.14
            e=X-31.7
            dz=z-1629.6-.08*e
            eye=fade((1-(e/15.)**2-(dz/5.4)**2)*4.5)*fade((-y-48)/24)
            lid=G(((e/17)**2))*G((z-1630)/10)*fade((-y-45)/21)
            lip=G((x/22)**4)*G(((z-1566)/7.4)**2)*fade((-y-60)/20)
            color+=rgb(-3,-3,-3)*eye[...,None]+rgb(6,7,6)*lip[...,None]
            color+=rgb(9,7,6)*(G(x/17)*G((z-1555)/4.2)*fade((-y-60)/30))[...,None]
            center=G(x/18)*G((z-1599)/23)*fade((-y-70)/22)
            rough=.56+.014*lid-.096*center-.046*lip+.018*eye-pore[:,:,1]*.0019
            depth=depth*(1-eye)+.00055*(pic[:,:,1]-120)*blend*(1-eye)
            occ=1-(1-ao)*(.57-.2*lid-.33*lip)
            # Root direction agrees with the tilted chignon pole in sculpt.py
            a=arctan2(x-.07*(z-1640),.623*(z-1640)-.78*(y+4))
            b=(.63*(y+4)+.78*(z-1640))*.01
            phase=a+.14*sin(4*b+2*a)+.052*sin(8*b+a*3.0)+.105*b
            cross=phase*(1228/pi)+3.7*sin(phase*24+6*b)+7*sin(phase*12-b*8)
            along=b*782
            strands=sample(hair,cross,along)
            shades=sample(hair,cross*.387+12,along*.43)
            limit=ip(t,[0,.23,.47,.64,.79,.95,1.16,1.28,1.45,1.6,1.78,2.32,3.15],
                       [1692,1695,1691,1684,1674,1661,1639,1627,1617,1609,1570,1550,1546])
            limit+=1.65*sin(7*angle+.7)+.84*sin(17*angle)+.68*cos(24*angle)
            # soften the hairline with shorter finer hairs and a few tapered wisps
            edge=sample(hair,angle*995+sin(angle*2+.3)*(z-1680)*2.1+12*sin(z*.084+6*angle),z*8)[:,:,0]
            margin=z-limit+(edge*.064+shades[:,:,0]*.054)
            f=fade((margin+8)/17)
            f=mx(f,fade((z-1701)/6))
            fringe=fade((margin+11)/13)*fade((13-margin)/16)
            fuzz=sample(hair,angle*810+2.2*(z-1680)*sin(6*angle+2)+8*sin(angle*9+z*.1),z*14)
            f=S(f+fringe*(.004*edge-.005*fuzz[:,:,0]))
            f=mx(f,fade((margin+14)/19)*S((edge+2)*.024)*.79)
            # Blended boundary around the rim carries over onto the ear UV.
            pinna=sqrt(((y+7-.13*(z-1611))/15.7)**2+((z-1610)/29.3)**2)
            f*=fade((pinna-1.01)/.27)
            f*=1-.47*G((t-1.78)/.31)*G((z-1573)/10)
            dark=rgb(40,27,23)+rgb(.78,.84,.96)*strands+shades*.37
            locks=sin(phase*14)+.65*cos(8*phase+.3)+.48*cos(24*phase+1.8)
            dark+=rgb(5,4,3)*locks[...,None]
            color=mix(color,dark,f)
            # Stray hairs lie on the skin at the temples, and taper into velvet on the nape.
            strand=0
            for j in range(8):
                q=(z-1611)*.055
                ridge=1.19+.016*j+.046*sin(q*1.61+j*.27+x*.025)+.016*sin(q*3.3+j*2.6)+.001*(z-1618)
                stroke=G((t-ridge)/(.0021+.00037*(j%3)))*fade((z-1589-j%5*9)/17)*fade((1668-z)/16)
                strand=mx(strand,stroke*(.43+.16*sin(j*4.2)))
            # Single swept lock traced along the off-centre part and temple
            for j in range(4):
                ridge=.52+(1696-z)*(.0112+j*.00035)+.036*sin(z*.091+j*.21+angle*3)
                trace=G((t-ridge)/.004)*fade((z-1641-j*7)/21)*fade((1707-z)/9)
                strand=mx(strand,trace*(.33+.12*sin(j*6)))
            color=mix(color,rgb(47,32,26),strand*(1-f))
            depth=depth*(1-f)+f*(strands[:,:,0]*.0032+shades[:,:,0]*.002+locks*.18)+.046*strand
            rough=rough*(1-f)+f*(.743-.0014*strands[:,:,0]-.022*locks)
            occ*=1-.06*G((z-limit+3)/7)
    else:
        # Twisted hair loops. Hue and fibre direction travel around the whole tuck.
        p=U*2*pi-pi
        a=p+V*1.57+.12*sin(2*p)
        cross=1228*a/pi+6*sin(8*V-4*a)+11*sin(5*a+V*5)
        strands=sample(hair,cross,982*V)
        shades=sample(hair,cross*.41,420*V)
        locks=.96*sin(a*5+.5)+.65*sin(11*a+2.4)+.51*sin(a*8-2*V)
        locks-=1.9*G(sin(2.5*a+1.03)/.3)+1.08*G(sin(6*a+.83)/.32)
        locks-=1.2*fade((.27-V)/.22)
        color=rgb(43,29,24)+rgb(.85,.96,1.06)*strands+shades*.33+rgb(7,5,3)*locks[...,None]
        depth=strands[:,:,0]*.0037+locks*.28
        rough=.719-.0015*strands[:,:,0]-.018*locks
    # Subtle diffuse occlusion on skin and deeper contact in the folds of the bun.
    color*=mx(.32,1-(1-occ)*.86+np.clip(curv,-.13,.12)*.5)[...,None]
    highn=unit(hi[:,:,3:6]);n=unit(lo[:,:,:3]);tang=unit(lo[:,:,3:6])
    bit=np.cross(n,tang)*lo[:,:,6:]
    gy,gx=np.gradient(depth)
    normals=unit(np.stack([dot(highn,tang)-gx,dot(highn,bit)-gy,mx(.35,dot(highn,n))],axis=2))
    orm=np.stack([S(occ),S(rough),np.zeros_like(occ)],axis=2)
    return np.clip(np.concatenate([color,normals*127.5+127.5,orm*255],axis=2),0,255).astype('u1')
