"""The Caller. Sections in millimetres. Forward is -Y. UV panels in painted pixels."""
from math import sin,cos,pi,radians
import numpy as np
tau=2*pi
def mix(a,b,u):return {a:1-u,b:u}
def lerp(a,b,u):return a+(b-a)*u
def clamp(x):return min(1,max(0,x))
class Skin:
    def __init__(self):
        self.p=[];self.w=[];self.f=[];self.uv=[];self.tags=[]
    def pt(self,p,w):
        self.p.append(np.array(p,dtype=float))
        self.w.append({w:1} if isinstance(w,str) else {n:v for n,v in w.items() if v>0})
        return len(self.p)-1
    def face(self,f,uv):
        self.f.append(f)
        self.uv.append(np.array(uv))
        self.tags.append(self.tag)
    def strip(self,a,b,x0,x1,y0,y1,skip=(),start=0):
        # Join varying section counts with quads and occasional darts.
        i=j=0;na=len(a);nb=len(b)
        while i<na or j<nb:
            aa=(i+1)/na;bb=(j+1)/nb
            cols=[(0,i)]
            if abs(aa-bb)<1e-6 or (i<na and j<nb and abs(aa-bb)<.49/max(na,nb)):
                cols.extend([(0,i+1),(1,j+1)])
            elif aa<bb:cols.append((0,i+1))
            else:cols.append((1,j+1))
            cols.append((1,j))
            if ((i+start)%na) not in skip:
                ids=[];uv=[]
                for k,l in cols:
                    r=(a,b)[k]
                    ids.append(r[(l+start)%len(r)])
                    uv.append([lerp(x0,x1,l/len(r)),(y0,y1)[k]])
                self.face(ids,uv)
            if cols[1][0]==0:i+=1
            if cols[-2][0]==1:j+=1
    def cap(self,r,x0,x1,y,end,offset=(0,0,0),w=None,start=0):
        c=self.pt(np.mean([self.p[q] for q in r],axis=0)+offset,w or self.w[r[0]])
        for i in range(len(r)):
            self.face([r[(i+start)%len(r)],r[(i+1+start)%len(r)],c],
                [(lerp(x0,x1,i/len(r)),y),(lerp(x0,x1,(i+1)/len(r)),y),((x0+x1)/2,end)])
    def compact(self):
        used=sorted(set(i for f in self.f for i in f))
        ids={i:j for j,i in enumerate(used)}
        self.p=np.array([self.p[i] for i in used])
        self.w=[self.w[i] for i in used]
        self.f=[[ids[i] for i in f] for f in self.f]
        return self

