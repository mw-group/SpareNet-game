"""Pattern, relief and UVs, in metres. Each landmark has independent front and back brush coordinates.
Y in the drawings and atlas runs down. X is positive towards the wearer's left."""
import numpy as np
from math import pi,sin,cos,radians
from collections import defaultdict,Counter
def mix(a,b,x): return a+(b-a)*x
def sat(x): return min(1.,max(0.,x))
def sm(x):
    t=sat(x)
    return t*t*(3-2*t)
def lerp(x,keys): return np.interp(x,*zip(*keys))
def uv(panel,u,v):return [5+230*panel+u,v]
def paired(a):
    return zip(a,a[1:]+a[:1])
def area(p):
    a,b,c=p
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def blend(*weights):
    w=defaultdict(float)
    for a,t in weights:
        if isinstance(a,str):w[a]+=t
        else:
            for n,r in a.items():w[n]+=r*t
    return {n:r for n,r in w.items() if r>1e-7}
def bw(a,b,t):return blend((a,1-t),(b,t))
def trunk(z):
    return bw('chest','belly',sm((1.94-z)/.4)) if z>=1.52 else bw('belly','thigh',sm((1.56-z)/.45)) if z>1.06 else bw('thigh','low',sm((1.075-z)/.42))
class Pattern:
    def __init__(self):
        self.P=[];self.W=[];self.T=[];self.A=[];self.mark=[]
        self.faces=[];self.rim={};self.runs=[]
    def put(self,p,w):
        i=len(self.P);self.P.append(np.array(p));self.W.append(w)
        return i
    def point(self,x,y,f,b,u,v,w,tag,depth,thick):
        # paired vertices share a single cloth deformation field
        thick=max(20.,thick)
        depth=min(24.96-thick/2,max(thick/2-24.96,depth))
        i=self.put((x,(depth-thick*.5)*.001,y),w)
        self.put((x,(depth+thick*.5)*.001,y),w)
        self.T.extend((uv(0,u,v),uv(1,u,v)))
        self.A.extend((f,b));self.mark.extend([tag]*2)
        return i
    def face(self,idx,t,typ,a=None):
        if len(idx)==4:
            # Keep the diagonal within the polygon. Avoid skinny triangles around changes in section.
            options=[[(0,1,2),(0,2,3)],[(0,1,3),(1,2,3)]]
            def quality(opt):
                d=[area([t[i] for i in q]) for q in opt]
                if d[0]*d[1]<=0:return -1
                if typ in ('front','back'):
                    q=[area([[self.P[idx[i]][0],self.P[idx[i]][2]] for i in r]) for r in opt]
                    if q[0]*q[1]<=0:return -1
                return min(abs(z) for z in d)/np.linalg.norm(self.P[idx[opt[0][0]]]-self.P[idx[opt[1][1]]])
            for order in max(options,key=quality):
                self.face([idx[j] for j in order],[t[j] for j in order],typ,None if a is None else [a[j] for j in order])
            return
        self.faces.append((idx,np.array(t,float),typ,a))
    def band(self,above,below):
        assert len(above)==len(below)
        for a,b,c,d in zip(above,above[1:],below,below[1:]):
            for p in range(2):
                ids=[a+p,c+p,d+p,b+p]
                if p:ids.reverse()
                self.face(ids,[self.T[i] for i in ids],['front','back'][p])
    def paint_edge(self,ids,style):
        for a,b in zip(ids,ids[1:]):self.rim[tuple(sorted((a,b)))]=style
    def stitch(self):
        # trace the oriented boundary of the front and bevel it into the reverse
        E={}
        for ids,t,kind,_ in self.faces:
            if kind=='front':
                for a,b in paired(ids):
                    if (b,a) in E:del E[b,a]
                    else:E[a,b]=True
        trail={a:b for a,b in E};assert len(E)==len(trail)
        a=start=self.breaks[0]
        for j in range(3):
            path=[a]
            while True:
                a=trail.pop(a);path.append(a)
                if a in self.breaks:break
            lengths=np.cumsum([0]+[np.linalg.norm(self.P[b]-self.P[c]) for b,c in zip(path,path[1:])])
            self.runs.append((path,lengths))
            for i,(a,b) in enumerate(zip(path,path[1:])):
                x=465+j*17
                y,z=5+502*lengths[i:i+2]/lengths[-1]
                self.face([b,a,a+1,b+1],[(x,z),(x,y),(x+8,y),(x+8,z)],'edge',[(1,0),(0,0),(0,1),(1,1)])
            a=path[-1]
        assert not trail
        print('edge strips',[(len(p),round(float(s[-1]),3)) for p,s in self.runs])

