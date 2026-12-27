"""Paint in three dimensions. Fit selected areas of the gouache study over cylinders and
drapery with guide curves. Cast shadows, old patches, fold creases, dry scumbling and
the broken counterlight are all baked here and require only base colour in the game."""
import numpy as np
from figure import *
from atlas import unwrap
def sat(a):return np.clip(a,0,1)
def step(x,w=.006):return sat(x/w+.5)
def gauss(x):return np.exp(-x*x)
def noise(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z)
    def hash(a,b,c):
        key=(a*1619+b*31337+c*6971)&65535
        return rand[key]
    i,j,k=[np.floor(a).astype('i') for a in (x,y,z)]
    x=x-i;y=y-j;z=z-k
    return mix(mix(mix(hash(i,j,k),hash(i+1,j,k),x),mix(hash(i,j+1,k),hash(i+1,j+1,k),x),y),
               mix(mix(hash(i,j,k+1),hash(i+1,j,k+1),x),mix(hash(i,j+1,k+1),hash(i+1,j+1,k+1),x),y),z)
rand=np.random.default_rng(4729).uniform(-1.,1.,65536)
def sample(src,u,v):
    u=np.clip(u,0,src.shape[1]-1.001);v=np.clip(v,0,src.shape[0]-1.001)
    a=u.astype(int);b=v.astype(int)
    return mix(mix(src[b,a],src[b,a+1],u-a),mix(src[b+1,a],src[b+1,a+1],u-a),v-b)
def study(u,t,rows):
    # rows: distance, scan line, left/right in the source painting
    a,b,c,d=np.array(rows,float).T
    y=np.interp(t,a,b)
    x=mix(np.interp(t,a,c),np.interp(t,a,d),sat(.5+u*.5))
    return sample(concept,x,y)
def ambience(v,f):
    tri=v[f]
    s=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    area=np.linalg.norm(s,axis=1)
    n=s/area[:,None];N=np.zeros_like(v)
    for j in range(3):
        a,b=(tri[:,(j+i)%3]-tri[:,j] for i in (1,2))
        a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None]
        np.add.at(N,f[:,j],n*np.arccos(np.clip((a*b).sum(1),-1,1))[:,None])
    N/=np.maximum(1e-6,np.linalg.norm(N,axis=1)[:,None])
    o=tri.mean(1);vis=[]
    for p,l in zip(v,N):
        r=o-p
        d2=(r*r).sum(1);mask=(d2<.43)&(r@l>0.001)
        a=r[mask];b=d2[mask]
        flux=(a@l)*np.maximum(0,-(n[mask]*a).sum(1))/(b+.0001)
        vis.append((flux*area[mask]/(2*pi*b+area[mask])*(1-np.sqrt(b/.43))).sum())
    return N,np.array(vis)
def stroke(a,b,c):
    # Along the fabric grain. Vary edge and pressure at three sizes.
    lo=noise(a*17+b*9,c*6,b*21+a*4)
    br=noise(50*a+lo*1.1,49*b,c*14+lo*.4)
    fr=noise(125*a,136*b,c*43+br)
    return lo,br,fr
def patch(val,x,y,w,d,angle,shade,rough):
    u=cos(angle)*x+sin(angle)*y;v=-sin(angle)*x+cos(angle)*y
    e=np.maximum(abs(u)-w,abs(v)-d)+.005*rough
    sel=abs(u)-w>abs(v)-d
    bar=np.where(sel,v,u)-e*.25
    val-=35*gauss((e-.003)/.005)
    val=mix(val,shade+rough*17+16*noise(u*63,v*20,1),step(-e))
    pt=gauss((bar/.023-np.round(bar/.023))/.156)*step(.012-abs(e))
    return mix(val,194+rough*25,pt)