def body():
    m=Skin();T=[]
    m.tag='coat'
    # The lateral windows carry the legs, split coat and sleeves.
    for i,(z,w,d,b,v) in enumerate([
        (288,134,94,103,133),(376,165,117,122,123),(453,141,109,99,111),
        (514,116,95,84,99),(578,120,97,87,85),(650,132,109,92,68),
        (744,159,101,90,47),(794,152,76,68,32),(824,61,64,51,21),
        (889,49,52,47,8)]):
        r=[]
        for j in range(16):
            a=j*tau/16;si=sin(a);c=cos(a)
            x=si*w;y=-(d if c>0 else b)*c;h=z
            if i<3:
                if abs(si)>.9:x*=1.018
                y+=7
                if c>.3:y-=16*si**2
                if i==0 and abs(si)>.9:x*=1.075
            if i in [4,5,6] and c>.5:y-=7*abs(sin(2*a))**2
            if i==3:h-=7*c**3
            if i==5 and abs(si)>.9:h+=5
            if i in (6,7):
                y-=9
                if i==7:h-=28*abs(si)**4
            if i>=8:
                y-=14+(i-8)*9
                if i==9:h-=18*max(c,0)**2
            wt=mix('hips','spine',clamp((h-428)/130)) if i<=4 else mix('spine','chest',clamp((h-564)/139))
            if i in (5,6,7):
                b0=[.13,.45,.55][i-5]*clamp((abs(x)-95)/50)
                wt={k:va*(1-b0) for k,va in wt.items()}
                wt['arm'+('R' if x<0 else 'L')]=b0
            if i==9:wt=mix('chest','neck1',.64)
            r.append(m.pt((x,y,h),wt))
        if i:
            omit=([0,1,2,13,14,15,4,5,6,9,10,11] if i<=2 else [3,4,11,12] if i in (6,7) else [])
            m.strip(T[-1],r,5,211,last,v,omit,8)
        T.append(r);last=v
    m.tag='seatcloth'
    m.cap(T[0],389,507,271,302,(0,0,0))
    # Exposed neck has a slight double bend and a keel beneath the chin.
    m.tag='neck';prev=T[-1]
    for i,(z,w,y,d,v) in enumerate([(890,39,-22,39,133),(962,35,-32,38,113),
        (1048,33,-35,36,88),(1115,35,-32,38,69),(1208,33,-39,39,42),(1270,37,-51,43,23)]):
        r=[]
        wt=mix('neck1','neck2',clamp((z-922)/115)) if z<1050 else mix('neck2','neck3',clamp((z-1080)/104))
        if i==5:wt=mix('neck3','head',.20)
        for j in range(10):
            a=j*tau/10;c=cos(a)
            r.append(m.pt((w*sin(a),y-(d+([0,4,5,4,10,3][i])*max(c,0)**7)*c,z-(17*max(c,0)**2 if i==0 else 0)),wt))
        if not i:m.strip(prev,r,5,211,8,5)
        else:m.strip(prev,r,427,507,last,v,start=5)
        prev=r;last=v
    Tn=prev
    # Skull, cheek planes, overhanging brow, temples and swept crown.
    m.tag='head';H=[]
    for i,(z,x,f,b,v) in enumerate([(1299,47,-141,-1,133),(1327,59,-152,9,117),
            (1359,68,-166,16,98),(1396,71,-163,20,75),(1421,74,-166,19,60),
            (1461,73,-152,11,35),(1488,48,-130,-12,15)]):
        r=[]
        for j in range(16):
            a=j*tau/16;c=cos(a);s=sin(a);k=min(j,16-j)
            xx=x*s;yy=(b+f)/2-(b-f)*c/2;h=z
            if i<=2:
                h+=13*max(-c,0)
                if i==0:h-=5*max(0,c)
            if i in (2,3,4):
                if k==0:yy-=[25,13,3][i-2];h+=3
                if k==1:yy+=[-2,4,-4][i-2]
                if k==2:yy-=[10,7,4][i-2]
                if k==3:yy-=6
                xx*=1+.12*c*c if c>0 else 1
            if i==6:h+=4*sin(a-.3);xx-=6
            wt=mix('neck3','head',.69+.23*max(0,c)) if i==0 else 'head'
            r.append(m.pt((xx,yy,h),wt))
        if i:
            omit=[14,15,0,1] if i<=2 else []
            if i in (2,3):omit+=[3,4,11,12]
            m.strip(H[-1],r,221,417,last,v,omit,8)
        else:m.tag='neck';m.strip(Tn[5:]+Tn[:5],r[8:]+r[:8],427,507,last,5);m.tag='head'
        H.append(r);last=v
    m.cap(r,221,417,last,5,(-7,0,1500-np.mean([m.p[q][2] for q in r])),start=8)
    for s,k in [(1,'L'),(-1,'R')]:
        # Ears raised from the side of the head.
        m.tag='ear'+k;ii=lambda j:(j*s)%16
        hole=[H[h][ii(j)] for h,j in [(1,3),(2,3),(3,3),(3,4),(3,5),(2,5),(1,5),(1,4)]]
        e=[m.pt((s*x,y,z),'head') for x,y,z in [(71,-86,1345),(85,-94,1363),(88,-87,1392),(88,-72,1399),(82,-61,1391),(82,-59,1369),(78,-65,1352),(76,-77,1338)]]
        xx=389 if s>0 else 453
        m.strip(hole,e,xx,xx+54,261,251);m.cap(e,xx,xx+54,251,240,(-2*s,0,0))
    # The circular outlet is continuous with the jaw.
    hole=[H[2][j%16] for j in (0,1,2)]+[H[1][2]]+[H[0][j%16] for j in (2,1,0,-1,-2)]+[H[1][14],H[2][14],H[2][15]]
    bell(m,hole)
    for sign,key in [(1,'L'),(-1,'R')]:
        def port(seq):return [T[h][(j*sign)%16] for h,j in seq]
        sleeve(m,port([(5,4),(5,3),(6,3),(7,3),(7,4),(7,5),(6,5),(5,5)]),sign,key)
        trouser(m,port([(2,0),(2,1),(2,2),(2,3),(1,3),(0,3),(0,2),(0,1),(0,0),(1,0)]),sign,key)
        tails(m,port([(0,4),(0,5),(0,6),(0,7),(1,7),(2,7),(2,6),(2,5),(2,4),(1,4)]),sign,key)
    return m.compact()