def make():
    M=Pattern()
    # Drawn from the two sides of concept-v2. The shoulder line is stretched between
    # the pin jaws, with the little catenary continued into the base of the neck.
    Y=[]
    for j,(xs,zs,source_f,source_b,vs) in enumerate([
        ([-228,-165,-114,-53,-28,0,28,53,111,172,234],
         [2297,2304,2292,2282,2279,2278,2279,2282,2292,2304,2299],
         [210,234,270,308,320,335,350,362,397,437,460],
         [1237,1216,1181,1139,1126,1113,1099,1088,1056,1011,989],
         [45,51,67,91,91,91,91,91,67,51,45]),
        ([-232,-155,-118,-73,-37,0,37,73,118,159,238],
         [2210,2227,2202,2194,2191,2187,2191,2194,2202,2227,2210],
         [208,242,269,303,319,335,351,367,399,435,464],
         [1237,1204,1181,1146,1129,1113,1097,1080,1051,1016,989],
         [74,74,88,104,104,104,104,104,88,74,74]),
        ([-248,-201,-145,-91,-41,-2,38,87,148,206,243],
         [2074,2070,2061,2054,2051,2049,2050,2054,2060,2069,2070],
         [204,229,249,284,316,335,354,383,417,441,468],
         [1241,1219,1198,1160,1133,1113,1093,1050,1026,1006,983],
         [105,106,112,118,120,120,120,118,112,106,105]),
        ([-254,-210,-166,-112,-50,-5,54,106,161,205,249],
         [1969,1966,1978,1966,1963,1962,1965,1967,1982,1966,1968],
         [198,216,236,266,302,335,363,395,434,453,470],
         [1245,1230,1213,1180,1145,1113,1078,1046,1013,994,979],
         [132,132,132,132,132,132,132,132,132,132,132])]):
        row=[]
        for i,(x,z,xf,xb,v) in enumerate(zip(xs,zs,source_f,source_b,vs)):
            n=min(i,10-i)
            k='R' if i<5 else 'L'
            U=[[0,24,43,74,92,110,128,146,177,196,220],
               [1,25,47,71,91,110,129,149,173,195,219],
               [1,25,47,71,90,110,130,149,173,195,219],
               [1,23,45,69,90,110,130,151,175,197,219]][j][i]
            X=x*.001;z*=.001
            # Keep enough undistorted cloth around the pin, even during the sail test.
            if j==0 and n<=2:
                w={'peg'+k:1.}
            elif n<4:
                q=[[0,0,0,0],[.055,.04,.07,.02],[.46,.37,.25,.08],[.99,.95,.53,.08]][j][n]
                w=bw(trunk(z),'arm'+k,q)
                if j==1 and n<3:w=bw(w,'peg'+k,1. if n==1 else .98)
            else:w=trunk(z)
            if not j and n>=3:w=bw(w,'neck',.52 if n==3 else .8)
            d=[[0,0,0,2,1,-1,2,2,0,0,0],
               [0,0,2,-3,3,-1,3,-4,2,0,1],
               [-5,1,4,1,-5,-3,-2,3,6,-2,-4],
               [-2,-6,7,1,-3,-1,1,-3,5,-1,0]][j][i]
            t=[[20,20,20,23,31,35,31,23,20,20,20],
               [20,20,25,37,36,43,40,39,25,20,22],
               [22,37,30,33,35,42,40,34,27,36,25],
               [22,33,20,34,40,38,37,35,20,37,23]][j][i]
            y=[158,191,239,277][j]
            if j==3 and n==2:y=265
            row.append(M.point(X,z,(xf,y),(xb,y),U,v,w,'yoke',d,t))
        if j:M.band(Y[-1],row)
        Y.append(row)
    M.paint_edge(Y[0][:4],'top');M.paint_edge(Y[0][7:],'top')
    # The outer two corners of the doubled-over edge roll forward. Its face
    # and the back of the folded crown have different portrait registrations.
    head=[Y[0][3:8]]
    for j,(xx,zz,px,py,bx,by,uu,vv) in enumerate([
        ([-54,-29,0,29,54], [2310,2307,2306,2307,2310],
         [421,514,625,736,825], [793,800,805,800,793],
         [1134,1124,1113,1103,1093],[137]*5,[77,93,110,127,143],[76]*5),
        ([-78,-41,0,41,78], [2351,2352,2351,2352,2351],
         [326,460,625,790,919], [612]*5,
         [1143,1129,1113,1097,1083],[122]*5,[64,86,110,134,156],[57]*5),
        ([-91,-45,0,45,91], [2397,2395,2395,2395,2397],
         [268,445,625,805,970],[439,446,446,446,439],
         [1150,1132,1114,1095,1076],[105]*5,[57,84,110,136,163],[39]*5),
        ([-98,-50,0,50,97], [2418,2422,2423,2424,2427],
         [229,428,623,819,1001],[355,336,331,327,314],
         [1154,1135,1113,1094,1074],[92,91,90,90,86],[54,82,110,138,166],[31,29,29,29,28]),
        ([-112,-54,0,55,111], [2437,2438,2446,2448,2446],
         [166,410,621,838,1052],[288,275,241,236,243],
         [1165,1137,1114,1090,1067],[86,81,77,77,77],[47,80,110,141,173],[23,22,19,19,19]),
        ([-104,-58,-5,48,103], [2456,2464,2480,2476,2464],
         [211,387,599,816,992],[232,201,131,148,173],
         [1151,1134,1112,1089,1072],[76,72,68,68,69],[53,78,108,137,165],[16,12,5,7,11])]):
        row=[]
        for i in range(5):
            f=(335+(px[i]-625)*.108,158+(py[i]-942)*.119)
            w=bw('neck','head',[.42,.8,.955,1,1,1][j])
            d=[1,0,-2,-2,-6,2][j]+[1,0,-2,0,1][i]
            t=[20,35,39,34,20][i] if j<4 else [23,29,30,29,23][i] if j==4 else 20
            row.append(M.point(xx[i]*.001,zz[i]*.001,f,(bx[i],by[i]),uu[i],vv[i],w,'head',d,t))
        M.band(row,head[-1]);head.append(row)
    M.paint_edge([r[0] for r in head]+head[-1][1:-1]+[r[-1] for r in reversed(head)],'head')
    # Horizontal press marks continue across the sleeves. Slightly different
    # drifts on the two selvedges and at the hem keep the weight off centre.
    T=[Y[-1][2:9]]
    for j,(y,l,r,z,v) in enumerate([
        (296,-151,149,1916,145),(333,-154,147,1823,157),(370,-155,145,1731,169),
        (397,-149,153,1669,181),(428,-160,158,1595,195),(473,-163,159,1488,213),
        (507,-157,155,1409,227),(549,-160,165,1310,241),(580,-164,170,1236,254),
        (619,-166,166,1147,271),(645,-168,168,1089,286),(671,-163,165,1025,302)]):
        row=[]
        for i,q in enumerate([0,.157,.339,.5,.667,.845,1]):
            sy=y+sin(i*1.24+j*.77)*min(2.1,j*1.6,11-j)
            X=(mix(l,r,q)+sin(j*.54-i*.93)*[0,3,5,3,5,3,0][i])*.001
            Z=z*.001+(y-sy)*.002
            if j==11 and i==3:Z-=.021;sy+=8
            x=mix(246,422,q);bx=mix(1202,1026,q)
            if j>=9:
                x+=5*(1-q);bx-=5*q
            if j==11 and i==3:x=338
            d=3.9*sin(j*.69+i*1.41)+1.9*cos(j*.45-.9*i)+[0,-2,-1,3,-2,1,4,-2,0,-1,0,1][j]
            t=[20,33,36,41,37,34,20][i]+2*sin(i+j)
            if j==11 and i==3:t=20
            w=trunk(Z)
            if j==0 and i in (0,6):w=bw(w,'arm'+('R' if i==0 else 'L'),.10)
            u=51+118*q
            row.append(M.point(X,Z,(x,sy),(bx,sy),u,312 if j==11 and i==3 else v,w,'shirt',d,t))
        M.band(T[-1],row);T.append(row)
    arms=[];legs=[]
    for h,k in enumerate('RL'):
        s=h*2-1
        arm=[Y[-1][:3] if not h else Y[-1][-3:]]
        for j,(y,z,l,r,wl,wr,o,a,bo,ba,v) in enumerate([
           (296,1916,221,217,79,74,197,229,1247,1221,145),
           (338,1811,221,217,72,68,192,228,1251,1220,158),
           (397,1669,222,226,84,73,187,227,1260,1220,181),
           (449,1546,232,228,84,76,183,227,1265,1221,203),
           (507,1409,245,237,92,93,177,227,1271,1221,227),
           (530,1354,247,238,101,88,176,227,1272,1221,235),
           (549,1310,249,243,107,97,173,228,1275,1221,243),
           (569,1263,250,251,120,113,171,229,1276,1221,252),
           (583,1230,248,248,110,107,171,229,1276,1221,261),
           (599,1194,251,251,111,112,170,229,1277,1221,274),
           (618,1149,249,253,115,114,170,229,1277,1221,292),
           (636,1106,249,252,114,111,170,229,1277,1221,309),
           (646,1082,249,251,105,104,173,224,1274,1226,321),
           (654,1063,246,254,67,74,184,216,1264,1237,331)]):
            row=[]
            for i in range(3):
                q=(2-i if h else i)/2
                x=mix(o,a,q) if not h else 670-mix(o,a,q)
                bx=mix(bo,ba,q) if not h else 2226-mix(bo,ba,q)
                sy=y
                if j==13:sy-=[3,0,3][i]
                X=s*((l,r)[h]+(.5-q)*(wl,wr)[h])*.001
                Z=z*.001+(y-sy)*.0024+sm((j-4)/4)*(-.016 if not h else .007)
                if j==7:Z-=.018*(.5-q)
                if j==13:Z+=.005*s*(q-.5)
                t=[20,33,20][i] if j<7 else [20,26,20][i]
                d=sin(j*.69+1.4*h+i*1.8)*5+2*cos(j*.9)
                if j>=7:
                    t=22
                    d=.08*d+2.8*sin(j*.86+1.4*h)
                w=bw('arm'+k,'fore'+k,sm((1.78-Z)/.32)) if Z>1.39 else bw('fore'+k,'hand'+k,sm((1.295-Z)/.178))
                # Stagger the knuckle turn slightly across the width. Further
                # down, give six successive rows to the single curling control.
                if k=='L' and j>=5:
                    bend=0 if j<8 else sat([.04,.21,.40,.60,.79,1.][j-8]+(.5-q)*.12)
                    w=bw('foreL','handL',bend)
                if not j:w=bw(w,'chest',.13*q)
                wid=[36,34,34,34,36,36,37,39,38,39,40,40,39,32][j]
                u=(40-wid)*.5+q*wid
                if h:u=220-u
                v=145+(v-145)*.96
                row.append(M.point(X,Z,(x,sy),(bx,sy),u,v,w,'palm' if j>6 else 'sleeve',d,t))
            M.band(arm[-1],row);arm.append(row)
        arms.append(arm)
        M.paint_edge([a[10*h] for a in Y[:-1]]+[a[2*h] for a in arm],'arm')
        M.paint_edge([a[6*h] for a in T[1:]],'hip')
        # The last seven bands turn around the ankle into a short sock heel
        # and a flattened, outward-pointing toe. Coordinates run outside-in.
        leg=[T[-1][:4] if not h else T[-1][3:]]
        for j,(y,z,outer,inner,lo,hi,v) in enumerate([
           (697,963,164,15,251,325,320),(742,856,170,19,249,324,337),
           (807,708,167,21,247,322,355),(868,572,166,23,245,321,372),
           (917,462,175,19,244,320,386),(969,346,178,21,242,319,398),
           (1003,270,179,22,244,316,407),(1010,254,151,41,256,306,414),
           (1026,212,163,42,245,307,423),(1035,189,188,42,224,306,431),
           (1042,172,218,44,210,305,439),(1047,157,235,49,202,298,447),
           (1053,139,230,65,205,301,456),(1059,122,211,146,212,237,467)]):
            row=[]
            for i in range(4):
                q=(3-i if h else i)/3
                x=mix(lo,hi,q)
                bx=1448-x
                if h:x=670-x;bx=2226-bx
                X=mix(outer,inner,q)
                Z=z
                if j<=6:
                    X+=([0,-4,-5,5,6,4,8] if not h else [1,4,8,3,-3,2,-1])[j]*(1-.6*q)
                    Z+=sin(j+2*q+h)*4
                    if j==6:Z+=(-6 if h else 6)*(.5-q)*2
                if j==7:Z+=1 if h else -1
                if j>=10:Z+=[0,3,7,10][j-10]*q
                if j==12:Z-=(1-q)*5;X+=3*q
                if j==13:
                    X=[214,190,155,104][round(q*3)]
                    Z=[115,106,112,134][round(q*3)]
                    x=[212,227,243,266][round(q*3)]
                    if h:x=670-x
                    bx=1448-x
                if j>=7 and h:X+=4*sin(j*.65)
                X=s*X*.001;Z*=.001
                t=[20,36,38,20][i] if j<6 else [20,28,30,20][i] if j<12 else [20,22,22,20][i]
                d=5*sin(.84*j+2*h+1.6*i)+1.5*cos(j+i)
                w=bw(trunk(Z),'leg'+k,sm((1.021-Z)/.46))
                if j>=4:w=bw('leg'+k,'foot'+k,sm((.465-Z+.05*h)/.23))
                v=320+(v-320)*.932
                u=mix(47,104,q) if j<=6 else mix(53,98,q)
                if j>=10:u=mix(47,101,q)
                if j==13:u=mix(52,88,q)
                if h:u=220-u
                sy=y
                if j>=11:
                    sy=[[1046,1047,1046,1044],[1052,1052,1049,1046],[1058,1059,1056,1050]][j-11][round(q*3)]
                row.append(M.point(X,Z,(x,sy),(bx,sy),u,v,w,'leg' if j<=6 else 'toes',d,t))
            M.band(leg[-1],row);leg.append(row)
        M.paint_edge([a[3*h] for a in leg[:8]],'shin')
        M.paint_edge([a[3*h] for a in leg[7:]],'foot')
        legs.append(leg)
    M.breaks=[a[-1][1] for a in arms]+[T[-1][3]]
    M.stitch()
    M.pinidx=len(M.P)
    for j in range(2):pin(M,j)
    M.P=np.asarray(M.P)
    print('mesh',len(M.P),len(M.faces),M.P.min(0),M.P.max(0))
    return M

