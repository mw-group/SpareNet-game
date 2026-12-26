import numpy as np
from math import pi
def pack(meshes):
    tiles={n:spec for m in meshes for n,spec in m.tiles.items()}
    for scale in np.arange(.94,.72,-.01):
        boxes=[(0,0,1023,1023)]
        result={}
        for n in sorted(tiles,key=lambda i:-np.prod(tiles[i][:2])):
            w,h,st=tiles[n];w=int(w*scale)+10;h=int(h*scale)+10
            fit=[(min(a-w,b-h),max(a-w,b-h),x,y) for x,y,a,b in boxes if w<=a and h<=b]
            if not fit:break
            _,_,x,y=min(fit)
            out=set()
            for i,j,a,b in boxes:
                if x>=i+a or y>=j+b or x+w<=i or y+h<=j:out.add((i,j,a,b));continue
                if i<x:out.add((i,j,x-i,b))
                if j<y:out.add((i,j,a,y-j))
                if i+a>x+w:out.add((x+w,j,i+a-x-w,b))
                if j+b>y+h:out.add((i,y+h,a,j+b-y-h))
            boxes=[r for r in out if not any(i<=r[0] and j<=r[1] and i+a>=r[0]+r[2] and j+b>=r[1]+r[3] and r!=(i,j,a,b) for i,j,a,b in out)]
            result[n]=(x+5,y+5,w-10,h-10)
        if len(tiles)==len(result):
            print('atlas',len(tiles),'tiles, utilization',sum(w*h for x,y,w,h in result.values())/1024**2)
            return result
    raise ValueError('atlas overflow')
def clamp(x):return np.minimum(1,np.maximum(0,x))
def ramp(x,a,b):return clamp((x-a)/(b-a))
def gauss(x,w):return np.exp(-np.square(x/w))
def arch(x,a,b,e=.006):return ramp(x,a-e,a+e)*ramp(x,b+e,b-e)
def noise(g,x,y,fx,fy):
    grid=g.uniform(-1,1,(int(fy)+9,int(fx)+9))
    u=x*fx;v=y*fy
    i=np.floor(u).astype(int);j=np.floor(v).astype(int)
    p=u-i;q=v-j
    p=p*p*(3-2*p);q=q*q*(3-2*q)
    i%=fx;j%=fy;h=(i+1)%fx;k=(j+1)%fy
    return (grid[j,i]*(1-p)+grid[j,h]*p)*(1-q)+(grid[k,i]*(1-p)+grid[k,h]*p)*q
