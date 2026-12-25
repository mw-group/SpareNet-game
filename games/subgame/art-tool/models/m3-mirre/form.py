"""Control cages. All dimensions are in mm, with the second axis pointing forward."""
from math import *
import numpy as np
from collections import Counter,defaultdict

P=[]; W=[]; tris=[]; tex=[]; tags=[]; tiles={}
def vertex(p,w):
    P.append(np.array(p,dtype=float))
    W.append({w:1} if isinstance(w,str) else w)
    return len(P)-1
def tile(k,w,h):
    tiles[k]=(int(w),int(h))
    return k
def face(k,a):
    if len(a)==4:
        # Choose the shorter diagonal unless it would cross a deep concavity
        p,q,r,s=[P[t[0]] for t in a]
        if np.linalg.norm(p-r)>np.linalg.norm(q-s):a=a[1:]+a[:1]
        face(k,a[:3]);face(k,a[2:]+a[:1]);return
    tris.append([b[0] for b in a]);tex.append([b[1:] for b in a]);tags.append(k)
def seq(a):return np.linspace(0.,1.,len(a))
def ring(a,i,j):return [a[u%len(a)] for u in range(i,j+1)]
def join(k,a,b,v0,v1,loop=True,skip=(),ua=None,ub=None):
    if loop:a=a+a[:1];b=b+b[:1]
    ua=seq(a) if ua is None else ua;ub=seq(b) if ub is None else ub
    i=j=0
    while i+1<len(a) or j+1<len(b):
        p=(a[i],ua[i],v0);q=(b[j],ub[j],v1)
        x=ua[i+1] if i+1<len(a) else 9;y=ub[j+1] if j+1<len(b) else 9
        if i not in skip:
            t=[p]
            if x<=y+1e-5:t.append((a[i+1],x,v0))
            if y<=x+1e-5:t.append((b[j+1],y,v1))
            t.append(q)
            face(k,t)
        if x<=y+1e-5:i+=1
        if y<=x+1e-5:j+=1
def grid(k,rows,vals,holes=(),loop=True):
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        skip=[j%len(a) for lo,hi,left,right in holes if lo<=i<hi for j in range(left,right)]
        join(k,a,b,vals[i],vals[i+1],loop,skip)
def border(rows,i,j,l,r):
    def v(y,x):return rows[y][x%len(rows[y])]
    return ring(rows[i],l,r)+[v(t,r) for t in range(i+1,j)]+ring(rows[j],l,r)[::-1]+[v(t,l) for t in range(j-1,i,-1)]
def close(k,a,p,w,v,vtip):
    t=vertex(p,w)
    for j in range(len(a)):
        face(k,[(a[j],j/len(a),v),(a[(j+1)%len(a)],(j+1)/len(a),v),(t,(j+.5)/len(a),vtip)])
    return t
def mix(a,b,f):
    f=max(0,min(1,f));return {a:1-f,b:f}
def unit(p):return p/np.linalg.norm(p)
def outline(z,w,f,b,n,weight,crease=0,hem=0,cy=0):
    row=[]
    for i in range(n):
        t=2*pi*(i/n-.5)
        g=1+crease*(cos(9*t+.65)+.42*sin(6*t-.3))
        row.append(vertex([w*sin(t)*g,(f if cos(t)>0 else b)*cos(t)*g+cy,z+hem*(cos(6*t+.65)+.3*sin(3*t))],weight))
    return row