def pin(M,h):
    # One extruded carved profile, with an open throat and a split above the painted wire.
    s=2*h-1
    angle=radians(14 if not h else 19)
    center=np.array([.172 if h else -.165,0,2.30])
    D=np.array([s*sin(angle),0,cos(angle)])
    U=np.array([cos(angle),0,-s*sin(angle)])
    profile=[(-34,-48),(-19,-48),(-16,-27),(-16,-7),(-18,6),(-13,18),(-9,31),
              (9,31),(13,18),(18,6),(16,-7),(16,-27),(19,-48),(34,-48),
              (30,8),(37,39),(39,57),(47,178),(28,182),(12,72),
              (-12,72),(-28,182),(-47,178),(-39,57)]
    rows=[]
    for q in range(2):
        ids=[]
        for y,z in profile:
            width=lerp(z,[(-48,19),(0,22),(45,23),(72,20),(170,26),(182,24)])
            p=center+.001*(np.array([0,y,0])+D*z+U*((2*q-1)*width))
            ids.append(M.put(p,{'peg'+'RL'[h]:1.}))
        t=[uv(h,(0 if not q else 182)+(y+47)*38/94,333+(182-z)*124/230) for y,z in profile]
        # ear clip the profile
        loop=list(range(len(ids)))
        while len(loop)>2:
            best=None;qual=-1
            for i,b in enumerate(loop):
                a=loop[i-1];c=loop[(i+1)%len(loop)]
                def det(a,b,c):return area([profile[j] for j in [a,b,c]])
                d=det(a,b,c)
                if d<=0:continue
                if any(det(a,b,x)>=0 and det(b,c,x)>=0 and det(c,a,x)>=0 for x in loop if x not in [a,b,c]):continue
                r=d/sum(np.linalg.norm(np.subtract(profile[u],profile[v]))**2 for u,v in ((a,b),(b,c),(c,a)))
                if r>qual:qual=r;best=(a,b,c)
            assert best is not None
            loop.remove(best[1])
            M.face([ids[i] for i in best],[t[i] for i in best],'woodside',[(profile[i][0],profile[i][1],2*q-1,h) for i in best])
        rows.append(ids)
    for j,chain in enumerate([list(range(6,20)),list(range(19,24))+list(range(7))]):
        ll=np.cumsum([0]+[np.linalg.norm(np.subtract(profile[a],profile[b])) for a,b in zip(chain,chain[1:])])
        for i,(a,b) in enumerate(zip(chain,chain[1:])):
            ii=[(0,a),(1,a),(1,b),(0,b)]
            M.face([rows[q][k] for q,k in ii],[uv(h,ll[i+(k==b)]/ll[-1]*220,466+25*j+16*q) for q,k in ii],'wood',[(profile[k][0],profile[k][1],2*q-1,h) for q,k in ii])