# Body painting bounds on the two elevations of the study.
coats=[
 ([(0,122,121,249),(.35,153,144,245),(.62,186,133,243),(1.,217,125,247),(1.19,251,162,221)],
 [(0,112,776,922),(.39,150,791,901),(.76,188,782,906),(1.,223,767,916),(1.17,257,797,893)]),
 ([(0,508,151,213),(.37,550,148,221),(.76,598,132,215),(1,645,116,234),(1.18,663,158,215)],
 [(0,516,810,882),(.42,557,806,886),(.73,591,798,892),(1,635,781,913),(1.22,664,804,887)]),
 ([(0,878,123,237),(.43,917,119,241),(.76,951,109,240),(1,979,104,248),(1.17,1002,152,209)],
 [(0,876,784,898),(.43,912,789,898),(.75,950,782,902),(1,982,780,911),(1.18,1012,810,873)]),
 ([(0,1223,148,216),(.33,1256,143,213),(.72,1290,132,218),(1,1314,133,221),(1.19,1339,155,205)],
 [(0,1223,814,878),(.41,1265,807,886),(.79,1302,792,892),(1,1324,788,894),(1.19,1354,803,881)])]
arms=[
[(0,212,127,151),(.125,241,106,144),(.29,273,95,134),(.495,330,84,111),(.626,359,88,114),(.835,415,109,127),(.929,434,106,141),(.984,448,106,143),(1,455,113,136)],
[(0,596,114,166),(.22,657,114,147),(.37,694,113,137),(.52,724,107,129),(.68,751,107,126),(.83,783,110,125),(.942,802,103,139),(1,817,106,140)],
[(0,965,111,145),(.189,1000,94,139),(.339,1030,84,146),(.435,1051,83,144),(.54,1076,96,133),(.78,1113,106,131),(.86,1127,108,129),(.947,1145,98,143),(1,1154,103,136)],
[(0,1322,133,154),(.204,1352,126,143),(.355,1371,120,141),(.55,1400,110,132),(.69,1420,103,127),(.8,1438,100,118),(1,1457,96,112)]]
heads=[
 [(0,237,170,215),(.065,254,165,216),(.12,270,166,217),(.177,294,170,214),(.245,319,174,208),(.323,344,172,183)],
 [(0,632,165,207),(.077,653,163,212),(.13,672,164,214),(.212,696,169,207),(.28,719,181,201)],
 [(0,979,165,207),(.071,1004,159,214),(.141,1028,152,214),(.246,1064,160,201),(.32,1084,179,193)]]
