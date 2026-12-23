"""Control cages. Metres, +Z vertical, -Y south. Atlas measurements in texels."""
import numpy as np
from math import sin,cos,pi,sqrt,floor,radians
tau=pi*2
class Plant:
    def __init__(self,name,limit):
        self.name='m2-'+name
        self.limit=limit
        self.v=[]; self.f=[]; self.uv=[]; self.region=[]
    def pt(self,*p):
        self.v.append(tuple(p))
        return len(self.v)-1
    def face(self,ids,uv,region,flip=False):
        assert len(ids)==3==len(set(ids))
        self.f.append(tuple(ids)[::-1] if flip else tuple(ids))
        self.uv.append(uv[::-1] if flip else uv)
        self.region.append(region)
    def patch(self,ids,coords,region,flip=False,alternate=None):
        if len(ids)==3:
            self.face(ids,coords,region,flip);return
        a,b,c,d=[np.array(self.v[i]) for i in ids]
        if alternate is None: alternate=np.linalg.norm(a-c)>np.linalg.norm(b-d)
        for t in (((0,1,3),(1,2,3)) if alternate else ((0,1,2),(0,2,3))):
            self.face([ids[i] for i in t],[coords[i] for i in t],region,flip)
    def fit(self,lo,hi,axes=(0,1,2)):
        a=np.array(self.v)
        for j in axes:
            a[:,j]=lo[j]+(a[:,j]-min(a[:,j]))*(hi[j]-lo[j])/np.ptp(a[:,j])
        self.v=a.tolist()
    def check(self):
        self.v=np.array(self.v,dtype=float)
        self.f=np.array(self.f)
        self.uv=np.array(self.uv,dtype=float)
        self.region=np.array(self.region)
        assert len(self.f)<=self.limit
        assert len(np.unique(self.f))==len(self.v)
        ab,ac=(self.v[self.f[:,i]]-self.v[self.f[:,0]] for i in (1,2))
        ns=np.cross(ab,ac)
        assert np.min(np.linalg.norm(ns,axis=1))>1.e-6
        self.fn=ns/np.linalg.norm(ns,axis=1)[:,None]
        edges={}; parts=[]
        for f in self.f:
            group=set(f)
            for g in parts[:]:
                if group & g: group|=g; parts.remove(g)
            parts.append(group)
            for a,b in zip(f,np.roll(f,-1)):
                assert (a,b) not in edges,(self.name,a,b)
                edges[a,b]=True
        self.openedges=len([1 for a,b in edges if (b,a) not in edges])
        self.parts=len(parts)
        print(self.name,len(self.f),'tris',self.parts,'parts',self.openedges,'boundary',self.v.min(axis=0).round(3),self.v.max(axis=0).round(3))
        return self

def zipper(n,m):
    # advancing fronts, indexed on unwrapped angular coordinates
    i=j=0
    while i<n or j<m:
        a=(i+.5)/n; b=(j+.5)/m
        if abs(a-b)<1.e-6:
            yield [(0,i),(0,i+1),(1,j+1),(1,j)]
            i+=1;j+=1
        elif a<b:
            yield [(0,i),(0,i+1),(1,j)]
            i+=1
        else:
            yield [(0,i),(1,j+1),(1,j)]
            j+=1

def tube(m,rings,steps,rect,key):
    x,y,w,h=rect
    for k,(A,B) in enumerate(zip(rings,rings[1:])):
        for F in zipper(len(A),len(B)):
            ids=[]; uv=[]
            for s,j in F:
                R=(A,B)[s]
                ids.append(R[j%len(R)])
                uv.append((x+w*steps[k+s],y+h*j/len(R)))
            m.patch(ids,uv,key)

