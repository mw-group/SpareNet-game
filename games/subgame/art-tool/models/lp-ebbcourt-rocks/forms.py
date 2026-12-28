"""Hand plotted contour networks. Points on the three saddles belong to both slopes."""
import numpy as np
from math import pi, sin, cos
import bmesh

class Form:
    def __init__(self):
        self.points=[]
        self.polys=[]
    def add(self,*points):
        ids=list(range(len(self.points),len(self.points)+len(points)))
        self.points.extend(points)
        return ids
    def face(self,*ids):
        self.polys.append(ids)
    def sew(self,a,b,loop=False):
        assert len(a)==len(b)
        for i in range(0 if loop else 1,len(a)):
            self.face(a[i-1],a[i],b[i],b[i-1])
    def finish(self,base):
        self.rim=base
        self.nside=len(self.polys)
        # Close the submerged bed with a single downward-facing polygon fan.
        o,=self.add((0,0,self.points[base[0]][2]))
        for i,p in enumerate(base):
            self.face(p,base[i-1],o)
        self.X=np.array(self.points,float)
        self.F=self.triangulate()
        self.cap=len(self.F)-len(base)
        return self
    def triangulate(self):
        bm=bmesh.new()
        V=[bm.verts.new(x) for x in self.X]
        bm.verts.index_update()
        # Keep the painted ridges intact, favour well shaped triangles within quads.
        tris=[]
        for p in self.polys:
            if len(p)==3: tris.append(p);continue
            face=bm.faces.new([V[i] for i in p])
            res=bmesh.ops.triangulate(bm,faces=[face],quad_method='BEAUTY',ngon_method='BEAUTY')
            for f in res['faces']:
                tris.append([v.index for v in f.verts])
            for f in res['faces']:bm.faces.remove(f)
        bm.free()
        return np.array(tris,dtype=int)