def pigment(tag,p,n,occ):
    i='abcd'.index(tag[0]);part=tag[2:];x,y,z=p.T;nx,ny,nz=n.T
    s=-1 if '-1' in part else 1
    a,b,h=(p-hips[i]).T
    # mineral wash, no direct illumination is needed at runtime
    fl,br,gr=stroke(x+.19*z,y-.12*z,z)
    speck=noise(177*x,177*y,139*z)
    dry=gr*.47+speck*.53
    w=.005*fl+.003*br+.002*dry
    u=x-hips[i][0];v=y-hips[i][1]
    t=h/(chests[i]-hips[i])[2]
    lat=np.abs(nx);outer=lat;rim=1.;lit=1.;face=0
    if part=='coat':
        yaw=np.deg2rad(mix(hpS[i][2],chS[i][2],sat(t)))
        ct=np.cos(yaw);st=np.sin(yaw)
        A,B,C=(chests[i]-hips[i])
        aa=u-t*A-np.sin(t*pi)*[.044,-.042,.039,-.024][i]
        bb=v-t*B-np.sin(t*pi)*[.085,.067,.095,.052][i]
        xx=aa*ct+bb*st; yy=bb*ct-aa*st
        rad=mix(hpS[i][0],chS[i][0],sat(t))
        front=step(-yy,.12)
        u=xx/rad
        warp=t+.13*u*[.57,-.71,.68,-.77][i]+w*5
        l,r=coats[i]
        src=mix(study(-u,warp,r),study(u,warp,l),front)
        dark=57+src*.19
        value=(src-108)*1.06+108
        # the gathered sash dips over the pelvis instead of wrapping the neck
        line=warp-[.37,.41,.42,.36][i]+.039*np.sin(3*u+i)
        if i in (0,2):value=mix(43+.32*src,139+(src-149)*.83,step(line-.054,.035))
        if i in (1,3):
            value=value*.83+7
            value=mix(value,139+fl*28,step(.069-abs(line)))
        value+=18*gauss((line+.035)/.029)-36*gauss((line-.071)/.026)-22*gauss((line+.095)/.032)
        value+=13*np.cos(61*line+1.3*np.sin(3*u))*gauss(line/.2)
        # fan of angular creases
        pleat=noise(xx*20+t*(u+.4)*2,yy*12,t*2)
        value+=22*pleat-23*gauss((pleat+.43+br*.16)/.168)
        if i==0:
            value=patch(value,xx-.086,h-.347+front*.03,.061,.077,-.35,74,br)
        if i==1:value=patch(value,xx-.012,h-.361,.046,.049,.22,111,br)
        if i==3:
            value=mix(value,48+pleat*26+br*15,step(t-.74,.13)*front)
            value=patch(value,xx+.06,h-.308,.059,.074,.49,143,br)
        val=value
        outer=lat*sat((abs(u)-.46)*3)
    elif part.startswith(('leg','knee')):
        if i:
            va=hold(i,s);end=hips[i]+body(i,0)[2]@V(s*hpS[i][0]*.57,0,-.015)
            knee=mix(va,end,.55)+V(s*[0,.041,.058,.027][i],[-.09,-.11,-.093,-.072][i],0)
            t=(z-va[2])/(end[2]-va[2])
            c=np.where(t<.55,t/.55,(t-.55)/.45)
            mid=np.where(t[:,None]<.55,va+c[:,None]*(knee-va),knee+c[:,None]*(end-knee))
            u=(x-mid[:,0])*s
            val=study(-u/.115,t,[(0,454,118,141),(.196,466,116,144),(.45,480,119,148),(.708,501,126,158),(1.,522,144,174)])
            val=(val-51)*1.15+47
            l=t+.41*u+.053*np.sin(u*36+.35*i)+w*3
            val+=16*np.sin(l*29+fl)*gauss((l-.6)/.53)
            val-=27*gauss((l-.34)/.031)+33*gauss((l-.736)/.037)
            val+=21*gauss((l-.39)/.034)
            if (i==2 and s<0) or (i==1 and s>0):val=patch(val,u-.001,t*.41-.234,.049,.057,-.3,118,br)
            if i>1:
                val=mix(val,128+fl*29,step(.059+w-u*.28-(z-va[2])))
                val-=42*gauss(((z-va[2])-.053-w+u*.28)/.009)
            outer=nx*s
        else:
            u=s*(x-.025)-.169
            edge=z-.176+.21*s*u+.018*np.sin(50*u)+w
            val=study(-u/.13,z,[(0,28,129,151),(.12,50,116,159),(.163,69,108,159),(.228,89,102,171),(.35,123,103,175),(.424,154,118,175)])
            cloth=step(edge)*step(.022-y,.04)
            val=mix(143+fl*21+br*7+22*np.sin((z+.25*x)*31)*step(y-.09),val*.76+11,cloth)
            val-=34*gauss((z-.18+.05*np.cos(19*u))/.011)*step(y-.09)+31*gauss((z-.327+.02*np.sin(u*25))/.017)*step(y-.09)
            val-=34*gauss(edge/.014)*cloth
            if s>0:val=mix(val,patch(val,u+.007,z-.271,.060,.060,-.29,143,br),cloth)
            if s<0:val=mix(val,patch(val,u-.01,z-.266,.048,.057,.24,116,br),cloth*step(-y-.18,.041))
            val=mix(val,44+fl*18+br*11,step(z-.346,.065)*cloth)
            val-=32*gauss((z-.39+w+.19*x)/.012)*step(y-.1)
            outer=s*nx
    elif part.startswith('arm'):
        A,E,B=shoulder(i,s),elbow(i,s),hold(i+1,s)
        t=(z-A[2])/(B[2]-A[2]);te=(E[2]-A[2])/(B[2]-A[2])
        proj=np.where(t[:,None]<te,A+(t/te)[:,None]*(E-A),E+((t-te)/(1-te))[:,None]*(B-E))
        ax,ay,az=(p-proj).T
        r=np.maximum(.048,np.hypot(ax,ay))
        u=(ax+.13*ay)*s/r
        l=t+.022*u+w*1.85
        src=study(-u,l,arms[i])
        val=src*.94+2
        end=[.147,.36,.424,.201][i]+.06*np.sin(ax*31+ay*14+s)+.018*br+.01*gr
        val=mix(val,142+(src-140)*.63,step(t-end))
        if i==0:val=mix(145+fl*26+17*br,val,step(t-end))
        if i in (1,3):
            val=mix(62+fl*25+14*br,val,step(t-end))
        if i==2:
            crease=t+.21*ax+.132*ay+.027*np.sin(17*ax+1.3)+w*2
            val=mix(161+(src-162)*.71,val,step(crease-.437))
            for height in [.28,.353,.43]:
                val+=23*gauss((crease-height+.031)/.018)-52*gauss((crease-height)/.016)
        else:val-=46*gauss((t-end-.011)/.021)
        if i<3:
            # curved joint between heel and palm
            val-=28*gauss((l-.86)/.015)+23*gauss((l-.974+.045*u)/.019)
            val+=23*gauss((l-.932+.039*u)/.019)
            val-=29*gauss((t+.075*u-.963+w)/.012)*step(-ay)
            val+=14*gauss((t+.075*u-.939)/.009)*step(-ay)
            knot=t-.924+.029*u+.014*np.sin(4*u+i+s*.54)+w
            val+=gauss((t-.946)/.067)*(31*gauss((knot+.004)/.017)-66*gauss((knot-.021)/.012)+9*br)
            val-=47*gauss((t-.997)/.022)
            # knuckle shelf on the back, opposing heel and thumb on the inside
            if s>0:u=u+.09
            curve=t-.943+.036*u+.075*u*u-.011*(s+i-1)+w
            across=step(-ay,.045)
            val+=across*gauss((t-.921)/.081)*(33*gauss((curve+.019)/.021)-61*gauss(curve/.013))
            val-=39*gauss((t+.024*u-.876+w)/.013)*gauss((u+.19)/.57)
            val+=21*gauss((t-.927)/.037)*np.cos(14*u+fl+4*t)*step(ay,.06)
            val=mix(val,val*.94+19*noise(27*ax,31*ay,z*45),gauss((t-.947)/.051))
            val+=20*gauss((u+.46)/.46)*gauss((t-.906)/.027)
            val-=23*gauss((u+.17*np.sin(13*t+s)+w*2)/.22)*gauss((t-.657)/.174)
            val+=24*gauss((u-.38+.23*np.sin(12*t+s))/.28)*gauss((t-.60)/.208)
        else:
            boundary=t-.54+.052*np.sin(ax*43+ay*26)+.034*br+.024*gr
            val=mix(val,35+fl*17+br*11,step(boundary)*step(.92-t+.03*np.sin(ax*80)+.05*br))
        val-=33*gauss((t-te+.014*br)/.04)
        val-=26*gauss((u+.51-.32*np.cos(t*15))/.19)*gauss((t-.29)/.154)
        val+=15*gauss((u+.1+.34*np.sin(t*14))/.31)*gauss((t-.31)/.14)
        outer=nx*s
    elif part=='head':
        o,M=skull(i);u,v,g=((p-o)@M).T
        if i!=3:
            src=study(u/.118,g,heads[i])
            val=src*.98+18*fl
            q=g-.103-.058*np.sin(20*u+i)+w*2
            scarf=step(-q,.008)
            val=mix(42+.59*(val-54),val*.71+[49,76,-7][i],scarf)
            val+=21*gauss((q+.02)/.017)-33*gauss(q/.014)
            val-=20*gauss((q+.064)/.012)
            val+=15*np.sin(76*u+30*g+fl)+16*gauss((u-.014+.074*np.sin(10*g))/.019)
            val=mix(val,58+14*fl+13*br+17*np.sin(44*g+16*u+fl),step(v,.052))
        else:
            # The source portrait follows the inverted head. Map the nose,
            # eyelids and brow to the corresponding sculpted section rings.
            U=.5-u*2.84
            W=np.interp(g,[-.012,.022,.08,.114,.158,.19,.24,.307],[1.,.895,.69,.576,.426,.338,.171,0.])
            src=sample(portrait,U*portrait.shape[1],W*portrait.shape[0])
            src=src*.98+15*gauss((g-.16)/.106)
            face=step(-v-.034,.044)*step(.261-g,.049)*step(.115-abs(u),.023)
            val=mix(39+fl*15+br*13+17*np.sin(63*u+g*19+fl),src,face)
            lit=1-face*.86
            rim=1-face
    elif part=='rag':
        val=[70,58,56,48][i]+fl*31+15*br+11*np.sin((x+z*.36)*73+fl)
        if i==0:val+=47*step(y)
        if i==2:val+=39*step(z-4.32)*step(4.58-z)
    else:
        u,v,g=((p-hold(4,s))@orient(-s*9,s*12,10 if s<0 else 4)).T
        val=191+fl*15+br*8
        if 'palm' in part:
            val=study(s*u/.093,g,[(0,1456,241,261),(.062,1472,238,273),(.106,1484,237,273),(.16,1495,235,269)])
            val=val*.81+34
            val-=41*gauss((g-.108-.012*np.sin(u*31)-w)/.006)*step(-v)
            val-=30*gauss((g-.042+.3*u*s-w)/.005)
        else:
            val-=33*gauss((g-.214-w+.06*s*u)/.009)
            val-=21*gauss((g-.177-w-.15*s*u)/.007)
        val+=3-36*step(v)-28*gauss((g-.147-.1*s*u)/.016)
        val-=25*gauss((g-.021-.14*s*u)/.008)
        val-=29*gauss((g-.102)/.042)*gauss((s*u-.019+.67*(g-.097))/.009)
        val+=11*gauss((g-.066)/.028)*gauss((abs(u)-.045)/.032)
        outer=nx*s
    l=-.52*nx-.14*ny-.61*nz
    planes=.56*l+.44*np.round(l*3)/3
    # Broad, quiet pools of value, midtone scumbling, then an interrupted paper edge.
    val=val+lit*((26+sat((val-55)/85)*24)*planes+5+fl*12+br*8+gr*8+speck*4)
    val*=1-.69*sat(occ*1.55)
    val=np.clip(val,14,238)
    # A narrow brush runs round the high outside ridges only.
    # A broad underwash lets the very thin chalk cut read against dark iron.
    width=.14 if part.startswith(('arm','knee','leg')) else .099
    if part=='head':width=.17
    edge=np.maximum(np.minimum(outer-.84,(width-abs(ny-.137))*.89),-nz-.937)
    pressure=noise(17*x+4*z,19*y,14*z)+.20*br+.09*dry-.078*nx
    if part=='rag':rim=.44
    val+=25*np.minimum(sat((outer-.65)*3.0),sat(.79+pressure))*rim*sat(1.1-3*occ)
    light=step(edge+.032*br+.023*dry,.099)*step(pressure-.015,.36)*(.24+.76*step(-nz-.073,.19))*sat(1.13-4.1*occ)
    val=mix(val,233+8*gr,light*rim*.61)
    levels,left,right,yl,yh=edges
    reach=np.minimum(x-np.interp(z,levels,left),np.interp(z,levels,right)-x)
    across=np.abs(y-np.interp(z,levels,yl))*step(-nx)+np.abs(y-np.interp(z,levels,yh))*step(nx)
    chalk=step(.013+.003*br+.002*dry-np.hypot(reach,across),.008)*step(.012+pressure,.29)
    chalk*=.3+.7*step(.044-nz,.23)
    chalk*=step(.67-abs(ny),.22)*step(.32-nz,.27)
    if part=='head':
        chalk=np.maximum(chalk,step(.134-abs(ny),.08)*step(lat-.755,.14)*step(.08+pressure,.28)*step(.23-nz,.14)*sat(1-3*occ))
    if part=='coat' or part.startswith('leg') or (i==1 and part.startswith('arm')):
        chalk*=.32+.68*step(-nz-.29,.21)
    val=mix(val,239+8*gr,chalk*rim*.94)
    return val
