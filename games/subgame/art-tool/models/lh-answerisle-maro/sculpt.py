"""Hand-laid patch cage. Dimensions are in the drawing's elevation grid."""
import math
from math import *
import numpy as np
import bpy,bmesh
from collections import Counter,defaultdict
S=1.779296875/846
V=[]; W=[]; F=[]; UV=[]; regions=[]
charts={'face':(6,6,476,336),'hair':(494,6,524,246),'bill':(494,264,264,78),
 'earL':(770,264,118,78),'earR':(900,264,118,78),
 'coat':(6,354,730,286),'crown':(748,354,270,286),'band':(6,652,1012,142)}
for k,s in enumerate('LR'):
    charts['leg'+s]=(6+k*222,806,210,212)
    charts['arm'+s]=(450+196*k,806,184,212)
    charts['hand'+s]=(842,806+112*k,176,100)
def vert(x,f,v,w='head'):
    V.append([float(x),float(f),float(v)])
    W.append({w:1.} if isinstance(w,str) else w)
    return len(V)-1
def mix(a,b,t):
    t=min(max(t,0),1)
    return {a:1-t,b:t}
def face(key,points,uv):
    x,y,w,h=charts[key]
    assert len(set(points))==len(points)
    F.append(points);regions.append(key)
    UV.append([((x+i*w)/1024,1-(y+j*h)/1024) for i,j in uv])
def connect(name,a,b,y0,y1,us=None,closed=True):
    if us is None: us=np.linspace(0,1,len(a)+closed)
    for i in range(len(us)-1):
        j=(i+1)%len(a)
        face(name,[a[i],a[j],b[j],b[i]],[(us[i],y0),(us[i+1],y0),(us[i+1],y1),(us[i],y1)])
def ziprow(name,a,b,y0,y1,closed=True):
    n=len(a)-1+closed;m=len(b)-1+closed
    i=j=0
    while i<n or j<m:
        p=[a[i%len(a)]];uv=[(i/n,y0)]
        if abs((i+1)/n-(j+1)/m)<.0001:
            i+=1;j+=1
            p.extend([a[i%len(a)],b[j%len(b)],b[(j-1)%len(b)]])
            uv.extend([(i/n,y0),(j/m,y1),((j-1)/m,y1)])
        elif (i+1)/n<(j+1)/m:
            i+=1;p.extend([a[i%len(a)],b[j%len(b)]]);uv.extend([(i/n,y0),(j/m,y1)])
        else:
            j+=1;p.extend([b[j%len(b)],b[(j-1)%len(b)]]);uv.extend([(j/m,y1),((j-1)/m,y1)])
        face(name,p,uv)
def hole(row,i0,i1,j0,j1):
    return [row[j0][i] for i in range(i0,i1)]+[row[j][i1] for j in range(j0,j1)]+[row[j1][i] for i in range(i1,i0,-1)]+[row[j][i0] for j in range(j1,j0,-1)]
def grid(name,rows,xs,ys,cuts=()):
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            if any(a<=i<b and c<=j<d for a,b,c,d in cuts):continue
            face(name,[rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]],[(xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1])])
def circle(n,r=.5,off=0):
    return [(.5+r*sin(2*pi*i/n+off),.5-r*cos(2*pi*i/n+off)) for i in range(n)]
def disk(name,rows,uvs,center,uc=(.5,.5)):
    for j,a in enumerate(rows):
        for i in range(len(a)):
            k=(i+1)%len(a)
            p=[a[i],a[k]];uv=[uvs[j][i],uvs[j][k]]
            if j==len(rows)-1:p.append(center);uv.append(uc)
            else:
                p.extend([rows[j+1][k],rows[j+1][i]])
                uv.extend([uvs[j+1][k],uvs[j+1][i]])
            face(name,p,uv)
def polar(rx,ry,v,n=24,w='head',f=0):
    return [vert(rx*sin(i*2*pi/n),ry*cos(i*2*pi/n)+f,v,w) for i in range(n)]