def stack():
    s=Form(); add=s.add; sew=s.sew; face=s.face
    # Valley contour, in order from the left edge of the front face
    hip=add((-1.17,-.675,.78),(-.96,-.903,.87),(-.66,-1.005,.89),(-.535,-.934,1.03),
            (-.125,-1.125,.81),(.215,-1.072,.80),(.423,-.878,.72),(.745,-.604,1.02),
            (.966,-.07,1.10),(.875,.355,.87),(.583,.644,.76),(.306,.703,.84),
            (.035,.65,.752),(-.257,.811,.682),(-.735,.878,.80),(-1.093,.717,.686),
            (-1.271,.432,.89),(-1.215,.06,.948),(-1.111,-.30,.82))
    # Large fractured planes between the wave-cut benches and summit.
    ledge=add((-.982,-.676,1.226),(-.728,-.847,1.262),(-.466,-.875,1.33),(-.343,-.83,1.437),
              (.19,-1.019,1.512),(.54,-.891,1.495),(.599,-.696,1.34),(.856,-.478,1.37),
              (1.023,.012,1.40),(.812,.395,1.255),(.548,.61,1.236),(.402,.59,1.20),
              (.075,.605,1.263),(-.112,.752,1.352),(-.622,.788,1.406),(-.903,.622,1.51),
              (-1.143,.33,1.427),(-1.076,-.042,1.304),(-1.156,-.36,1.232))
    lip=add((-.755,-.523,1.786),(-.623,-.611,1.82),(-.368,-.694,1.856),(-.27,-.593,1.795),
            (.119,-.776,1.795),(.565,-.683,1.704),(.599,-.528,1.522),(.81,-.395,1.615),
            (.902,-.011,1.579),(.728,.279,1.619),(.412,.435,1.698),(.291,.383,1.63),
            (.066,.494,1.746),(-.172,.62,1.815),(-.53,.63,1.852),(-.837,.459,1.775),
            (-.914,.261,1.847),(-.86,-.073,1.91),(-.899,-.309,1.853))
    crown=add((-.659,-.474,1.903),(-.56,-.532,1.94),(-.332,-.586,1.951),(-.25,-.545,1.913),
              (.139,-.653,1.881),(.456,-.595,1.789),(.56,-.462,1.68),(.695,-.322,1.718),
              (.752,-.015,1.68),(.625,.22,1.719),(.37,.353,1.794),(.286,.32,1.73),
              (.05,.421,1.813),(-.17,.518,1.91),(-.489,.531,1.937),(-.749,.385,1.898),
              (-.834,.245,1.932),(-.762,-.06,1.978),(-.769,-.288,1.944))
    sew(hip,ledge,True);sew(ledge,lip,True);sew(lip,crown,True)
    A,B,C,D=add((-.247,-.274,1.973),(.125,-.316,1.948),(.434,-.122,1.822),(-.207,.14,2.01))
    def fan(seq,v):
        for a,b in zip(seq,seq[1:]):face(a,b,v)
    fan(crown[17:]+crown[:4],A);face(crown[3],crown[4],B,A)
    fan(crown[4:6],B);face(B,crown[5],crown[6],C)
    fan(crown[6:12],C);face(C,crown[11],crown[12],B)
    face(B,crown[12],D,A);fan(crown[12:18],D);face(D,crown[17],A)
    # The warm right shelf. Its secondary arris drops at two clefts.
    b=add((.575,-1.006,.912),(.897,-1.16,.988),(1.21,-1.119,1.024),(1.351,-.969,.969),
          (1.637,-.915,.93),(1.818,-.592,1.012),(1.882,-.207,1.092),(1.737,.082,1.035),
          (1.429,.33,1.06),(1.079,.35,.978))
    c=add((.754,-.862,1.109),(1.023,-1.025,1.176),(1.239,-1.007,1.225),(1.39,-.871,1.08),
          (1.586,-.797,1.048),(1.745,-.526,1.115),(1.79,-.275,1.187),(1.637,.013,1.196),
          (1.371,.22,1.25),(1.16,.242,1.162))
    u,v,w,t=add((.918,-.525,1.261),(1.109,-.145,1.362),(1.39,-.639,1.226),(1.578,-.194,1.319))
    sew(b,c);face(hip[6],b[0],c[0],hip[7]);face(b[-1],hip[9],hip[8],c[-1])
    face(hip[7],c[0],u);face(hip[7],u,v,hip[8]);face(hip[8],v,c[-1])
    face(c[0],c[1],c[2],u);face(u,c[2],w);face(u,w,t,v)
    face(c[2],c[3],w);face(w,c[3],c[4],c[5]);face(w,c[5],c[6],t)
    face(t,c[6],c[7],c[8]);face(v,t,c[8],c[9])
    # The low waterward spur at back.
    d=add((.767,.764,.711),(.698,1.102,.775),(.44,1.349,.702),(.17,1.425,.762),
          (-.056,1.387,.686),(-.189,1.179,.69),(-.242,.946,.65))
    e=add((.64,.797,.846),(.564,1.023,.929),(.367,1.246,.864),(.215,1.321,.892),
          (.049,1.298,.836),(-.083,1.133,.81),(-.132,.94,.755))
    u,=add((.245,.953,.992))
    sew(d,e);face(hip[10],d[0],e[0],hip[11]);face(d[-1],hip[13],hip[12],e[-1])
    face(hip[11],e[0],u);fan(e,u);face(e[-1],hip[12],u);face(hip[12],hip[11],u)
    # Shorter, broken western ledge.
    f=add((-1.279,.921,.882),(-1.643,.78,.934),(-1.802,.535,.92),(-1.798,.311,.813),
          (-1.918,.091,.737),(-1.843,-.346,.798),(-1.658,-.532,.904),(-1.38,-.64,.936))
    g=add((-1.313,.787,.998),(-1.578,.669,1.066),(-1.706,.515,1.049),(-1.683,.297,.939),
          (-1.757,.068,.929),(-1.683,-.269,.963),(-1.543,-.437,1.014),(-1.37,-.485,1.07))
    u,v=add((-1.404,.324,1.112),(-1.329,-.132,1.127))
    sew(f,g);face(hip[15],f[0],g[0],hip[16]);face(f[-1],hip[0],hip[18],g[-1])
    face(hip[16],g[0],u);fan(g[:4],u);face(u,g[3],g[4],v);fan(g[4:],v)
    face(v,g[-1],hip[18]);face(hip[18],hip[17],v);face(hip[17],hip[16],u,v)
    # A single uninterrupted loop around the foot.
    rim=hip[:7]+b+hip[9:11]+d+hip[13:16]+f
    base=add((-1.372,-.719,0),(-1.177,-.966,0),(-.867,-1.064,0),(-.73,-1.023,0),(-.358,-1.16,0),(.004,-1.126,0),(.271,-.903,0),
             (.371,-1.016,0),(.766,-1.194,0),(1.077,-1.144,0),(1.257,-1.031,0),(1.62,-.961,0),(1.907,-.603,0),(2.0,-.117,0),(1.813,.241,0),(1.419,.406,0),(1.056,.447,0),
             (.833,.444,0),(.658,.651,0),(.737,.84,0),(.661,1.218,0),(.412,1.422,0),(.103,1.474,0),(-.118,1.443,0),(-.303,1.205,0),(-.363,.995,0),
             (-.439,.906,0),(-.879,.989,0),(-1.227,.807,0),
             (-1.461,.94,0),(-1.777,.833,0),(-1.936,.531,0),(-1.893,.302,0),(-2,.082,0),(-1.966,-.377,0),(-1.804,-.568,0),(-1.582,-.647,0))
    # Selectively break the long lower cliff at the splash zone.
    rnd=np.random.default_rng(713)
    ids=[0,1,4,5,12,13,34]
    split={}
    for i in ids:
        p=np.array(s.points[base[i]]); q=np.array(s.points[rim[i]])
        r=p+rnd.uniform(.35,.67)*(q-p)
        r[:2]+=p[:2]/np.linalg.norm(p[:2])*rnd.uniform(.025,.09)
        split[i],=add(r)
    for i in range(len(base)):
        j=(i+1)%len(base)
        if i in split and j in split:
            face(base[i],base[j],split[j],split[i]);face(split[i],split[j],rim[j],rim[i])
        elif i in split:
            face(base[i],base[j],split[i]);face(split[i],base[j],rim[j],rim[i])
        elif j in split:
            face(base[i],base[j],split[j]);face(base[i],split[j],rim[j],rim[i])
        else:face(base[i],base[j],rim[j],rim[i])
    return s.finish(base)