def thorn():
    m=Plant('bent',230)
    # In each hoop the points run from the keel round the south, over the
    # ridge and back under the north face. Empty slots form the two branch seats.
    hoops=[
    [(.78,-.10,3.25),(.86,-.49,3.22),(.727,-.636,3.438),(.614,-.482,3.981),(.875,-.22,4.243),(.699,.296,4.024),(.768,.46,3.714),(.92,.37,3.43)],
    [None,(1.08,-.39,3.06),(1.15,-.84,3.59),(1.13,-.72,4.21),(1.174,-.28,4.362),(1.16,.26,4.24),(1.21,.69,3.85),(1.11,.20,3.12)],
    [(1.314,-.043,3.127),(1.40,-.64,3.12),(1.41,-.972,3.66),(1.53,-.75,4.15),(1.366,-.12,4.281),(1.42,.43,4.17),(1.49,.62,3.62),(1.46,.40,3.20)],
    [(1.66,-.16,3.23),(1.68,-.55,3.30),(1.78,-.81,3.62),(1.756,-.642,4.485),(1.827,.018,4.752),(1.75,.53,4.56),(1.87,.762,3.95),(1.95,.53,3.47)],
    [None,(1.99,-.35,3.11),(2.12,-.85,3.48),(2.23,-.65,4.22),(2.223,.096,4.642),(2.13,.49,4.51),(2.22,.65,3.92),(1.98,.11,3.18)],
    [(2.31,-.09,2.98),(2.34,-.614,2.944),(2.49,-.92,3.34),(2.47,-.72,3.96),(2.522,.04,4.302),(2.57,.50,4.14),(2.57,.75,3.59),(2.41,.42,3.06)],
    [(2.683,-.195,2.863),(2.78,-.59,3.03),(2.75,-.72,3.46),(2.781,-.453,4.309),(2.872,-.15,4.258),(2.94,.42,4.05),(2.89,.52,3.67),(2.79,.34,3.12)],
    [(2.98,-.15,3.02),(3.04,-.50,3.13),(3.06,-.71,3.51),(3.12,-.50,3.89),(3.11,.00,3.97),(3.12,.38,3.79),(3.20,.60,3.42),(3.16,.36,3.01)],
    [(3.293,-.04,2.921),(3.492,-.215,3.091),(3.49,-.53,3.38),(3.48,-.35,3.72),(3.461,-.09,3.775),(3.44,.31,3.73),(3.47,.44,3.42),(3.515,.183,3.046)]]
    L=m.pt(.563,-.11,3.656); R=m.pt(3.681,-.06,3.38)
    H=[[m.pt(*p) if p else None for p in hoop] for hoop in hoops]
    for s in [0,1]:
        # south and north charts meet on the ridge and keel
        uv={L:(6+s*256,86),R:(250+s*256,86)}
        def hoop(k,j):return H[k][(j if not s else -j)%8]
        for k in range(9):
            for j in range(5):
                idx=hoop(k,j)
                if idx is None:continue
                u=[.066,.173,.29,.40,.516,.636,.739,.848,.942][k]
                t=[1,.765,.515,.24,0][j]
                if j==1 and k in (1,4):t=.936
                f=[.70,.943,.965,.998,.983,1,.895,.78,.61][k]
                uv[idx]=(6+s*256+244*u,84+156*(t-.5)*f)
        for j in range(4):
            for k in range(-1,len(H)):
                if k==-1:ids=[L,hoop(0,j),hoop(0,j+1)]
                elif k==8:ids=[hoop(k,j),R,hoop(k,j+1)]
                else:ids=[hoop(k,j),hoop(k+1,j),hoop(k+1,j+1),hoop(k,j+1)]
                ids=[a for a in ids if a is not None]
                m.patch(ids,[uv[i] for i in ids],'leaf',s==1)
    # Extra control on the crest, with the cut continuing through both charts
    crest=m.pt(1.545,-.043,4.618)
    for face in range(len(m.f)):
        tri=m.f[face]
        if H[2][4] in tri and H[3][4] in tri:
            i=[j for j in range(3) if tri[j] not in (H[2][4],H[3][4])][0]
            h,u,v=tri[i:]+tri[:i]
            a,b,c=m.uv[face][i:]+m.uv[face][:i]
            d=tuple(.5*(np.array(b)+c)-[0,3])
            m.f[face]=(h,u,crest)
            m.uv[face]=[a,b,d]
            m.face([h,crest,v],[a,d,c],'leaf')
    # Bent swept spine. Noncircular sections and the changing phase of the
    # ridges give a flared, spiralling root and a narrow waist under the crook.
    T=[]
    for x,y,z,rx,ry,slope,phase,flute in [
        (.007,0,-.61966,.23,.225,0,-32,[1,1,.87,1,1]),
        (.043,.005,.025,.26,.245,.04,-30,[1.16,.92,1.09,.98,1]),
        (.032,-.03,.39,.174,.164,.14,-24,[.95,1,1.1,.92,1.06]),
        (.179,-.028,1.015,.217,.19,.075,-9,[1,.92,1.15,1.02,.89]),
        (.30,.009,1.59,.152,.163,.37,-29,[1,1.06,1.12,.94,1]),
        (.625,-.058,2.34,.185,.162,.58,-30,[1,1,1,1,1,1])]:
        ring=[]
        for j,r in enumerate(flute):
            a=phase*pi/180+j*tau/len(flute)
            u=r*rx*cos(a)
            h=z-slope*u
            if len(flute)==6:
                h=[2.24,2.24,2.565,2.37,2.37,2.565][j]
                if j in (2,5):u=.106
            ring.append(m.pt(x+u,y+r*ry*sin(a),h))
        T.append(ring)
    tube(m,T,[0,.055,.216,.504,.72,1],(160,372,250,80),'bark')
    A=T[-1]
    def seat(k):return [H[k][7],H[k-1][0],H[k][1],H[k+1][0]]
    fork1=[m.pt(*p) for p in [(.773,.073,2.84),(.656,-.041,2.814),(.772,-.183,2.843),(.878,-.065,2.796)]]
    fork2=[m.pt(*p) for p in [(1.138,-.165,2.47),(1.143,.04,2.47),(1.015,.056,2.664),(1.014,-.177,2.669)]]
    fork3=[m.pt(*p) for p in [(1.56,-.22,2.766),(1.61,-.038,2.76),(1.43,-.016,2.926),(1.431,-.225,2.925)]]
    tube(m,[A[2:6],fork1,seat(1)],[0,.57,1],(160,464,48,42),'spur')
    S=seat(4)
    tube(m,[[A[5],A[0],A[1],A[2]],fork2,fork3,[S[2],S[3],S[0],S[1]]],[0,.32,.67,1],(220,464,84,42),'limb')
    return m.check()

