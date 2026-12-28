from studio import *
# Silversmith's patterns in the XZ plane
bow=[(0,642),(18,625),(39,618),(59,605),(75,587),(85,565),(89,540),(86,516),(66,479),
     (91,494),(112,491),(130,464),(118,464),(111,444),(95,431),(78,429),(67,419),(50,417),
     (43,430),(29,421),(33,392),(34,378),(23,370),(23,358),(29,350),(28,335),(19,329)]
bit=[(19,226),(79,226),(79,204),(23,204),(23,192),
     (51,192),(51,170),(23,170),(23,152),(105,152),(105,126),(21,126)]
foot=[(30,114),(14,109),(0,100)]
outline=bow+bit+foot+[(-x,z) for x,z in (bow[1:]+[(19,145)]+foot[:-1])[::-1]]
wing=[(45,450),(87,473),(100,471),(94,457),(81,447),(69,449),(57,442)]
eye=[(7,577),(30,591),(47,579),(58,562),(62,539),(58,516),(48,498),(33,486),(17,483),(8,501)]
oculus=eye+[(-x,z) for x,z in eye[::-1]]
shapes=[outline,oculus,wing,[(-x,z) for x,z in wing]]
def inset(poly,d,inner):
    p=np.array(poly,float)
    delta=np.roll(p,-1,0)-p
    n=delta[:,::-1]*np.array([-1,1])
    n/=np.linalg.norm(n,axis=1)[:,None]
    if np.sum(delta[:,1]*p[:,0])<0:n*=-1
    if inner:n*=-1
    m=n+np.roll(n,1,0)
    return p+d*m/np.maximum(np.sum(n*m,1),.94)[:,None]
def key():
    s=Shape('p-key');front=[];back=[];tabs=[]
    def project(i):x,y,z=s.v[i];return x,z
    def uv(i):
        x,z=project(i);return ((x+132)/264,(z-96)/550)
    for k,path in enumerate(shapes):
        n=len(path)
        left=[];right=[];outside=[];inside=[]
        bev=inset(path,3.1 if k>=2 else 4.2,k>0)
        for j,((x,z),(u,w)) in enumerate(zip(path,bev)):
            # thicker at collar and flared at the pommel
            sy=np.interp(z,[100,120,150,222,320,341,351,360,380,388,402,440,470,535,624,642],[6,19,15,15,15,22,22,16,23,23,16,14,10,12,12,7])
            if z<300 and x>22:sy=6
            if z>400 and abs(x)>70 and z<491:sy=6
            if k==1 and abs(x) in (7,8):sy=6.5
            if k>1:sy=6.5
            outside.append(s.add((x,-sy,z)))
            inside.append(s.add((x,sy,z)))
            left.append(s.add((u,-sy-10,w)));right.append(s.add((u,sy+10,w)))
        s.planar(outside,left,'key',uv);s.planar(inside,right,'key',uv)
        front.append(left);back.append(right)
        for j,(x,z) in enumerate(path):
            a,b,c,d=outside[j-1],outside[j],inside[j],inside[j-1]
            if k==1 and abs(x) in (7,8) and path[j-1][1]==z:
                tabs.append([a,b,c,d] if x>0 else [b,a,d,c])
                continue
            # A continuous strip per rim
            u0=j/n;u1=(j+1)/n
            s.face([a,b,c,d],'rim',[(u0,0),(u1,0),(u1,1),(u0,1)])
    for loops in [front,back]:s.patch(loops,project,'key',uv)
    # Suspended octagonal-cut stone, set directly into the opening at both ends
    upper,lower=tabs
    waist=[s.add((x,y,541)) for x,y in [(-21,-21),(0,-27),(21,-21),(28,0),(21,21),(0,27),(-21,21),(-28,0)]]
    s.band(lower,waist,'stone',0,.54,'hard-light')
    s.band(waist,upper,'stone',.54,1,'hard-light')
    return s
@tile('rim')
def rim(u,v):
    k=wave(TAU*(8*u+.06*np.sin(v*6)))
    c=sample('gold',u,v)*cc(.53+.46*k+.16*ga(v-.4,.23))
    c=fillet(c,v-.49,.24,.79+.48*k)
    return c+mul(ga(abs(v-.5)-.47,.05),[58,44,21])
@tile('stone')
def jewel(u,v):
    a=(u*8)%1
    q=wave(6.283*u*4+v*.7)*.73+wave(4*6.283*u)*.25
    c=ramp(v,[(0,(133,34,27)),(.2,(255,177,12)),(.46,(255,93,0)),(.53,(240,57,3)),(.54,(255,176,36)),(.57,(203,40,16)),(.77,(240,71,12)),(1,(255,185,36))])
    c*=cc(q*.59+.71)
    c+=mul(ga(v-.54,.02)+ga(a,.07)+ga(a-1,.07),[43,87,58])
    # Distinct facets. Each pair of triangular cuts throws a different reflection.
    F=(u*8)%4
    lo=np.select([F<1,F<2,F<3],[.73,1.18,.72],1.05)
    hi=np.select([F<1,F<2,F<3],[1.04,.65,1.13],.78)
    c*=cc(np.where(v<.54,lo,hi))
    c+=mul(ga(v-.305-.13*a,.14)*cl(2.2-F),[55,54,4])
    c+=mul(ga(u%0.5-.104,.024)*ga(v-.716,.11),[117,175,203])
    return c+mul(ga(v-.54,.018),[121,85,36])