def dress():
    global neck
    # Pleat ridges continue over the turned-under edge.
    rings=[]
    for z,w,f,b,n,d,h,t in [
         (267,210,170,171,20,.058,7,'hips'),
         (279,215,175,176,20,.058,7,'hips'),(345,187,157,157,20,.048,5,'hips'),
         (466,132,116,105,20,.032,0,mix('hips','spine',.2)),
         (530,112,102,91,16,.022,0,mix('hips','spine',.7)),
         (602,107,98,86,16,.014,0,mix('spine','chest',.73)),
         (653,113,101,82,16,.006,0,'chest'),
         (710,132,94,78,16,0,0,'chest'),
         (753,143,78,68,16,0,0,'chest'),
         (771,66,59,55,12,0,0,mix('chest','neck',.18))]:
        row=outline(z,w,f,b,n,t,d,h)
        for v in row:
            x,y,Z=P[v];s=abs(x)/w
            if z==753:P[v][2]+=13-5*s
            if z==653:P[v][2]-=3*s
            if z in [653,710,753]:
                f=max(0,min(1,(abs(x)-81)/75))
                W[v]=mix('chest','arm'+('R' if x>0 else 'L'),f*(.27 if z==653 else .57))
            if z<466:
                f=(.13+.52*(1-abs(y)/190))*min(1,abs(x)/80)
                W[v]=mix('hips','leg'+('R' if x>0 else 'L'),f)
        rings.append(row)
    grid(tile('linen',648,352),rings,[.022,.042,.162,.38,.51,.66,.76,.86,.95,1],[(6,8,2,6),(6,8,10,14)])
    neck=[rings[-1]]
    for z,r,d,w in [(790,45,45,'neck'),(816,45,45,mix('neck','head',.48)),(839,53,53,'head')]:
        neck.append(outline(z,r,d,d,12,w,cy=(z-780)*.16))
    grid(tile('collar',158,57),neck,[0,.33,.64,1])
    # Skirt lining is a single concave return into the seat and the two leg openings.
    inside=outline(327,128,95,95,16,'hips')
    join(tile('lining',175,45),rings[0],inside,0,1)
    crotch=vertex([0,0,321],'hips')
    for s in [1,-1]:
        path=ring(inside,0,8)+[crotch] if s==-1 else ring(inside,8,16)+[crotch]
        if s==-1:path=path[::-1];path=path[1:]+path[:1]
        # For both sides path goes from front via outer thigh to back.
        leg(path,s)
        hole=border(rings,6,8,*((10,14) if s==1 else (2,6)))
        if s==-1:hole=hole[4::-1]+hole[:4:-1]
        arm(hole,s)
def leg(path,s):
    side='R' if s>0 else 'L'
    A,B,C=['leg'+side,'shin'+side,'foot'+side]
    k=tile('leg'+side,176,221)
    rows=[path]
    for z,x,y,rx,ry,w in [(292,72,6,55,58,mix(A,B,.19)),(255,75,10,51,55,mix(A,B,.56)),(183,86,-6,53,59,B),(105,92,-4,39,42,mix(B,C,.07)),(80,88,1,41,47,mix(B,C,.29))]:
        row=[]
        for i in range(10):
            a=(i-1.5)/10*2*pi
            row.append(vertex([s*(x+rx*sin(a)),y+ry*cos(a),z+max(0,-cos(a))*3],w))
        rows.append(row)
    grid(k,rows,[0,.115,.285,.66,.87,1])
    foot=tile('foot'+side,188,103)
    base=rows[-1];base=base[:]
    # Plantar contour, with a projecting hallux, an instep and a narrow heel.
    rows=[base]
    shape=[(-51,72),(-53,111),(-44,146),(-23,158),(6,153),(30,140),(50,124),(57,92),(49,48),(42,4),(34,-34),(10,-51),(-19,-45),(-38,-15),(-35,27)]
    for h,f,w in [(58,.57,.69),(22,1.,.97),(2,.946,1)]:
        row=[]
        for i,(u,v) in enumerate(shape):
            U=u*(.77+.23*f); V=v*(f if v>0 else 1)
            a=.29
            X=93+U*cos(a)+V*sin(a)
            Y=V*cos(a)-U*sin(a)
            Z=h+(.13*u if u<0 else -.14*u)*max(0,v/140) if h>=40 else h
            if h==58:Z-=max(0,v/150)*9
            if h==22:Z-=max(0,v/150)*(.08*u)
            if h==2:Z=0 if i<8 or 10<=i<=13 else 5
            row.append(vertex([s*X,Y,Z],mix(B,C,w)))
        rows.append(row)
    grid(foot,rows,[0,.28,.72,1])
    base=rows[-1];k=tile('sole'+side,53,82)
    for i in range(1,len(base)-1):
        def uv(j):
            x,y=shape[j];return (base[j],(x+54)/113,(y+52)/212)
        face(k,[uv(0),uv(i),uv(i+1)])