# Open bottom, continuous from the buried rim to the last blossom on top.
def bush(kind):
    limits=[150,90,52]
    key=['gorse','heather-a','heather-b'][kind]
    m=Plant(key,limits[kind])
    rng=np.random.default_rng(110+kind)
    bounds=[((-.9963,-.7906,-.08678),(1.1008,.7240,1.135)),
            ((-.6213,-.6313,-.08709),(.5438,.6496,.58586)),
            ((-.3539,-.36,-.0802),(.3761,.36,.38995))][kind]
    low,high=np.array(bounds)
    ox,oy=(high[:2]+low[:2])/2
    rx,ry=(high[:2]-low[:2])/2
    height=high[2]
    X,Y,W,D=[(6,174,258,186),(276,174,196,186),(6,372,142,134)][kind]
    uv={}
    def ring(r,h,p,delta,offset=0,bias=(0,0),ang=0):
        ids=[]
        for i,g in enumerate(delta):
            th=tau*(i+ang+rng.uniform(-.092,.092))/len(delta)
            rad=r+g[0]+rng.uniform(-.025,.025)
            a=th+offset
            z=h+g[1]*.88+(rng.uniform(-.023,.023) if h>0 else 0)
            idx=m.pt(ox+rx*(cos(a)*rad+bias[0]),oy+ry*(sin(a)*rad+bias[1]),z*height if h>0 else low[2])
            ids.append(idx)
            u,v=cos(th+offset*.45),sin(th+offset*.45)
            stretch=(u**4+v**4)**(-.23)
            uv[idx]=(X+W*(.5+.5*p*u*stretch),Y+D*(.5-.5*p*v*stretch))
        return ids
    def d(x,y):return np.stack([x,y],axis=-1)*.01
    def none(n):return [(0,0)]*n
    if not kind:
        a=ring(.576,0,1,none(12))
        b=ring(.908,.192,.855,d(
          [3,6,-4,7,4,-8,3,9,-8,4,6,-5,5,5,-6,6,8,-3],
          [0,-4,1,-1,1,5,-4,1,3,1,-6,2,-3,-6,3,-2,2,5]),-.019)
        c=ring(.915,.48,.668,d(
          [11,4,-10,9,6,-6,9,3,-7,6,9,-12,9,3,-7,6,10,-6],
          [-2,6,-6,8,13,2,0,3,-5,8,3,-9,-2,1,-6,12,7,-2]),.066)
        e=ring(.699,.759,.46,d(
          [6,-2,-8,7,5,0,9,-6,4,10,-2,-9,7,3,-5,5,7,0],
          [-6,-12,-6,8,10,6,-8,-11,4,10,1,-14,5,-2,-15,6,9,-2]),.073)
        f=ring(.462,.87,.29,d(
          [0,3,-8,5,-4,8,6,-3,2,1,4],
          [-14,3,8,0,-14,10,2,7,-1,-6,-5]),.021,bias=(-.047,-.026))
        g=ring(.196,.922,.129,d([4,1,1,5,1],[-4,3,7,12,2]),.105,bias=(-.034,-.041))
        rings=[a,b,c,e,f,g]
    elif kind==1:
        a=ring(.635,0,1,none(10))
        b=ring(.906,.191,.79,d(
            [7,6,-9,9,4,-9,7,1,6,-7,9,4,-8,5,3],
            [2,10,-3,3,-2,-7,6,13,6,-4,6,3,-3,11,4]))
        c=ring(.87,.625,.509,d(
            [6,8,-12,11,3,-9,9,2,5,-16,4,6,-12,8,5],
            [-11,3,-16,9,11,-15,-2,14,-1,-15,6,9,-15,4,11]),.092,(.038,0))
        e=ring(.457,.899,.268,d([10,-5,5,2,0,6,1,3,-8,4],
            [-15,5,8,-11,7,13,-9,3,-8,10]),.117,(.036,-.05))
        rings=[a,b,c,e]
    else:
        a=ring(.59,0,1,none(6))
        b=ring(.907,.197,.784,d([5,4,-7,10,4,-7,5,6,-3],
            [2,-3,-6,1,4,-6,2,4,-4]))
        c=ring(.834,.642,.509,d([11,-8,2,8,4,-11,9,0,3],
            [-8,-13,4,9,3,-14,7,0,-6]),.118,(.016,.022))
        e=ring(.463,.913,.257,d([0,-6,8,9,-6],[-11,-1,8,-6,9]),.08,(.003,.015))
        rings=[a,b,c,e]
    for A,B in zip(rings,rings[1:]):
        for F in zipper(len(A),len(B)):
            ids=[(A,B)[k][i%len((A,B)[k])] for k,i in F]
            m.patch(ids,[uv[i] for i in ids],key)
    A=rings[-1]
    if kind==0:
        # keep the break between the two high ridges
        for f in [(0,1,4),(1,2,4),(2,3,4)]:
            ids=[A[i] for i in f]
            m.patch(ids,[uv[i] for i in ids],key)
    else:
        top=m.pt(ox+rx*.029,oy+ry*.026,height*(.883 if kind==1 else .921))
        uv[top]=(X+W*.5,Y+D*.5)
        for i in range(len(A)):
            ids=[A[i-1],A[i],top]
            m.face(ids,[uv[j] for j in ids],key)
    m.fit(low,high)
    return m.check()