@tile('key')
def metal(u,v):
    x=u*264-132;y=v*550+96;X=abs(x)
    # Signed highlights on every edge. Analytic bevels leave the mesh free for the piercings.
    d=u*0+1000;nx=d.copy();ny=nx.copy()
    for i,path in enumerate(shapes):
        poly=np.array(path)
        delta=np.roll(poly,-1,0)-poly
        side=np.sign(np.sum(delta[:,1]*poly[:,0]))*(1 if i else -1)
        for (a,b),(e,f) in zip(poly,delta):
            t=cl(((x-a)*e+(y-b)*f)/(e*e+f*f))
            dd=(x-a-e*t)**2+(y-b-f*t)**2
            nx=np.where(dd<d,-f*side/hypot(e,f),nx)
            ny=np.where(dd<d,e*side/hypot(e,f),ny)
            d=np.minimum(d,dd)
    d=d**.5
    r=np.hypot(x,y-539);ang=np.arctan2(x,y-539)
    n=speck(u*2,v*3)
    sun=.78*ny-.56*nx
    s=.62+.22*np.sin(ang*6+.5)+.14*np.sin(ang*14)+.04*n
    s+=.2*np.sin(y/18+x/46)+.54*ga(d-4,1.28)+.26*ga(d-2,2.7)*sun-.21*ga(d-6,1.86)
    s=np.where(d<3.6,.49+.5*sun+.14*np.sin(y/12)+.07*n,s)
    s+=.25*ga(r-76,7)
    c=ramp(s,[(-.2,(72,31,23)),(.18,(125,53,22)),(.44,(183,99,33)),(.77,(232,155,49)),(1,(255,201,90)),(1.26,(255,238,154)),(1.65,(255,255,210))])
    c=mix(c,sample('gold',u,v)*1.38,.245)
    # bands of recessed repousse and seed-shaped chisel marks around the bow
    t=abs(ang)
    D=r-75
    g=cl((t-.23)*8)*cl((2.56-t)*8)
    q=(t*3.5+.56)%1
    inlay=abs(D+2*np.sin(4*q))+(q-.5)**2*25
    c=mix(c,[95,40,18],g*smooth((5-inlay)/2))
    c+=mul(ga(inlay-5.7,1.15)*g*cl(.45+q),[32,29,26])
    # Round shank with a sunk flute and turned beads
    trunk=(y<404)&(X<21)
    stem=ramp(x,[(-20,(125,54,21)),(-16,(255,192,72)),(-10,(255,231,136)),(-5,(230,143,38)),(6,(182,86,25)),(14,(125,58,23)),(18,(231,148,55)),(21,(111,49,24))])
    stem*=cc(.95+.12*np.sin(y/22)+.065*n)
    flute=(X/6.5)**4+abs((y-248)/71)**14
    stem*=cc(1-.32*smooth((1.17-flute)*2))
    stem+=mul(ga(flute-1.15,.48),[56,43,21])
    c=mix(c,stem,trunk*smooth((d-1)/4))
    for z,w in [(119,10),(338,9),(351,6),(369,6),(384,13),(403,5)]:
        c=fillet(c,y-z+.0035*x*x,w,.89+.32*ga(x+11,8)+.2*ga(x-20,6))
    # set in two gilded almond-shaped bezels
    for z,w,h in [(442,25,38),(615,19,24)]:
        D=((X/w)**1.37+(abs(y-z)/h)**1.37)**.73
        c=mix(c,[86,35,18],smooth((1.04-D)*13))
        c=fillet(c,D-1,.16,1.06+.2*np.sin(x/6))
        c=flame(c,x,y-z,w*1.25)
    for side in [-1,1]:
        c=button(c,x-side*57,y-432,7)
    for z in [498,579]:
        c=mix(c,fillet(c,y-z,5,1.12),smooth((28-X)/9))
    # Fresh burnish across the bow. Its high spots read at mobile size.
    c+=mul(ga(y-535+.36*x,51)*ga(r-76,9)*.66,[12,25,20])
    # Edge abrasions on the face, especially where the bit would contact the lock
    c+=mul(ga(d-2.9,1.1)*cl(speck(u*6,v*9)*2.6-.86),[65,54,33])
    c+=mul(ga(d-1.8,1.65)*cl(.26+sun)*.6,[58,50,39])
    for xx,yy,L,D in [(63,220,7,4),(88,132,6,4),(38,179,3,1),(-6,337,4,4),
                       (8,261,7,3),(-62,481,4,5),(73,570,7,6),(-79,516,8,4),(-17,622,4,2)]:
        f=ga(x-xx,L)*ga(y-yy-(x-xx)*D/L,1.1)
        g=ga(x-xx,L)*ga(y-yy-1.6-(x-xx)*D/L,.78)
        c*=cc(1-.52*f)
        c+=mul(g,[99,79,50])
    return c