tilt=radians(22)
O=np.array([0,-165,1323]);D=np.array([0,-cos(tilt),-sin(tilt)]);U=np.array([0,-sin(tilt),cos(tilt)])
def bell(m,prev):
    m.tag='brass';last=335
    for i,(d,r,n,v,b) in enumerate([(30,30,12,344,0),(85,39,12,362,0),(193,55,16,386,.10),
            (283,78,20,406,.52),(344,113,20,421,.94),(385,161,20,436,1),
            (396,170,20,442,1),(400,153,20,448,1),
            (368,112,20,0,1),(310,67,20,0,.7),(133,20,12,0,0)]):
        wt=mix('horn','bell',b)
        if not i:wt=mix('head','horn',.67)
        ring=[]
        for j in range(n):
            a=j*tau/n
            p=O+D*d+r*(np.array([sin(a),0,0])+U*cos(a))
            ring.append(m.pt(p,wt))
        if i<=7:
            a0=len(prev)//2;b0=n//2
            m.strip(prev[a0:]+prev[:a0],ring[b0:]+ring[:b0],5,163,last,v)
        else:
            m.tag='bore'
            st=len(m.uv);m.strip(prev,ring,0,1,0,1)
            for uv in m.uv[st:]:
                for pt in uv:
                    a=pt[0]*tau;rad=lerp(rr,r,pt[1])*.46
                    pt[:]=[244.5+rad*sin(a),410-rad*cos(a)]
        prev=ring;last=v;rr=r
    st=len(m.uv);m.cap(ring,0,1,0,1,-D*24)
    for uv in m.uv[st:]:
        for pt in uv:
            a=pt[0]*tau;rad=(1-pt[1])*r*.46
            pt[:]=[244.5+rad*sin(a),410-rad*cos(a)]

def sleeve(m,prev,s,k):
    m.tag='sleeve'+k;ua='arm'+k;fa='fore'+k;ha='hand'+k
    x0=5 if k=='R' else 99
    last=143
    # Transverse / sagittal silhouette, tangent angle, longitudinal paint landmark.
    for i,(x,y,z,w,d,pitch,v,weight) in enumerate([
        (163,-14,716,42,64,4,163,ua),(167,-26,594,43,50,7,187,ua),
        (182,-45,546,44,50,22,199,mix(ua,fa,.15)),
        (188,-75,511,46,54,51,211,mix(ua,fa,.52)),
        (159,-131,495,50,49,83,224,mix(ua,fa,.94)),
        (119,-190,499,58,60,84,237,fa),(87,-279,499,59,61,84,257,fa),
        (84,-281,489,29,27,86,262,mix(fa,ha,.34)),
        (71,-325,465,38,23,75,272,ha),
        (61,-380,454,42,22,55,284,ha),
        (58,-425,429,40,18,29,294,ha),
        (55,-426,374,37,15,8,306,ha),
        (54,-424,353,31,12,1,311,ha)]):
        r=[];q=radians(pitch)
        for j in range(8):
            a=tau*j/8;c=-cos(a);h=sin(a)
            if i>=8:
                h=np.clip(h*1.21,-1,1)
                if j==0 and i<=10:c-=.23
            xx=x+w*c;yy=y-d*h*cos(q);zz=z+d*h*sin(q)
            if i<2:
                zz+=c*(4 if i==0 else 6)
                if j==0 and not i:xx+=28;zz-=63
                if not i and j in (1,7):zz-=27
            if i in (2,3,4):
                xx+=max(c,0)*[0,9,-5][i-2]
                if j in (2,3):zz+=5
            if 4<=i<=7:
                yy-=c*w*.34
                zz-=c*11
                if i==6:zz-=max(0,c)*10
            if 8<=i<=10:
                zz-=c*5
                yy-=c*5
            if i>=11:zz+=abs(c)**2*(9 if i==11 else 17)
            wt=weight
            if k=='R' and i>=9:
                wt=mix(ha,'fingersR',clamp((i-9)*.54)*clamp((-c+.16)*1.23))
            r.append(m.pt((xx*s,yy,zz),wt))
        m.strip(prev,r,x0,x0+84,last,v)
        last=v;prev=r
    m.cap(r,x0,x0+84,last,316,(0,0,-10),ha)