def distant():
    m=Plant('bent-far',32)
    # 18 controls, genus zero. The lowest three crown controls are also
    # the trunk collar, so no duplicate contact patch is necessary.
    base=[m.pt(*p) for p in [(.219,-.042,-.423402),(-.18,.19,-.423402),(-.158,-.21,-.423402)]]
    elbow=[m.pt(*p) for p in [(.546,-.018,2.014),(.246,.14,1.96),(.238,-.192,1.95)]]
    A=m.pt(.708,-.107,3.142);B=m.pt(1.287,-.226,3.034);C=m.pt(1.267,.168,3.043)
    # Base east, NW, SW follow through to the southeast, NE, west.
    tube(m,[base,elbow,[B,C,A]],[0,.573,1],(482,464,24,26),'farwood')
    m.face(base[::-1],[(482,500),(506,500),(495,506)],'farwood')
    D=m.pt(3.159,.269,2.894)
    L=m.pt(.555,.093,3.787)
    R=m.pt(3.616,-.273,3.416)
    P=m.pt(1.412,-.392,4.577)
    Q=m.pt(2.31,.314,4.694)
    for j,(G,H,K) in enumerate([(m.pt(1.388,-1.226,3.673),m.pt(2.648,-.686,3.052),B),
                               (m.pt(1.656,1.017,3.561),m.pt(2.944,.53,3.989),C)]):
        uv={L:(0,19),A:(6,33),K:(19,39),G:(20,20),H:(48,31),D:(56,41),R:(72,25),P:(20,1),Q:(45,0)}
        if not j:
            faces=[(L,G,P),(P,G,R),(P,R,Q),(G,H,R),(A,G,L),(A,H,G),(A,B,H),(B,C,H),(C,D,H),(D,R,H)]
            uv[C]=(30,42)
        else:
            uv[H]=(53,16)
            faces=[(L,Q,P),(L,G,Q),(G,H,Q),(Q,H,R),(A,G,L),(A,C,G),(C,D,G),(G,D,H),(D,R,H)]
        for ids in faces:
            m.face(ids,[(uv[i][0]+316+82*j,uv[i][1]+464) for i in ids],'farleaf',bool(j))
    return m.check()