def rotate(a,k):return a[k:]+a[:k]
def trig(i,n):return sin(i*2*pi/n),cos(i*2*pi/n)
def hat():
    n=32
    # Hand-blocked dome flattens into a soft rolled wool rim
    poles=vert(0,-4,78-.0009765625/S)
    dome=[polar(r,r*1.02,v,n,f=-4) for r,v in [(153,168),(132,133),(103,106),(70,89),(34,80.5)]]
    disk('crown',dome,[circle(n,r/306) for r in (153,132,103,70,34)],poles)
    rows=[dome[0]+dome[0][:1]]
    for rx,ry,v,tilt in [(169,174,166,19),(188,189,178,20),(200,198,198,21),(202,200,217,22),(196,197,236,22),(182,185,248,22),(164,168,249,22),(164,167,261,21),(166,169,277,19),(163,166,285,17),(154,155,283,17)]:
        ring=[]
        for i in range(n):
            s,c=trig(i-16,n)
            ring.append(vert(rx*s,ry*c-3,v-tilt*c))
        rows.append(ring+[ring[0]])
    rows[0]=rotate(dome[0],16)+[dome[0][16]]
    # sculpt the visor out of the hatband with a rolled, tapered edge
    grid('band',rows,np.linspace(0,1,33),np.array([0,16,31,49,66,82,94,102,114,128,136,142])/142,[(10,22,9,10)])
    rim=[rows[9][10:23]]
    for j in range(4):
        edge=[]
        for i in range(-6,7):
            s,c=trig(i,n);t=cos(i*pi/12)
            x=(166+[5,8,7,1][j]*t)*s
            f=166*c-3+[34,60,61,33][j]*t**.85
            v=277-19*c+[13,22,32,25][j]*t+[1,3,9,9][j]+4*t*sin(i*pi/6)**2
            if abs(i)==6: edge.append(rows[9+(j>1)][16+i])
            else:edge.append(vert(x,f,v))
        rim.append(edge)
    rim.append(rows[10][10:23])
    vv=[0,.27,.45,.57,.78,1]
    for j,(a,b) in enumerate(zip(rim,rim[1:])):
        for i in range(12):
            p=[];u=[]
            for h,k in ((j,i),(j,i+1),(j+1,i+1),(j+1,i)):
                idx=rim[h][k]
                if idx not in p:
                    p.append(idx)
                    u.append((k/12,(vv[h] if 0<k<12 else .43 if h<3 else .57)))
            face('bill',p,u)
    # Align the inner hatband with the wider hairline below it.
    for sign in (-1,1):
        for i,delta in ((4,3),(5,6),(6,3)):
            theta=sign*(i*pi/16+radians(delta))
            V[rows[-1][16+sign*i]]=[154*sin(theta),155*cos(theta)-3,283-17*cos(theta)]
    return rotate(rows[-1][:-1],11)