def contours(ms):
    # Outer contours at 2 mm intervals. A skim of opaque gouache crosses a
    # polygon edge only if it actually contributes to the external silhouette.
    z=np.linspace(0,7.51,3756)
    lo=np.full_like(z,20);hi=np.full_like(z,-20);yl=z.copy();yh=z.copy()
    for m in ms:
        for a,b in set(tuple(sorted(e)) for f in m.F for e in zip(f,np.roll(f,1))):
            p,q=m.v[a],m.v[b]
            if p[2]>q[2]:p,q=q,p
            i,j=np.searchsorted(z,[p[2],q[2]])
            if j<=i:continue
            x=p[0]+(z[i:j]-p[2])/(q[2]-p[2])*(q[0]-p[0])
            y=p[1]+(z[i:j]-p[2])/(q[2]-p[2])*(q[1]-p[1])
            yl[i:j]=np.where(x<lo[i:j],y,yl[i:j]);yh[i:j]=np.where(x>hi[i:j],y,yh[i:j])
            lo[i:j]=np.minimum(lo[i:j],x);hi[i:j]=np.maximum(hi[i:j],x)
    return z,lo,hi,yl,yh
def bake(ms,images):
    global concept,portrait,edges
    edges=contours(ms)
    concept,portrait=images
    depth=1024
    out=np.zeros((depth,depth));cover=np.zeros_like(out,bool)
    v=np.vstack([m.v for m in ms]);f=np.vstack((ms[0].F,ms[1].F+len(ms[0].v)))
    n,occ=ambience(v,f)
    start=0
    for m in ms:
        # Interpolate paint assignments across the welded clothing and skin boundaries.
        tags=sorted(set(m.T))
        mask=np.zeros((len(m.v),len(tags)))
        for j,tag in enumerate(tags):
            mask[m.F[m.T==tag],j]=1
        for j,tag in enumerate(tags):
            if 'rag' in tag:mask[mask.sum(1)>1,j]=0.
        mask/=mask.sum(1)[:,None]
        for tag in tags:
            pixels=[]
            for j in np.flatnonzero(m.T==tag):
                tri=m.F[j]+start;uv=m.uv[j]*depth-.5
                lo=np.ceil(uv.min(0)).astype(int);hi=np.floor(uv.max(0)).astype(int)
                yy,xx=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
                M=(uv[:2]-uv[2]).T
                uvw=np.linalg.inv(M)@(np.array([xx,yy])-uv[2,None].T)
                w=np.array([*uvw,1-uvw.sum(0)]).T
                b=w.min(1)>=-1.e-6;w=w[b]
                if not len(w):continue
                pixels.append(np.column_stack((xx[b],yy[b],w@v[tri],w@n[tri],w@occ[tri],w@mask[m.F[j]])))
            a=np.concatenate(pixels);x,y=a[:,:2].astype(int).T
            P=a[:,2:5];N=a[:,5:8];N/=np.maximum(1.e-6,np.linalg.norm(N,axis=1)[:,None])
            alpha=np.maximum(0,a[:,9:])**2.35
            alpha/=alpha.sum(1)[:,None]
            values=np.zeros(len(a))
            for j,reg in enumerate(tags):
                ix=alpha[:,j]>1e-4
                if np.any(ix):
                    values[ix]+=pigment(reg,P[ix],N[ix],a[ix,8])*alpha[ix,j]
            out[y,x]=values
            cover[y,x]=True
        start+=len(m.v)
    print('texels',cover.sum())
    # Edge dilation. Use each texel's own patch for bilinear guard texels.
    for _ in range(10):
        prev=cover.copy()
        for j,k in ((0,1),(1,0),(0,-1),(-1,0),(1,1),(-1,-1),(-1,1),(1,-1)):
            sel=(~cover)&np.roll(prev,(j,k),(0,1))
            out[sel]=np.roll(out,(j,k),(0,1))[sel];cover[sel]=True
    out[~cover]=69
    warmth=1-np.abs(out-132)/154
    return np.clip(np.stack((out+4.2*warmth,out+1.1*warmth,out-4.36*warmth),-1),0,255)
if __name__=='__main__':
    from PIL import Image
    from proof import render
    ms=unwrap(build())
    img=bake(ms,[np.array(Image.open(s).convert('L'),float) for s in ('concept.png','portrait.png')])
    Image.fromarray(img.astype('uint8')).save('tmp/wash.jpg',quality=97)
    v=np.vstack([m.v for m in ms]);f=np.vstack((ms[0].F,ms[1].F+len(ms[0].v)))
    uv=np.vstack([m.uv for m in ms])
    im=Image.new('RGB',(1540,1670),'#bcb7af')
    for j,ang in enumerate([0,45,90,135,180]):
        bg=Image.new('RGB',(308,1670),['#151412','#a29f97','#e4ded2','#736f68','#0a0909'][j])
        a=render(v,f,uv,img,ang,size=bg.size,ppm=211)
        bg.paste(a,(0,0),a);im.paste(bg,(308*j,0))
    im.save('tmp/inks.png')
    wide=Image.new('RGB',(1480,1150),'#76716c')
    for j in range(4):
        a=render(v,f,uv,img,[0,42,110,180][j],center=V(0,0,6.85),size=(370,1150),ppm=499)
        wide.paste(a,(370*j,0),a)
    wide.save('tmp/study.png')