def piece(name,style,w,h):
    g=np.random.default_rng(sum((i+17)*ord(a) for i,a in enumerate(name)))
    u,y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h)
    kind=style[0]
    wide=kind in ('lid','rail','spout','stile','spindle','web')
    pitch=1 if wide else .53
    def n(x,z,fx,fy):return noise(g,x,z,max(2,int(fx*pitch)),max(2,int(fy*pitch)))
    a=n(u,y,7,8);b=n(u,y,15,13)
    cut=n(u,y,42,26)*.005+n(u,y,85,90)*.002
    x=u+.023*a+.013*b+cut
    v=y+.014*b+.008*a+cut*.63
    wash=n(x,v,10,9)
    grain=n(x+.012*wash,v,24,14)
    stroke=n(x,v+.22*x,49,22)
    bristle=n(x,v,125,36)
    chalk=n(u,y,180,190)
    ob=n(u-.32*y,v,34,20)
    U=u+cut*.66+.006*grain+.006*b;V=y+.005*grain+.003*b+cut*.4
    def dist(c,z=U):return (z-c+.5)%1-.5
    def stripe(c,r,z=U):return gauss(dist(c,z),r)
    def lay(m,val):return C*(1-clamp(m))+val*clamp(m)
    def dotrow(freq,cen,rx,ry,offset=0,alpha=1):
        # Punched through the tool's die. Raised bright burr on one side of a sooty well.
        dx=((u*freq+offset+.5)%1-.5)/rx;dy=(y-cen)/ry
        d=np.hypot(dx,dy)+.046*stroke+.025*chalk
        rim=gauss(d-1.05,.235)
        B=C+(dy*57-dx*22+21)*rim-33*gauss(d,1.34)
        return lay(alpha*ramp(d,1.53,1.36),B*ramp(d,.77,1.04)+(10+10*clamp(-dy)+6*grain)*ramp(d,1.04,.77))
    # Dry broken strokes. The brightest marks are reserved for the arris.
    scuff=clamp(.74+grain*.64+bristle*.59+ob*.3+chalk*.21)
    def paper(mask,amt=1):
        return lay(mask*scuff*amt,248+chalk*6)
    shape=11*a+12*grain+9*ob+4*bristle+6*stroke+3*chalk+9*wash+6*np.sign(stroke+.32*grain)+8*np.sign(ob-.43)+6*np.sign(wash+.2)
    if kind=='end':
        d=np.hypot(u-.5,y-.5)*2
        C=style[1]+.6*shape-21*d+18*gauss(d-.9,.087)
        if style[1]>180:C=style[1]+shape*.15
    if kind in ('rail','stile'):
        angle=(U+.0625)*2*pi
        # Creased ovolo moulding and damage around the mitres
        face=np.abs(np.sin(angle));z=np.cos(angle)
        across=np.minimum(abs(dist(.6875)),abs(dist(.1875)))
        side=kind=='stile'
        end=np.minimum(y,1-y)
        if side:
            C=49+74*face+31*z+5*np.sin(angle+.6)
            C-=51*gauss(z+.82,.19)+26*gauss(end,.064)
            C-=23*gauss(y-.745,.05)*ramp(z,0,-1)
            C+=19*np.sin(3.5*y)-14*gauss(y-.75,.13)
        else:
            C=49+69*face-35*z+7*np.sin(angle)+19*np.sin(5*y)
            C-=46*gauss(dist(.936),.088)
            C-=32*gauss(end,.05)
            if style[1]=='barT':C-=50*gauss(y-.55,.33)*ramp(z,-.48,.03)
        # Carved channel veers outwards into a scroll at each end
        chase=across-(.072+.035*gauss(end-.12,.058)+.012*np.sin(4*pi*y))
        C+=8*gauss(across,.053)-32*gauss(chase,.014)+25*gauss(chase-.028,.016)
        C+=shape+8*ob-8*gauss(end,.081)
        C-=34*gauss(chase+.015,.027)
        C=paper(gauss(chase-.023,.012)*ramp(grain+wash,-.08,.29),.59)
        if side:
            C=paper(stripe(.902,.068)*(.93+.29*a)+stripe(.847,.014)*ramp(ob,.06,.58))
            C=paper(stripe(.075,.012)*arch(y,.023,.25))
        else:
            C=paper(stripe(.842,.032)+stripe(.038,.035))
            C=paper(stripe(.577,.018)*arch(y,.18,.83),.68)
        for axis in [.1875,.6875]:
            for sign in [1,-1]:
                dx=dist(axis);dy=(V if sign==1 else 1-V)
                if side:
                    t=dy/.14;dx=dx/.10
                    # Raised tongue tapering out of the sockets
                    line=np.abs(dx)-.78+np.maximum(t,0)*.53
                    C=C+arch(t,.06,1.5,.07)*(30*gauss(line-.18,.13)-48*gauss(line,.115))
                else:
                    dx=dx/.102
                    dy=(dy-.098)/.088
                    rad=np.hypot(dx,dy)
                    phi=np.arctan2(dy*sign,dx)
                    dg=rad-(.56+.31*np.sin(phi+.55*rad)+.05*grain)
                    C+=(-47*gauss(dg,.21)+28*gauss(dg-.26,.18)-24*gauss(rad,.56)+42*dy*gauss(rad,.82))*ramp(rad,1.25,.84)
                    C=paper(gauss(dg-.24,.116)*ramp(dy,-.7,-.05),.69)
        if side:
            C=dotrow(15,.936,.253,.013,-.3125)
        else:
            for axis in [.6875,.1875]:
                for j in range(3):
                    # three marks clustered on each face of the apron
                    cx=.5+(j-1)*.054
                    dx=dist(axis-.018)/.023;dy=(y-cx)/.014
                    dd=np.hypot(dx,dy)+.061*chalk
                    C=C+gauss(dd-1.02,.27)*(34+48*dx)
                    C=lay(ramp(dd,1,.68),17+7*grain)
    elif kind=='spindle':
        phi=(U+.0625)*2*pi
        C=87-9*np.sin(phi+.58)+16*np.cos(2*phi+.73)+36*np.cos(phi+.22)
        C+=np.interp(V,[0,.05,.103,.15,.243,.356,.4,.438,.49,.526,.55,.60,.638,.72,.77,.802,.84,.867,.93,1],[-55,28,2,-27,-3,12,42,-14,-38,4,5,12,-35,-15,-3,41,-37,-24,44,68])
        C-=16*np.sin(phi*4+.7*grain) + 27*gauss(y,.135) + 24*gauss(y-.968,.07)
        for pos in [.115,.378,.476,.546,.632,.796,.846]:
            C-=58*gauss(V-pos,.009)+21*gauss(V-pos,.022)
            C+=43*gauss(V-pos-.014,.006)
        flutes=8*(U+.055)+.12*grain
        C+=ramp(V,.855,.896)*(-57*gauss((flutes+.5)%1-.5,.147)+32*np.sin(2*pi*flutes))
        C+=shape*.95+8*np.sign(stroke+grain+.15)+9*gauss(V-.253,.11)
        C=paper(stripe(.833,.062)*ramp(.8+ob+wash,-.08,.92),.98)
        C=paper((gauss(V-.417,.017)+gauss(V-.810,.01)+gauss(V-.09,.015)+gauss(V-.987,.012))*ramp(-np.sin(phi+.78),-.65,.26)*ramp(grain+.6*b,-.66,.38),.86)
        C=dotrow(8,.957,.247,.018,.5)
    elif kind=='lid':
        phi=U*2*pi
        C=np.interp(V,[0,.09,.195,.215,.265,.288,.355,.384,.408,.45,.56,.696,.735,.77,.816,.864,.939,.98,1],[30,65,112,183,179,142,134,32,36,72,107,182,77,46,50,121,171,141,172])
        C+=35*np.cos(phi+2.62)+.86*shape
        C+=29*gauss(V-.437,.012)-31*gauss(V-.458,.009)
        C-=44*gauss(V-.789,.017)
        C=paper(gauss(V-.259,.017)+gauss(V-.21,.014)+gauss(V-.695,.022)*ramp(-np.cos(phi),-.35,.4)+gauss(V-.939,.029))
        C=dotrow(17,.321,.223,.032,.22)
        C=dotrow(17,.139,.205,.029,.22)
    elif kind=='spout':
        phi=2*pi*U
        C=98+49*np.cos(phi+.8)+17*np.cos(3*phi)+shape
        C+=np.interp(V,[0,.043,.076,.095,.14,.26,.68,.766,.812,.848,.882,.93,1],[-38,36,-48,-37,-18,-3,10,-29,43,76,-73,-92,-94])
        C=lay(ramp(V,.869,.898),14+shape*.25+23*stripe(.24,.13))
        C=paper((stripe(.52,.048)+stripe(.082,.033)*.74)*arch(v,.12,.703))
        C=paper(gauss(V-.855,.014)+gauss(V-.05,.011))
        C=dotrow(11,.119,.226,.015)
    elif kind in ('rib','stay','rung','snap','cord'):
        dark=kind in ('rib','stay')
        offset={'stay':0,'rib':1/12,'snap':0,'rung':.125,'cord':0}[kind]
        phi=2*pi*(U+offset)
        C=60-41*np.sin(phi)+16*np.cos(phi*2+.5)+shape*.7
        if dark:
            C-=16
            for pos in ([.032,.461,.881] if kind=='rib' else [.26,.515,.822]):
                C+=45*gauss(V-pos,.018)-48*gauss(abs(V-pos)-.023,.005)+23*gauss(V-pos-.007,.006)
                C=paper(gauss(V-pos+.006,.007))
            C=paper(stripe(.04 if kind=="stay" else .851,.102)*.98)
            C=dotrow(5,.90,.241,.008)
        elif kind=='cord':
            C=C*.45+15*stripe(.49,.13)
        else:
            C+=8-48*gauss(V,.14)+32*gauss(V-.21,.076)
            C=paper(stripe(.90,.065))
            C=dotrow(10,.277,.228,.045)
    elif kind=='web':
        # Wash collects inside the ribs. Long angular folds below the stitched edge.
        d=np.minimum(u,1-u)/.468
        p=V*16
        f=d+.044*grain+.019*bristle+.055*a
        C=65+shape*.79+14*wash-21*gauss(d,.16)
        C+=23*clamp(1.4-d)*ramp(grain+wash,-.27,.0)
        C+=np.interp(p,[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16],[-17,-6,28,26,-11,16,-21,-23,27,7,-16,21,-6,18,6,-15,8])
        for start,slope in [(3.2,.93),(6.0,.25),(9.25,1.35),(10.9,.36),(13.1,1.14),(15.2,.44)]:
            t=p-start+slope*(1-f)
            C-=(43*gauss(t,.128)+26*gauss(t+.22,.31))
            C+=29*gauss(t-.185,.17)
        C+=34*gauss(f-.122,.046)-27*gauss(f-.209,.043)
        C-=25*arch(f+.095*ob,.63,1.22,.06)+18*gauss(f-.4,.19)*ramp(wash,-.4,-.02)
        C+=21*gauss(d-.024,.019)-27*gauss(d-.076,.016)
        for low in (2.1,8.0,12.23):
            shaft=p-low+.47-.84*d+.029*grain
            C-=58*gauss(shaft,.095)+16*gauss(shaft,.25)
            C+=27*gauss(shaft-.12,.055)
            C=paper(gauss(shaft-.105,.044)*arch(d,.08,.79),.52)
        C-=41*ramp(f,.56,.836)+24*gauss(f-.9,.06)
        C+=29*gauss(d-.98,.054)
        C=paper(gauss(d-.998,.048)*ramp(grain+ob,-.46,.46),.74)
        C=dotrow(12,.957,.235,.018,.5,arch(d,.22,.85))
    elif kind=='milk':
        C=245+14*gauss(dist(.752),.166)-77*gauss(dist(.493),.083)+shape*.09+12*y-52*gauss(y,.147)
        C-=27*gauss(dist(.005),.073)*arch(y,.04,.81,.14)+16*ramp(y,.84,1)
    return np.clip(C,9,255).astype('uint8')
def paint(meshes,rects):
    atlas=np.full((1024,1024),61,np.uint8)
    for m in meshes:
        for n,(_,_,st) in m.tiles.items():
            x,y,w,h=rects[n]
            p=piece(n,st,w,h)
            atlas[y-5:y+h+5,x-5:x+w+5]=np.pad(p,5,mode='edge')
    return atlas