# Front control net. The inner loops turn around the nose and lift into the two moustache wings.
fx=[0,14,25,39,58,77,94,108,122,135,144]
fz=[0,16,40,64,85,101,111,123,131,139,149,159,166,175,197,216,234,249,262,274,288,302]
def head(top):
    # rows: nominal height, max half width, forward and side depths
    dims=[(282,142,148,62),(306,143,148,62),(329,144,149,62),(351,145,151,60),
          (367,146,154,59),(378,147,157,58),(389,148,159,56),(397,148,159,54),
          (406,148,159,52),(415,147,159,50),(422,146,158,49),(429,144,158,47),
          (439,142,159,46),(451,136,160,44),(469,126,153,42),(485,111,137,39),
          (499,91,118,35),(507,70,92,30),(505,55,57,23)]
    # front-facing profile corrections by column
    zz={4:[364,366],5:[375,376,378],6:[386,386,385],7:[398,396,392,393,402,412,412,402,400,398],
        8:[403,399,396,397,407,415,415,409,408,407],
        9:[411,409,407,409,420,428,428,417,416,415],
        10:[419,417,416,419,429,432,432,425,422],
        11:[423,422,422,425,433,437,435,432,426,423,425],
        12:[427,426,426,430,438,442,440,435,429,425,428],
        13:[443,441,435,434,441,445,444,439,435,432,436],
        14:[456,453,448,443,446,450,449,445,442,441,447]}
    relief={1:[0,0,0,2,4,4,3,2],2:[0,0,0,1,2,2],3:[3,2,0,0,1,1,1,0],4:[10,7,1,0,0,1,2,3],
        5:[29,25,9,0,0,2,4,6,4],6:[30,26,11,0,0,3,6,8,6],7:[21,17,5,2,1,3,5,7,6],
        8:[11,15,16,16,12,12,14,12,6],9:[16,27,29,29,26,23,24,16,6],
        10:[12,23,24,26,24,21,19,12,5],11:[4,9,10,13,12,11,9,6,4],12:[0,0,0,4,5,6,6,5,3],
        13:[0,0,1,5,6,8,8,7,6,3],14:[1,2,6,9,10,11,12,11,9,7],
        15:[9,9,10,12,12,12,11,11,9,5],16:[12,12,11,11,11,10,10,9,6,3]}
    front=[top[:11]]
    for j,(v,r,d,h) in enumerate(dims):
        row=[]
        for i in range(-10,11):
            k=abs(i)
            frac=fx[k]/144
            t=asin(.947*frac)
            x=r*frac*(1 if i>=0 else -1)
            depth=h+(d-h)*(cos(t)-.3213)/.6787
            if k<len(relief.get(j,[])):depth+=relief[j][k]
            z=zz[j][k] if k<len(zz.get(j,[])) else v
            if j>=14:z-=[0,3,6,9,12][j-14]*frac**2
            row.append(vert(x,depth,z))
        front.append(row)
    us=np.linspace(0,1,21)
    ziprow('face',front[0],front[1],0,fz[1]/302,False)
    grid('face',front[1:],us,np.array(fz[1:20])/302)
    # Curls running from the temples to a soft point at the nape
    hrows=[top[10:]+top[:1]]
    for j,(v,r,d,h) in enumerate(dims):
        row=[front[j+1][-1]]
        R=[158,166,173,178,182,180,177,173,169,165,162,159,154,147,135,117,94,72,55][j]
        D=[156,166,175,181,185,186,185,183,181,178,174,168,162,154,141,122,100,77,58][j]
        for i in range(1,28):
            k=min(i,28-i);u=k/14
            a=u*1.935-.364
            q=exp(-((k-2.2)/2.15)**2)
            wave=sin((j-1.8)*.655)
            a+=sin(pi*u)*(.081*wave-.085*exp(-((j-10)/3)**2))
            lift=exp(-((j-3.6)/1.52)**2)
            ruf=(6+6*q)*sin(1.73*k-1+sin(j*.58)*.46)*sin(pi*(j+.55)/19)**.56
            xx=(R+ruf+18*q*lift)*cos(a)
            ff=-(D+ruf)*sin(a)
            if k<=3:
                ff=(1-k/4)*h+k/4*(-(D+ruf)*sin(4/14*1.935-.364+sin(pi*4/14)*(.081*wave-.085*exp(-((j-10)/3)**2))))
                ff+=sin(k*pi/4)*max(0,10*sin((j+1)*.56))
            if j==18:
                xx=55*cos(a)/cos(.364)
                ff=-58*sin(a)
            vz=[280,300,319,337,351,364,377,389,401,413,423,432,441,450,460,471,481,489,493][j]
            vz+= (sin(a*3+j*.34)*6+sin(pi*u*2)*wave*4)*sin(pi*j/18) + max(0,1-j/5)*32*sin(u*pi/2)
            if k<=3:vz+=(V[front[j+1][-1]][2]-vz)*(1-k/4)
            row.append(vert((xx if j!=0 else (151*cos(a)))*(1 if i<=14 else -1),ff,vz))
        row.append(front[j+1][0]);hrows.append(row)
    ziprow('hair',hrows[0],hrows[1],0,.05,False)
    keep=[1,3,5,7,9,11,13,15,17,18,19]
    for t,j in enumerate(keep):
        for sign in (1,-1):
            for k in range(1,6):
                idx=hrows[j][k if sign==1 else 28-k]
                if k==4 and 5<=j<=13:
                    V[idx]=[sign*(169-abs(j-9)*.4),-25+abs(j-9),[365,381,402,422,438][(j-5)//2]]
                if k<4 and j in (5,13):
                    V[idx]=[sign*([163,173,172][k-1] if j==5 else [144,150,155][k-1]),[39,19,-1][k-1],(366-12*sin(pi*k/4) if j==5 else 438+11*sin(pi*k/4))]
        if t==0:continue
        l=keep[t-1]
        for k in range(28):
            if 5<=l<13 and (k<4 or k>=24):continue
            pts=[(k,l),(k+1,l)]
            if k==27 and j>l+1:pts.append((28,l+1))
            pts.extend([(k+1,j),(k,j)])
            if k==0 and j>l+1:pts.append((0,l+1))
            if len(pts)==5:
                if k==0:
                    polys=[[pts[q] for q in p] for p in ((0,1,4),(4,1,2,3))]
                else:polys=[[pts[q] for q in p] for p in ((0,1,2),(0,2,3,4))]
            else:polys=[pts]
            for poly in polys:face('hair',[hrows[y][x] for x,y in poly],[(x/28,.05+.95*(y-1)/18) for x,y in poly])
    for sign,side in ((1,'R'),(-1,'L')):
        er=[r[::sign] for r in hrows[5:14:2]]
        e=hole(er,0,4,0,4)
        for j in [12,10,8,6]:
            k=(13-j)//2
            e.insert(13+k*2,hrows[j][0 if sign==1 else -1])
        loops=[e]
        for j in range(3):
            ring=[]
            for k in range(len(e)):
                a=2*pi*((k if k<13 else 12+(k-12)/2)-2)/16
                r=[1,.94,.69][j]
                x=[155,173,177][j]+r*(15*sin(a)+2*cos(a))-10*cos(a)**2
                f=[19,31,36][j]-r*32*sin(a)
                z=401-r*35*cos(a)
                ring.append(vert(x*sign,f,z))
            loops.append(ring)
        disk('ear'+side,loops,[[(.5+r*sin(2*pi*((k if k<13 else 12+(k-12)/2)-2)/16),.5-r*cos(2*pi*((k if k<13 else 12+(k-12)/2)-2)/16)) for k in range(20)] for r in (.5,.416,.36,.245)],vert(172*sign,32,401))
    bot=front[-1][:-1]+hrows[-1][:-1]
    neck=polar(54,50,506,24,mix('head','chest',.33))
    neck=rotate(neck,-5)
    ziprow('face',bot,neck,286/302,294/302)
    collar=rotate(polar(58,54,513,24,mix('head','chest',.7)),-5)
    connect('face',neck,collar,294/302,1)
    return rotate(collar,5)
def refine():
    adjacent=defaultdict(set)
    labels=defaultdict(set)
    for p,n in zip(F,regions):
        for i,k in enumerate(p):
            adjacent[k].update((p[i-1],p[(i+1)%len(p)]))
            labels[k].add(n.rstrip('LR'))
    for step in range(4):
        pull={}
        for k,links in adjacent.items():
            x,d,z=V[k]
            mat=labels[k]
            amount=0
            if 'hair' in mat and 'band' not in mat and z<487:amount=.31 if 'face' not in mat else .165
            if 'ear' in mat:amount=.21 if len(mat)>1 else .064
            if 'face' in mat and d>55 and z>365 and z<505:
                amount=.14 if abs(x)>46 else .07
                if abs(x)>100:amount=.245
                if z>475:amount=.26
            if 'coat' in mat and z<650:amount=.39
            if 'arm' in mat and z<641:amount=.33
            if 'hand' in mat and 'arm' not in mat:amount=.18 if step<2 else .035
            if 'leg' in mat and 872<z<904:amount=.14
            if amount:pull[k]=np.mean([V[h] for h in links],axis=0)*amount+np.array(V[k])*(1-amount)
        for k,p in pull.items():V[k]=p
def mesh():
    refine()
    used=sorted(set(k for f in F for k in f))
    m={k:i for i,k in enumerate(used)}
    me=bpy.data.meshes.new('Maro')
    me.from_pydata([(V[k][0]*S,-V[k][1]*S,(924-V[k][2])*S) for k in used],[],[[m[i] for i in p] for p in F])
    me.update()
    print('triangle allocation',Counter(r for p,r in zip(F,regions) for _ in range(len(p)-2)),sum(len(f)-2 for f in F))
    tex=me.uv_layers.new(name='Paint')
    for loop,uv in zip(tex.data,[u for f in UV for u in f]): loop.uv=uv
    bm=bmesh.new()
    bm.from_mesh(me)
    print('non manifold edges',len([e for e in bm.edges if not e.is_manifold]))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bm.to_mesh(me)
    bm.free()
    me.update()
    for p in me.polygons:p.use_smooth=True
    return me,[W[i] for i in used]

# Double-breasted coat, with shoulder openings and a recessed hem
cv=[0,10,21,61,106,133,159,186,226,246,254,260,270,286]
def coat(neck):
    rows=[rotate(neck,-6)]
    for j,(v,r,d,w) in enumerate([(519,76,71,.0),(532,108,91,0),(565,118,106,.02),(608,116,111,.04),(632,114,108,.1),(655,115,106,.24),(685,121,112,.45),(740,141,128,.7),(763,149,136,.8),(777,154,141,.84),(784,150,138,.87),(783,134,123,.93),(768,119,91,1)]):
        loop=[]
        for i in range(24):
            s,c=trig(i-6,24);ang=(i-6)*pi/12
            x,f,z=s*r,c*d,v
            if j in (3,4,5,6):x-=s**5*[8,8,6,1][j-3]
            weights=mix('chest','hips',w)
            if j==0:z-=6*abs(s)
            if j in (1,2,3,4) and abs(s)>=.86:
                side='R' if s>0 else 'L'
                t=(1-abs(c)*.65)*[.22,.29,.18,.065][j-1]
                weights={'arm'+side:t,'chest':1-t-w,'hips':w}
                if j==1:z-=11*(1-abs(c))
                if j==3:z+=10*(1-abs(c))
            if j>=5:
                roll=(1-exp(-(j-4)/2.))*(sin(8*ang-.38)*3.3-1.5*cos(5*ang))
                x+=s*roll;f+=c*roll
                z+=max(0,(j-7)/4)*(4*c*c-2+sin(ang*4+.4)*1.9)
            if j>=9 and c<-.98:f+=7
            if j==5:weights={"hips":.22,"chest":.73,"legR":.025,"legL":.025}
            if j>=6:
                lw=[.04,.20,.44,.51,.54,.555,.57,.68][j-6]*min(1,max(.12,.24+1.26*c))
                weights={'hips':w-lw,'chest':1-w,'legR':lw*min(1,max(0,.5+2*s)),'legL':lw*min(1,max(0,.5-2*s))}
            loop.append(vert(x,f,z,weights))
        rows.append(loop)
    # open the texture at one side under the sleeve
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(24):
            if 2<=j<4 and (i<2 or i>=22 or 10<=i<14):continue
            k=(i+1)%24
            face('coat',[a[i],a[k],b[k],b[i]],[(i/24,cv[j]/286),((i+1)/24,cv[j]/286),((i+1)/24,cv[j+1]/286),(i/24,cv[j+1]/286)])
    bridge=vert(0,0,785,{"hips":.58,"legL":.21,"legR":.21})
    for sign,side in ((1,'R'),(-1,'L')):
        sleeve(sign,side,hole([rotate(r[::sign],-1 if sign<0 else 12) for r in rows],-2,2,2,4))
        leg(sign,side,[rows[-1][(6+i*sign)%24] for i in range(13)]+[bridge])

# Arm local coordinates. q points to the outside of the hand, p is toward the thumb
def sleeve(sign,side,origin):
    def point(t,q,p,wt=1):
        angle=max(0,min(1,(t-70)/109))*(-.91)
        q,p=q*cos(angle)+p*sin(angle),p*cos(angle)-q*sin(angle)
        tilt=.934+max(0,min(1,(t-68)/95))*.047
        x=108+cos(tilt)*t+sin(tilt)*q
        z=545+sin(tilt)*t-cos(tilt)*q+min(t/140,1)*17
        wt=min(wt,.47+.53*min(1,max(0,(t-35)/70)))
        wt=min(wt,1-.09*exp(-((t-122)/53)**2)*min(1,max(0,(q+13)/44.)))
        lift=min(1,max(0,(t-26)/54))*min(1,max(0,(249-t)/102))
        sidecurve=lift*min(1,max(0,(q+45)/75))
        adjust=sidecurve*min(1,max(0,(45-p)/40))
        z+=21*sidecurve+9*lift+14*lift*exp(-((t-106)/42)**2)*max(0,min(1,(q+27)/46))*max(0,min(1,(61-p)/48))
        x-=6*adjust-4*lift*max(0,min(1,(-q+5)/40))
        wt-=.068*lift*min(1,max(0,(32-p)/35))*(.25+.75*min(1,max(0,(q+45)/69)))
        wt-=.055*exp(-((t-107)/25)**2-((p+17)/43)**2)*min(1,max(0,(q+16)/27))
        bulk=max(0,min(1,(-q+5)/38))*exp(-((t-107)/52)**2)
        wt=min(1,wt+.074*bulk)
        z+=13*bulk
        x+=3.2*bulk
        return vert(sign*x,.15*t+p+lift*7,z,mix('chest','arm'+side,wt))
    ar=[origin]
    for j,(t,r,wt) in enumerate([(37,43,.52),(65,44,.74),(87,43,.91),(99,44,.98),(109,44,1),(144,41,1),(153,42,1),(159,39,1),(158,32,1)]):
        row=[]
        for i in range(12):
            a=(2-i)*pi/6
            s,c=sin(a),cos(a)
            l=t
            if j==0:l-=25*c+min(0,c)*9
            if j==1:l-=11*c+min(0,c)*4
            if j==2:l-=6*s
            if j==3:l-=4*s
            if j==2:r1=r-6*max(0,s)**2+min(0,c)*9
            else:r1=r+min(0,c)*[20,14,10,7,6,2,2,1,1][j]
            row.append(point(l,r1*c,r1*s,wt))
        ar.append(row)
    for a,b,v,v2 in zip(ar,ar[1:],[0,42,72,100,116,131,177,189,201],[42,72,100,116,131,177,189,201,212]):
        connect('arm'+side,rotate(a,8),rotate(b,8),v/212,v2/212)
    palm=[ar[-1]]
    for t,r,f in [(165,26,28),(174,27,33),(188,24,36)]:
        palm.append([point(t,r*cos((2-i)*pi/6),f*sin((2-i)*pi/6)) for i in range(12)])
    # shared webbing across the four fingertips
    def base(i,s):
        return point(204-2*(i-1.5)**2,-1+s*14,(2-i)*17)
    palm.append([base(i,1) for i in range(5)]+[point(199,-1,-36)]+[base(i,-1) for i in reversed(range(5))]+[point(200,-1,36)])
    name='hand'+side
    grid(name,[rotate(p,9)+[p[9]] for p in palm],np.linspace(0,106/176,13),[0,.065,.18,.3,.46],[(1,3,1,3)])
    thumb=hole([rotate(p,9)+[p[9]] for p in palm],1,3,1,3)
    loops=[thumb]
    for j in range(3):
        r=[12,12,8][j]
        tmp=[]
        for i in range(8):
            a=(i-1)*pi/4
            tmp.append(point([180,189,196][j]-r*cos(a)*[1,.83,.72][j],[-5,-12,-18][j]+r*sin(a),[39,49,53][j]+r*cos(a)*[.16,.5,.69][j]))
        loops.append(tmp)
    def digit(loops,u0,u1,v0,v1,t):
        n=len(loops[0])
        for j,(a,b) in enumerate(zip(loops,loops[1:])):
            connect(name,a,b,(v0+(v1-v0)*j*.27)/100,(v0+(v1-v0)*(j+1)*.27)/100,np.linspace(u0/176,u1/176,n+1))
        a=loops[-1]
        for i in range(n):
            face(name,[a[i],a[(i+1)%n],t],[((u0+(u1-u0)*k/n)/176,v/100) for k,v in [(i,v0+(v1-v0)*.81),(i+1,v0+(v1-v0)*.81),(i+.5,v1)]])
    digit(loops,118,176,0,46,point(200,-21,57))
    middles=[palm[-1][-1]]+[base(i,0) for i in (1,2,3)]+[palm[-1][5]]
    for i in range(4):
        loops=[[palm[-1][i],palm[-1][i+1],middles[i+1],palm[-1][9-i],palm[-1][10-i],middles[i]]]
        p=(1.5-i)*17.6
        length=[233,237,234,226][i]
        for j in range(3):
            r=[8.3,8.2,6][j]
            loops.append([point([209,length-10,length-4][j]+(2 if j>0 else 0)*cos((k-.5)*pi/3),[-1,-4,-8][j]+r*1.28*cos((k-.5)*pi/3),p-r*sin((k-.5)*pi/3)) for k in range(6)])
        digit(loops,i*47,i*47+35,58,100,point(length,-10,p))
# Single trouser and boot surface per leg
lv=[0,16,39,60,74,83,94,104,112,124,143,160,170,178,186,194]
def leg(sign,side,origin):
    name='leg'+side
    rows=[rotate(origin,-1)]
    for j,(v,rx,ry,cf,wt) in enumerate([(786,53,60,0,.615),(804,51,56,0,.84),(832,49,52,1,.9),(847,47,49,1,.98),(853,51,53,1,1),(865,51,53,1,1),(870,48,49,1,1),(868,40,41,1,1),(876,48,57,5,1),(885,52,66,11,1),(897,54,72,14,1),(903,54,74,15,1),(909,55,75,15,1),(919,55,75,15,1),(924,51,71,15,1)]):
        ring=[]
        for i in range(14):
            s,c=trig(i-2.5,14)
            x=58+4*(j/14)+rx*s
            f=cf+ry*c
            z=v
            if j==0:
                z+=8*max(0,-s)
                x+=1*s
            if j in (2,3,4):z+=3*sin(2*pi*i/14+.67)+2*s*c
            if j in (5,6,7):z-=4*c*c*c
            if j>=8:
                x+=9*c+4*c*s
                if j<=10:z-=max(0,c)*[1,3,3][j-8]
            ring.append(vert(sign*x,f,z,mix('hips','leg'+side,wt+(.115*c if j==0 else .035*c if j==1 else 0))))
        rows.append(rotate(ring,-1))
    for a,b,v,v1 in zip(rows,rows[1:],lv,lv[1:]):connect(name,a,b,v/212,v1/212)
    ctr=vert(sign*62,15,924,'leg'+side)
    key='sole'+side
    charts[key]=(10 if sign>0 else 688,386,44,62)
    disk(key,[rotate(rows[-1],1)],[circle(14,.5,-2.5*pi/7)],ctr)