def cut(s):
    # Sculpting pass: narrow the heels of the saddles, pull out the benches.
    p=s.X
    x,y,z=p.T
    p[19:22,0]-=[.122,.121,.089]
    p[19:22,1]-=[.04,.023,.016]
    p[19:23,2]-=[.095,.112,.094,.046]
    p[18:19,2]-=.15
    # Windward prow on the right. Step down to seaward.
    p[80:104,0]-=.075
    p[[83,84,85,93,94,95],2]-=[.145,.247,.145,.114,.223,.153]
    p[[83,84,85,86,93,94,95],0]-=[.012,.049,.073,.101,.058,.096,.103]
    p[[88,89,98,99,101,103],2]+=[.024,.017,.039,.022,.063,.025]
    p[104:119,2]*=.925
    p[119:137,2]-=[.04,.079,.11,.141,.136,.119,.071,.03,.029,.074,.124,.134,.143,.098,.025,.011,.085,.043]
    p[[121,122,123,124,125,126,129,130,131,132,133,134],0]+=.064
    p[15:19,2]-=.102
    p[6,2]-=.155
    p[3,1]+=.034
    p[22,1]+=.036
    # Pull the crest to the east, expose planes along the waterline.
    x[:80]+=np.clip((z[:80]-.75)*.141,0,.24)
    y[:80]+=.041*x[:80]-.015
    y[:80]*=1-.082*z[:80]
    z[:80]+=.041*y[:80]-.034*x[:80]
    p[:19,1]*=1.017
    # Bend the outer profile. Fixed origin and full bounds are restored after sculpt.
    x[:137]*=1-.023*z[:137]
    y[:137]*=1-.049*z[:137]
    p[4,1]-=.047
    p[45,0]-=.036
    p[44,0]-=.052
    p[[0,1,2,3,4,5],0]-=.062
    p[[104,105,106,107,108,109,110,111,112,113,114,115,116,117],0]+=.045
    p[138:143,1]-=.079
    p[138:142,0]-=.058
    p[174:178,1]-=.06
    p[174:178,0]-=.08
    p[[80,81,90,91,99,100,101,103],0]+=[.045,.085,.171,.078,.094,.184,.191,.099]
    p[[7,8,26,27,28,45,46],0]-=[.082,.123,.121,.115,.069,.04,.05]
    p[[86,96],0]+=[.044,-.032]
    p[25,0]+=.027
    s.F=s.triangulate()
    return s