def cotton():
    m=Plant('cotton',70)
    # The silk billows along the same wind vector, on three independently
    # twisted double-sided reeds. Each reed meets the lip of its own tuft.
    # Tangent of the arch, projected width of the blade, puff length & loft.
    groups=[
       ([(-.113,-.023,-.042613),(-.227,-.012,.204),(-.279,.004,.399),(-.259,.021,.551)],(.893,.007,.527),.239,.109,29),
       ([(-.069,.034,-.042613),(-.071,.146,.284),(-.021,.241,.539),(.056,.297,.679)],(.88,.14,.46),.295,.119,35),
       ([(-.007,-.065,-.042613),(-.003,-.174,.154),(.041,-.244,.299),(.126,-.297,.421)],(.942,-.184,.355),.238,.104,19)]
    def norm(v):return v/np.linalg.norm(v)
    for j,(path,axis,length,radius,twist) in enumerate(groups):
        root=np.array(path[-1])
        w=norm(np.array(axis))
        l=norm(np.cross([0.,1.,0.],w))
        b=np.cross(w,l)
        # Rotate the end of the ribbon into the cup
        theta=radians(twist)
        a=cos(theta)*l+sin(theta)*b
        side=np.cross(w,a)
        rows=[]
        for i,p in enumerate(path):
            if i==3:d=a
            else:
                angle=radians(twist+[13,-2,4][i]-j*3) if j!=1 else radians([-37,-24,12][i])
                vec=norm(np.array(path[i+1])-path[max(0,i-1)])
                d=np.array([cos(angle),sin(angle),0.])
                d=norm(d-vec*np.dot(vec,d))
            width=[.052,.039,.036,.036][i]
            rows.append([m.pt(*(p+d*width*s)) for s in (-.5,.5)])
        for i in range(3):
            vs=rows[i]+rows[i+1][::-1]
            v0,v1=[360-186*t for t in ([0,.42,.751,1][i:i+2])]
            m.patch(vs,[(484,v0),(506,v0),(506,v1),(484,v1)],'rush',True)
        # The cup, belt and windward ridge. Unwrapped around the axis, the
        # same brush lay is used on all three heads.
        def point(t,x,y):
            return m.pt(*(root+w*t*length+radius*(x*a+y*side- .239*l*sin(t*pi))))
        ring0=[rows[-1][1],rows[-1][0],point(.052,.051,-.321)]
        ring1=[point(*p) for p in [(.366,.924,.231),(.39,-.242,.94),(.336,-.902,-.252),(.38,.249,-.955)]]
        ring2=[point(*p) for p in [(.706,.67,.661),(.685,-.78,.252),(.71,.105,-.855)]]
        tube(m,[ring0,ring1,ring2],[0,.44,.797],(422,372,84,80),'fluff')
        end=point(.935,.089,.044)
        for i in range(3):
            m.face([ring2[i],ring2[(i+1)%3],end],[(488.948,372+80*i/3),(488.948,372+80*(i+1)/3),(506,372+80*(i+.5)/3)],'fluff')
    # All six silk and reed islands receive their own paint and gutters.
    for i,key in enumerate(m.region):
        group=i//23
        uv=np.array(m.uv[i])
        if key=='fluff':
            uv[:,0]=422+31.5*group+(uv[:,0]-422)*.25
        else:
            uv[:,1]=174+65*group+(uv[:,1]-174)*(56/186)
        m.uv[i]=uv
    m.fit((-.32906,-.41832,-.042613),(.31119,.43456,.870))
    return m.check()