def arm(hole,s):
    side='R' if s==1 else 'L'
    A,B,C=['arm'+side,'fore'+side,'hand'+side]
    k=tile('sleeve'+side,209,165)
    # Start at bottom-front of armhole, rotate through back, top and front.
    rows=[hole]
    for x,y,z,r,d,w in [(167,0,710,58,62,mix('chest',A,.60)),(199,0,667,50,54,mix(A,B,.06)),(216,0,642,48,51,mix(A,B,.22)),(222,0,636,56,57,mix(A,B,.30)),(240,1,613,57,59,mix(A,B,.47)),(248,2,602,50,50,mix(A,B,.57)),(245,2,600,39,40,mix(A,B,.59))]:
        row=[]
        for i in range(8):
            a=(i/8-.17)*2*pi
            row.append(vertex([s*(x-.789*r*cos(a)),y-d*sin(a),z-.614*r*cos(a)],w))
        rows.append(row)
    grid(k,rows,[0,.21,.47,.57,.64,.78,.87,1])
    # Forearm
    rows=[rows[-1]]
    for x,y,z,r,d,f in [(265,6,576,42,43,.86),(294,10,535,34,36,1),(322,13,498,29,32,1.31)]:
        row=[]
        for i in range(8):
            a=(i/8-.17)*2*pi
            row.append(vertex([s*(x-.79*r*cos(a)),y-d*sin(a),z-.61*r*cos(a)],mix(A,B,f) if f<=1 else mix(B,C,f-1)))
        rows.append(row)
    grid(tile('fore'+side,122,84),rows,[0,.25,.66,1])
    hand(rows[-1],s,C)