def sandbar():
    s=Form()
    n=64
    prev=[]
    for k,(r,h) in enumerate([(21,-1.096),(19.5,-.941),(17,-.81),(14.2,-.562),(11.9,-.485),(10.3,-.311),(8.6,-.223),(7.45,-.15),(6.2,-.06)]):
        ring=[]
        for i in range(n):
            a=2*pi*(i+.20*sin(k*.83+.4))/n
            # Long asymmetrical hooks and smaller tongues cut by the retreating surf
            u=(r-6.2)/14.8
            w=(.041*sin(3*a+.72+u*2.2)+.029*cos(5*a-1.6*u)+.023*sin(8*a+.2+u*2.7)
               +.011*cos(13*a+u*3.9)+.007*sin(21*a-1.0))
            radius=r*(1+w*(.54+u*.51))
            b=a+.023*sin(5*a+.58*u)
            x=1.96*radius*cos(b);y=radius*sin(b)
            x+=.61*sin(y*.35+u)*u
            z=h+(.045*sin(a*5.-k*.97)+.037*cos(a*3.+k*.93)+.024*sin(11*a+k*1.25))*sin(u*pi)**.6
            ring+=s.add((x,y,min(z,-.06)))
        if prev:s.sew(prev,ring,True)
        else:boundary=ring
        prev=ring
    v,=s.add((0,0,-.06))
    for i,j in enumerate(prev):
        s.face(prev[i-1],j,v)
    s.finish(boundary)
    s.X[:,:2]=(s.X[:,:2]-s.X[:,:2].min(0))/np.ptp(s.X[:,:2],axis=0)*[82.32,42]-[41.16,21]
    return s

def headland():
    # The long view has a different skyline. Open out the front wall, press down
    # the west end and build up a stepped, east-rising escarpment above it.
    s=cut(stack())
    s.island=True
    p=s.X
    x,y,z=p.T
    a,b,h=x.copy(),y.copy(),z.copy()
    crest=np.clip((h-.84)*1.08,0,1)
    z+=crest*(.353*np.clip(a,-.89,.85)-.141+.068*b)
    x-=.22*crest
    x+=.266*a*crest
    x[:80]+=.114
    z[:80]+=.065*np.clip((a[:80]-.045)*3,0,1)
    z[[42,61,77]]+=[.09,.115,.11]
    z[[48,49,67,68]]+=[.1,.08,.09,.08]
    z[[44,63]]+=[.094,.064]
    z[[46,65,47,66,78]]+=[.082,.069,.076,.067,.046]
    z[[19,20,21,22,37]]-=[.025,.023,.008,.018,.02]
    z[80:104]*=.888
    z[104:119]*=.95
    z[119:137]*=1.146
    # Lengthen the shelf at the base of the west cliff.
    x[[15,16,17,18,19,35,36,37]]+=.079
    x[[125,126,133,134,135,136]]+=.099
    x[[80,81,82,90,91,92]]+=[-.08,-.145,.028,-.1,-.077,.032]
    x[[100,101,99]]+=[.195,.165,.107]
    x[[85,86,87,95,96,97]]+=.098
    z[[83,84,85,93,94,95]]+=[.033,.145,.083,.114,.182,.131]
    z[[88,89,98,99]]+=.06
    y[80:104]-=.066
    y[:80]+=.052*np.sin(5*a[:80]+.72)
    y[104:119]-=.044
    x[104:119]-=.04
    # The backs of the islets are broader where the channels come ashore.
    y[:19]+=.047
    x[137:141]+=.061
    x[174:176]+=.061
    z[[34,35,53,54]]-=.049
    # Relax the saddles after the crown move.
    p[6:10]=np.c_[a[6:10],b[6:10],h[6:10]]
    x[[25,26,27,28]]-=[.09,.13,.16,.12]
    x[[80,81,90,91]]+=[.135,.108,.078,.052]
    x[[89,99]]+=[.136,.054]
    y[[89,99]]+=[.068,.072]
    z[7:9]-=.058
    x[[0,15,16,17,18,19,35,36,37]]=[-1.19,-1.08,-1.21,-1.15,-1.097,-1.,-.919,-.883,-.914]
    x[[126,134,136]]-=[.117,.104,.127]
    y[18]-=.091
    y[0]-=.037
    x[165]+=.045
    x[101]-=.124
    y[98]+=.04
    x[98]+=.06
    x[99]-=.045
    # Recut the small grassy ledge with a flat windward shoulder.
    p[119:122]=[(-1.288,.877,.889),(-1.607,.757,.945),(-1.715,.51,.871)]
    p[127:130]=[(-1.304,.741,1.004),(-1.523,.644,1.041),(-1.598,.502,.99)]
    p[125:127]=[(-1.565,-.495,.924),(-1.348,-.626,.950)]
    p[133:137]=[(-1.43,-.385,1.071),(-1.29,-.456,1.046),(-1.359,.321,1.111),(-1.357,-.122,1.136)]
    return s