def trouser(m,prev,s,k):
    m.tag='leg'+k
    l='leg'+k;sh='shin'+k;f='foot'+k
    x0=193 if k=='R' else 291
    last=143
    for i,(x,y,z,w,d,pitch,v,weight) in enumerate([
        (77,-171,364,73,73,0,162,mix('hips',l,.8)),(69,-277,370,67,68,7,182,l),
        (66,-348,369,64,75,45,196,mix(l,sh,.51)),
        (63,-344,306,61,63,87,212,sh),
        (59,-331,213,54,56,90,230,sh),(54,-322,147,51,49,90,245,sh),
        (53,-326,123,47,55,90,252,sh),(54,-324,114,35,35,90,258,mix(sh,f,.46)),
        (55,-334,76,43,52,90,267,f),(60,-386,50,51,116,90,289,f),
        (61,-386,18,52,121,90,300,f),(61,-386,0,51,120,90,305,f)]):
        r=[];q=radians(pitch)
        for j in range(10):
            a=tau*(j-1.5)/10;si=sin(a);c=cos(a)
            xx=x+w*si;yy=y-d*c*sin(q);zz=z+d*c*cos(q)
            if i==2:
                zz-=8*max(c,0);yy-=6*max(c,0)
            if i==3 and c<0:zz+=14*c
            if i in (4,5,6):
                xx+=si*6*c
                zz+=(-12 if i==5 else 7)*si
            if i>=8:
                zz-=max(0,c)**2*(9 if i==8 else (12 if i==9 else 0))
                if i>=9:
                    xx=x+w*np.clip(si*1.32,-1,1)*(1+.13*c)+9*c
                    if i==9:zz+=9*max(-c,0)
            r.append(m.pt((xx*s,yy,zz),weight))
        m.strip(prev,r,x0,x0+88,last,v,start=7)
        last=v;prev=r
    m.cap(prev,x0,x0+88,last,316,start=7)
def tails(m,prev,s,k):
    m.tag='tail'+k
    x0=326 if s>0 else 421
    last=326
    # Folded-back lap of cloth. Twin falls make the arch over the seat rail.
    for i,station in enumerate([
        [(174,-77,284),(171,-12,286),(170,92,289),(139,138,290),(139,148,308),(156,155,370),(162,131,445),(178,55,458),(204,-95,407),(194,-132,328)],
        [(186,-96,181),(194,-4,180),(193,86,195),(183,145,208),(185,168,229),(203,177,238),(221,151,228),(219,57,261),(243,-90,275),(222,-144,241)],
        [(207,-79,67),(216,0,45),(220,84,57),(218,157,34),(235,201,6),(264,209,6),(261,133,47),(244,35,84),(272,-74,128),(263,-135,106)]
    ]):
        r=[m.pt((s*x,y,z+(11 if s<0 and i>0 else 0)),mix('hips','coat',(.56,.93,1)[i])) for x,y,z in station]
        val=[375,429,484][i];m.strip(prev,r,x0,x0+85,last,val)
        last=val;prev=r
    m.cap(r,x0,x0+85,last,507,(12*s,0,-37),'coat')

def stool():
    m=Skin();m.tag='board'
    # Mortised, single-surface stool. Four sockets on its underside.
    def vertex(*p):return m.pt(p,'root')
    xx=[-137,-94,94,137];yy=[-107,-68,61,100]
    base=[[vertex(x,y,243) for x in xx] for y in yy]
    def uv(i,j):return [389+i*39,142+j*9]
    for i in range(3):
        for j in range(3):
            if i!=1 and j!=1:continue
            corners=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            m.face([base[y][x] for x,y in corners],[uv(x,y) for x,y in corners])
    path=[(0,0),(1,0),(2,0),(3,0),(3,1),(3,2),(3,3),(2,3),(1,3),(0,3),(0,2),(0,1)]
    bottom=[base[j][i] for i,j in path];top=[vertex(1.03*xx[i],1.03*yy[j],286) for i,j in path]
    m.strip(bottom,top,389,507,190,179)
    m.cap(top,389,507,179,177) # top UV replaced
    for i,faces in enumerate(m.f[-12:]):
        m.uv[-12+i]=np.array([(448+float(m.p[q][0])*.36,215+float(m.p[q][1])*.107) for q in faces])
    m.tag='wood'
    def height(y):return 39+.15*y
    for index,(i,j) in enumerate([(0,0),(2,0),(0,2),(2,2)]):
        r=[base[j][i],base[j][i+1],base[j+1][i+1],base[j+1][i]]
        p=[]
        for h in r:
            x,y,z=m.p[h];y*=1.37
            p.append(vertex(x*1.16,y,0 if not i else height(y)+1))
        x0=5+index*43
        m.strip(r,p,x0,x0+33,458,500)
        m.cap(p,x0,x0+33,500,507)
    m.tag='shim'
    prev=None
    for i in range(2):
        r=[vertex(x,y,height(y) if i else 0) for x,y in [(95,-169),(186,-169),(186,179),(95,179)]]
        if i:m.strip(prev,r,177,316,496,501)
        m.cap(r,177,316,496+5*i,490+17*i)
        prev=r
    return m.compact()