def hand(wrist,s,C):
    side='R' if s==1 else 'L'
    # A broad cupped palm. Fan fingers from common webs, thumb on the radial edge.
    def p(t,r,d):
        z=499-.852*t+.524*r
        return vertex([s*(322+.524*t+.852*r),13+.075*t+d,z],C)
    palm=[wrist]
    for t,r,d in [(19,38,31),(45,47,28),(67,45,21)]:
        row=[]
        for i in range(10):
            a=2*pi*(i-1.5)/10
            row.append(p(t-6*sin(a),-r*cos(a),-d*sin(a)))
        palm.append(row)
    grid(tile('palm'+side,115,73),palm,[0,.3,.67,1],[(1,2,-1,2)])
    root=border(palm,1,2,-1,2)
    thumb=[]
    for t,r,d,rad in [(38,-59,24,15),(66,-66,31,15),(79,-67,29,11)]:
        row=[]
        for i in range(5):
            a=2*pi*(i-1.1)/5
            row.append(p(t-.65*rad*cos(a),r-.75*rad*cos(a),d-rad*sin(a)))
        thumb.append(row)
    k=tile('thumb'+side,55,48)
    grid(k,[root]+thumb,[0,.38,.68,.89]);close(k,thumb[-1],P[p(87,-64,26)],C,.89,1)
    base=palm[-1]
    # shape the two rows of knuckles
    for i in range(5):
        r=-44+22*i
        for j,sign in [(2+i,-1),((1-i)%10,1)]:
            P[base[j]]=P[p(67-.16*r,r,sign*(14+4*cos(r/33)))]
    for i in range(4):
        start=[base[i+2],base[i+3],base[(-i)%10],base[1-i]]
        r=-33+i*22;length=[48,54,51,42][i];t=67-.16*r
        k=tile('digit'+side+str(i),38,44)
        rows=[start]
        for j,f in enumerate([.54,.86]):
            R=r*(1+.30*f);T=t+length*f;D=f*f*11
            h=[10.1,8.7][j]*(.86 if i==3 else 1)
            rows.append([p(T-sign2*h*.48,R+sign*h,D+sign2*h) for sign,sign2 in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        grid(k,rows,[0,.52,.84]);close(k,rows[-1],P[p(t+length,r*1.3,14)],C,.84,1)
def finish():
    from collections import Counter
    used=sorted({v for t in tris for v in t})
    idx={v:i for i,v in enumerate(used)}
    e=Counter(tuple(sorted((a,b))) for t in tris for a,b in zip(t,t[1:]+t[:1]))
    print('counts',len(tris),len(used),Counter(e.values()),Counter(tags),'atlas',sum((w+10)*(h+10) for w,h in tiles.values()))
    for (a,b),n in e.items():
        if n!=2: print('boundary',a,b,n,P[a],P[b])
    return np.array(P)[used]*[.001,-.001,.001],np.array([[idx[v] for v in t] for t in tris]),[W[v] for v in used]

def head():
    # z, forward profile at bridge, nose wings, sockets, cheeks, temples
    X=[0,13,26,43,63,84,101,113,121]
    profiles=[
    (801,[117,115,111,103,90,77,66,53,41],.62),
    (817,[147,146,143,139,125,108,91,69,43],.78),
    (839,[153,152,151,148,138,124,104,75,43],.90),
    (859,[150,150,149,146,140,128,110,80,43],.96),
    (877,[159,158,154,149,144,132,111,81,43],.99),
    (894,[151,150,146,144,141,131,113,83,43],1.),
    (902,[163,160,150,145,139,127,110,82,43],1.),
    (914,[176,171,151,143,139,124,105,78,43],1.),
    (924,[170,165,146,143,142,125,103,76,43],1.),
    (943,[150,145,145,152,148,128,102,74,43],1.),
    (966,[146,143,143,145,140,124,102,76,43],1.01),
    (987,[150,150,149,148,143,127,107,84,43],1.04),
    (1008,[149,149,149,146,139,126,108,89,43],1.075)]
    rows=[]
    for i,(z,depth,m) in enumerate(profiles):
        row=[]
        for j in range(-8,9):
            n=abs(j);s=1 if j>0 else -1
            x=X[n]*m
            if n<5 and i>1:x=X[n]
            if i==0:Z=z+31*(n/8)**1.6
            elif i==1:Z=z+25*(n/8)**1.9
            elif i==2:Z=z+14*(n/8)**2.1
            elif i==3:Z=z+7*(n/8)**3
            elif i==5:Z=z+2*(n/8)**2
            elif i>=10 and n==8:Z=z-[9,16,25][i-10]
            elif i==12:Z=z-13*(n/8)**5+10*exp(-((j-3)/2.2)**2)
            else:Z=z
            row.append(vertex([x*s,depth[n],Z],'head'))
        rows.append(row)
    # nonuniform u spacing gives more paint to the foreshortened side of the cheek.
    k=tile('portrait',372,311)
    for i in range(12):
        join(k,rows[i],rows[i+1],*[v/264 for v in (profiles[i][0]-801,profiles[i+1][0]-801)],loop=False)
    fringe(rows)
    join(k,rows[12],rows[13],207/264,1,False)
    a=neck[-1]
    join(tile('jaw',125,40),a[3:10],rows[0],0,1,False)
    # side & back of the cranium. Avoid carrying all the nose loops around the head.
    back=[]
    inds=[0,2,5,8,11,15,16,17]
    levels=[(88,-87,820),(126,-124,844),(144,-145,880),(151,-159,923),
            (184,-172,952),(196,-184,988),(193,-180,1032),(179,-164,1077)]
    for i,(x,f,z) in enumerate(levels):
        row=[rows[inds[i]][-1]]
        for l in range(1,14):
            t=pi*(l-1)/12
            if i<=3:
                g=1+.038*sin(8*t+i*.87)+.032*cos(11*t-i*.78)
                pos=[((112 if i==1 else 119) if (i in (1,3) and l in (1,13)) else x*g)*cos(t),(f*sin(t)+4*cos(2*t))*g,z+(5*sin(7*t+i) if i<=2 else 0)]
                if i==3 and l in (1,13):pos[0]=146*cos(t)
            else:
                # Widen behind the ear, then roll gently over to the back part.
                g=1+.012*sin(5*t-.26*i)
                pos=[x*g*cos(t),f*g*sin(t)-5*cos(t)**2+6*exp(-((l-7)/.56)**2),z+3*sin(4*t+.32*i)]
                if i==4 and l in (1,13):pos[1]=11
            row.append(vertex(pos,'head'))
        row.append(rows[inds[i]][0])
        back.append(row)
    # Bridge the denser cheek loops to the roots of the ears
    k=tile('nape',397,183)
    holes=[(1,3,0,2),(1,3,12,14),(1,3,2,4),(1,3,10,12)]
    for i in range(len(back)-1):
        lo=inds[i];hi=inds[i+1]
        join(k,back[i],back[i+1],i/7,(i+1)/7,False,[j for ll,hh,aa,bb in holes if ll<=i<hh for j in range(aa,bb)])
        for sign,j in [(1,0),(-1,14)]:
            if i in (1,2):continue
            # split the boundary triangle to share all intermediate vertices
            for l in range(len(tris)-1,-1,-1):
                ids=tris[l]
                if back[i][j] in ids and back[i+1][j] in ids:break
            ids=tris.pop(l);uv=tex.pop(l);tags.pop(l)
            p=ids.index(back[i][j]);q=ids.index(back[i+1][j])
            for b in range(lo,hi):
                def fill(t):return (rows[t][-1 if sign==1 else 0],j/14,(i+(t-lo)/(hi-lo))/7)
                face(k,[fill(b),fill(b+1),(ids[3-p-q],*uv[3-p-q])])
    join(tile('under',121,45),ring(a,9,15),back[0],0,1,False)
    for s in (1,-1):
        rr=back if s==1 else [a[::-1] for a in back]
        edge=border(rr,1,3,0,2)
        edge=edge[:7]+[rows[i][-1 if s==1 else 0] for i in range(7,2,-1)]
        ear(edge,s)
        braid(border(rr,1,3,2,4),s)
    dome(rows[-1],back[-1])
    return rows,back

def fringe(rows):
    # A continuous rolled edge, first against the forehead, then turning
    # under the four locks. Left and right are offset in length and sweep.
    sections=[
      [(10,146,1072),(30,144,1057),(50,143,1047),(71,137,1042),(90,128,1037),(105,112,1031),(117,101,1012),(131,82,992),(146,46,981)],
      [(12,159,1069),(32,159,1048),(54,158,1041),(76,153,1030),(98,140,1024),(116,125,1024),(132,118,998),(151,84,969),(169,51,978)],
      [(13,170,1089),(36,179,1067),(60,173,1053),(83,164,1042),(103,153,1034),(123,137,1031),(145,121,1002),(167,88,980),(183,50,990)],
      [(10,154,1118),(30,172,1100),(54,173,1086),(80,162,1070),(103,149,1063),(125,123,1056),(151,114,1043),(173,83,1027),(188,41,1027)],
      [(4,127,1134),(25,135,1131),(47,140,1119),(74,138,1107),(99,129,1098),(122,114,1091),(145,96,1084),(162,70,1077),(172,39,1079)]]
    us=[]
    for i,half in enumerate(sections):
        row=[]
        uv=[]
        for col in range(-8,9):
            j=col
            x,f,z=half[abs(j)]
            if j<0:
                j=-j
                x=-x+([13,11,8,5,4][i]*(1-j/8))
                fall=[0,26,36,28,18,10,10,3,1][j]
                z-=fall*[.60,1,.97,.63,.19][i]
                f+=[1,2,5,8,8,5,2,1,2][j]*[.2,.85,1,.95,.3][i]
                if j==2:f+=[0,0,-4,1,0][i]
            add=[]
            # A second bend on the lip of each shorter lock, a softer
            # tangent where the dominant pair tucks under.
            if i in (1,2):
                for at,pts in [(4,[(108,133,1023),(115,145,1033)]),
                               (6,[(140,104,978),(157,105,988)])]:
                    sign=1 if col>=0 else -1
                    if col==at or col==-at-1:
                        a,b,c=pts[i-1]
                        if sign<0:
                            a-=4
                            b+=4
                            c-=15 if at==4 else 6
                        add.append((col+.5,(sign*a,b,c)))
            for index,pos in [(col,(x,f,z))]+add:
                row.append(vertex(pos,'head'))
                uv.append((index+8)/16)
        rows.append(row)
        us.append(uv)
    k=tile('fringe',294,133)
    vals=[0,.14,.33,.68,1]
    for i in range(4):
        join(k,rows[13+i],rows[14+i],vals[i],vals[i+1],False,ua=us[i],ub=us[i+1])

def dome(front,rear):
    # Start at the front part and travel round via the ear. Use the actual
    # polar angles for stitching rings so diagonal edges follow the dome.
    k=tile('crown',238,218)
    edge=front[8:-1]+rear[:-1]+front[:8]
    start=len(tris)
    for i,(total,lat) in enumerate([(28,43),(24,56),(18,70),(10,83)]):
        row=[]
        for j in range(total):
            a=2*pi*j/total
            b=radians(lat+[12,8,4,1][i]*max(0,cos(a))**3)
            x=201*cos(b)*sin(a)
            f=-7+(188 if cos(a)>0 else 181)*cos(b)*cos(a)
            z=991+201*sin(b)
            part=exp(-(x/14)**2)
            z-=5*part
            f-=5*cos(b)*cos(a)*part
            row.append(vertex((x,f,z),'head'))
        def arcs(loop):
            q=np.unwrap([atan2(P[j][0]/196,(P[j][1]+7)/181) for j in loop])
            return np.r_[q-q[0],2*pi]/(2*pi)
        join(k,edge,row,0,1,ua=arcs(edge),ub=arcs(row))
        edge=row
    close(k,edge,[0,-7,1185],'head',0,1)
    for t in range(start,len(tris)):
        tex[t]=[(.5+P[j][0]/364,.51+P[j][1]/340) for j in tris[t]]

def ear(edge,s):
    k=tile('ear'+str(s),113,78)
    # base path bottom front -> bottom back -> top back -> top front
    # ear bowl faces anterolaterally, with a round overhanging helix.
    rings=[edge]
    for d,r in [(0,1),(13,.81)]:
        row=[]
        for j in range(10):
            t=2*pi*(j-1.5)/10
            u=35*sin(t)*r
            z=887-41*cos(t)*r
            row.append(vertex([s*(147+.60*u+.8*d+(z-880)*.06),22-.80*u+.60*d,z],'head'))
        rings.append(row)
    grid(k,rings,[0,.34,.57])
    close(k,rings[-1],[s*148,23,885],'head',.57,1)

def braid(edge,s):
    k=tile('plait'+str(s),245,104)
    # plump chevrons alternating across a shallow upward curve
    rows=[edge]
    for i,(x,f,z,r) in enumerate([(161,-70,874,42),(184,-75,871,36),(206,-81,875,41),(227,-89,882,32),(248,-94,892,33),(266,-101,896,22),(283,-107,897,20),(310,-109,895,30),(331,-112,878,21)]):
        row=[]
        for j in range(7):
            t=2*pi*(j-.86)/7
            q=r*(1+.1*sin(2*t+i*2.4))
            row.append(vertex([s*(x+sin(t)*4),f-q*sin(t),z-q*cos(t)],'head'))
        rows.append(row)
    grid(k,rows,[0,.14,.245,.36,.46,.57,.655,.735,.835,.925])
    close(k,rows[-1],[349*s,-108,849],'head',.925,1)
    bows(rows,s)

def pack():
    # Oval stave basket with the outside turning into a rope-wound lip.
    rows=[]
    k=tile('wicker',446,165)
    for z,x,y,d in [(442,136,-242,85),(515,181,-239,121),(671,207,-233,132),(688,220,-233,145),(712,216,-233,142),(717,201,-233,127)]:
        row=[]
        for i in range(20):
            a=(i-5)/20*2*pi
            def squircle(t):return copysign(abs(t)**.79,t)
            row.append(vertex([x*squircle(sin(a)),y+d*squircle(cos(a)),z+5*sin(3*a)-6*cos(a)],'chest'))
        rows.append(row)
    grid(k,rows,[0,.315,.797,.857,.939,1])
    for s in [-1,1]:
        i=5+s
        root=excavate({r[j] for r in rows[3:6] for j in range(i-1,i+2)})
        r=sorted(root,key=lambda j:atan2(P[j][2]-703,P[j][0]-78*s))
        # go along the underside then turn over the smooth saddle leather
        arch=[]
        for ff,zz,w in [(-96,724,19),(-72,737,18)]:
            arch.append([vertex([s*76+u,ff-d*.53+s*u*.23,zz+d],'chest') for u,d in [(-w,-7),(w,-7),(w,7),(-w,7)]])
        k=tile('arch'+str(s),62,49)
        grid(k,[r]+arch,[0,.57,.94])
        close(k,arch[-1],[76*s,-58.52,740],'chest',.94,1)
    k=tile('base',97,55)
    center=vertex([0,-242,441],'chest')
    for i in range(20):
        face(k,[(center,.5,.5)]+[(rows[0][j%20],.5+.48*sin(j*pi/10),.5+.48*cos(j*pi/10)) for j in [i,i+1]])
    # Merge the four bottle bases into the shaded floor at the mouth.
    top=rows[-1]
    mid=[top[0]]+[vertex([x,-233,691],'chest') for x in [-101,0,101]]+[top[10]]
    for i in range(4):
        first=1+2*i
        path=[mid[i]]+ring(top,first,first+2)+[mid[i+1]]+ring(top,20-first-2,20-first)
        # path from left to front to right around to back
        x=[-149,-49,49,149][i]
        y=[-213,-255,-209,-245][i]
        height=[832,817,811,839][i]
        lean=[-.535,-.185,.128,.558][i]
        k=tile('glass'+str(i),130,110)
        rows=[path]
        for f,r in [(0,38),(.35,43),(.59,22),(.76,23),(.85,28),(.97,17)]:
            z=722+f*(height-722)
            row=[]
            for j in range(7):
                a=j*pi*2/7
                u=-r*cos(a);v=r*sin(a)
                row.append(vertex([x+(z-722)*lean+u,y+v-(.04 if i in [0,1,3] else .12)*(z-686),z-u*lean*min(1,2.8*f)],'chest'))
            rows.append(row)
        grid(k,rows,[0,.15,.45,.59,.75,.81,.94])
        close(k,rows[-1],[x+(height-722)*lean,y-(.04 if i in [0,1,3] else .12)*(height-686),height],'chest',.94,1)

def excavate(region):
    e=Counter()
    for i in reversed(range(len(tris))):
        if set(tris[i])<=region:
            t=tris.pop(i);tex.pop(i);tags.pop(i)
            for a,b in zip(t,t[1:]+t[:1]):e[tuple(sorted((a,b)))]+=1
    pairs=[list(k) for k,v in e.items() if v==1]
    path=pairs.pop()
    while pairs:
        i=next(j for j,p in enumerate(pairs) if path[-1] in p)
        a,b=pairs.pop(i);path.append(a if path[-1]==b else b)
    assert path[0]==path[-1]
    return path[:-1]
def ribbon(k,root,points,n=5,wh=(60,65)):
    # Transport cross sections from the saddle where the bow wraps the braid.
    tile(k,*wh)
    p=np.array([P[i] for i in root])
    center=p.mean(0)
    t=unit(np.sum(np.cross(p-center,np.roll(p-center,-1,axis=0)),axis=0))
    ax=unit(p[0]-center)
    curves=[center]+[np.array(c[:3],float) for c in points]
    if t@(curves[1]-center)<0:t=-t;root=root[:1]+root[:0:-1]
    # Rotate the starting frame to share twist evenly
    theta=np.arange(len(root))*2*pi/len(root)
    re=(np.cos(theta)[:,None]*(np.array([P[a] for a in root])-center)).sum(0)
    im=(np.sin(theta)[:,None]*(np.array([P[a] for a in root])-center)).sum(0)
    ax=unit(re+np.cross(im,t)-t*(re@t))
    prev=root
    for i,c in enumerate(points[:-1]):
        a,b,cc=curves[i:i+3];u=unit(unit(cc-b)+unit(b-a))
        if i==0:u=unit(.72*t+.28*u)
        ax=ax-(ax@u)/(1+u@t)*(t+u)
        ax=unit(ax-u*(ax@u))
        other=np.cross(u,ax)
        row=[]
        for j in range(n):
            w=2*pi*j/n
            r=c[3]
            off=r*(cos(w)*ax+sin(w)*other)
            off[1]*=.47
            row.append(vertex(b+off,'head'))
        join(k,prev,row,i/len(points),(i+1)/len(points))
        prev=row;t=u
    close(k,row,curves[-1],'head',(len(points)-1)/len(points),1)
def bows(rows,s):
    for up,i in [(1,3),(-1,6)]:
        root=excavate({row[j%7] for row in rows[6:8] for j in [i,i+1,i+2]})
        if up==1:points=[(271*s,-110,935,13),(300*s,-94,944,19),(332*s,-94,932)]
        else:points=[(274*s,-83,874,14),(284*s,-79,836,21),(277*s,-84,799)]
        ribbon('bow'+str(s)+'_'+str(up),root,points)

def finish_sculpt():
    neighbors=defaultdict(set);kinds=defaultdict(set)
    for t,k in zip(tris,tags):
        for a in t:
            kinds[a].add(k)
            neighbors[a].update(set(t)-{a})
    def relax(factor):
        v=np.array(P)
        for i,n in neighbors.items():
            x,y,z=v[i];q=v[list(n)]
            a=max(factor(k,x,y,z) for k in kinds[i])
            if a:
                d=np.linalg.norm(q-v[i],axis=1)
                P[i]+=a*(np.average(q,axis=0,weights=d**(-.64))-v[i])
    # soften the shoulder cap and wrist, rounding the silhouette at the deltoid
    def amount(k,x,y,z):
        if k.startswith('sleeve') and z>690:return .55
        if k.startswith('sleeve') and z>665:return .27
        if k.startswith('palm'):return .18
        if k in ('fringe','crown'):return .06
        if k=='nape':return .28 if z<930 else .12
        if k.startswith('plait') and abs(x)<205:return .18
        if k.startswith('ear'):return .12
        if k=='portrait' and (z>989 or abs(x)>106):return .27
        if k=='jaw':return .16
        if k.startswith('digit'):return 0
        if k.startswith('leg') and z<255:return .092
        return 0
    relax(amount);relax(amount)
    for i in neighbors:
        x,y,z=P[i]
        if any(k.startswith('sleeve') for k in kinds[i]) and z>705 and abs(x)>128:
            P[i][2]+=7
        if 838<z<949 and abs(x)>115 and 0<y<55 and any(k.startswith('ear') for k in kinds[i]):
            P[i][1]+=3
    # Preserve the old height at the two soft ridges either side of the part.
    top=max(P[i][2] for i in neighbors)
    for i in neighbors:
        if P[i][2]>1125:P[i][2]=1125+(P[i][2]-1125)*65/(top-1125)
    for i in neighbors:
        x,y,z=P[i]
        s=copysign(1,x)
        if any(k.startswith(('plait','bow')) for k in kinds[i]):
            h=min(1,max(0,(abs(x)-142)/155))
            P[i][2]+=(25+4*s)*sin(2*h)+9*h
            P[i][1]+=7*sin(2*h)
        if any(k.startswith('bow') for k in kinds[i]) and z>930:
            P[i][2]+=6
            P[i][0]+=s*(z-930)*.3
        if any(k.startswith('leg') for k in kinds[i]):
            if 150<z<205:
                P[i][1]=.94*y+4
                P[i][0]=s*(83+(abs(x)-86)*1.008)
            if 240<z<275:
                P[i][1]-=3
                P[i][0]+=s*1.5
        if any(k.startswith(('digit','thumb','palm','fore')) for k in kinds[i]):
            # Roll the wrist in slightly, curling the tips towards the palm.
            X=abs(x)
            t=(X-322)*.524+(499-z)*.852
            r=(X-322)*.852+(z-499)*.524
            f=max(0,min(1,(t+40)/80))
            a=f*.35
            off=(cos(a)-1)*r+sin(a)*(y-16)
            P[i][1]=16+(y-16)*cos(a)-r*sin(a)
            P[i][0]+=s*(off*.852-10*(f**2))
            P[i][2]+=off*.524
        # Round the chin and the arc between temple and ear.
        if ('portrait' in kinds[i] or 'jaw' in kinds[i]) and z<837:
            if z<814 and y>97:
                P[i][2]+=3
                P[i][1]+=2
            if z<822 and y>130:P[i][1]-=2
        if 'portrait' in kinds[i] and abs(x)<17 and 899<z<925:
            P[i][1]-=1.56
    # Even out very short edges, keeping the floor and crown fixed.
    E=np.array([(i,j) for i,n in neighbors.items() for j in n if i<j])
    a,b=E.T
    v=np.array(P)
    for step in range(16):
        delta=v[a]-v[b]
        length=np.linalg.norm(delta,axis=1)
        push=.5*delta*np.maximum(0,10.3/length-1)[:,None]
        np.add.at(v,a,push);np.add.at(v,b,-push)
        v[:,2]=np.clip(v[:,2],0,1190)
    for i in neighbors:P[i]=v[i]
    # Diffuse shoulder weights across several rows of the cap.
    for _ in range(3):
        old=W[:]
        for i in neighbors:
            x,y,z=P[i]
            if not (618<z<779 and 61<abs(x)<228 and y>-90):continue
            if not any(k=='linen' or k.startswith('sleeve') for k in kinds[i]):continue
            mixin=defaultdict(float)
            for j in neighbors[i]:
                d=np.linalg.norm(P[j]-P[i])
                for k,w in old[j].items():mixin[k]+=w/d
            total=sum(mixin.values())
            W[i]={k:old[i].get(k,0)*.52+.48*mixin[k]/total for k in set(old[i])|set(mixin)}
    # The anchors rest on the back yoke, which should move with the pack.
    for i in neighbors:
        x,y,z=P[i]
        if 'linen' in kinds[i] and y<-30 and 675<z<768:
            a=exp(-((abs(x)-75)/45)**4-((z-736)/74)**6)
            weights={k:w*(1-a) for k,w in W[i].items()}
            weights['chest']=weights.get('chest',0)+a
            W[i]=weights
