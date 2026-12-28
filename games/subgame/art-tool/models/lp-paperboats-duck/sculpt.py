"""Cage construction. Rings are stitched in anatomical order so the neck,
bill, wings, tail and crown are all branches of the very same skin."""
from math import sin, cos, pi, sqrt, exp
from collections import Counter
import numpy as np
TAU=2*pi

def smooth(x):
    x=max(min(x,1),0)
    return x*x*(3-2*x)

class Skin:
    def __init__(self):
        self.p=[]
        self.f=[]
        self.reg=[]
        self.w=[]
        self.seam=set()
        self.attr=[]
    def point(self,p,wt=0,bone='head',attr=(0,0)):
        n=len(self.p)
        self.p.append(tuple(p))
        self.w.append({bone:wt,'body':1-wt})
        self.attr.append(attr)
        return n
    def face(self,idx,reg):
        self.f.append(idx)
        self.reg.append(reg)
    def cut(self,*ids):
        for a,b in zip(ids,ids[1:]):self.seam.add(tuple(sorted((a,b))))
    def join(self,a,b,reg,skip=(),off=0):
        n,m=len(a),len(b)
        i=j=0
        while i<n or j<m:
            d=(i+1)*m-(j+1)*n
            f=[a[i%n]]
            t=i
            if d<=0:
                i+=1
                f.append(a[i%n])
            if d>=0:
                f.append(b[(j+1+off)%m])
                j+=1
            f.append(b[(j-(d>=0)+off)%m])
            if t not in skip:self.face(f,reg)
    def align(self,a,b,mapping,reg):
        # mapping holds corresponding feature points on b for each point on a
        for k,(i,j) in enumerate(zip(mapping,mapping[1:]+[len(b)])):
            l=a[k]
            r=a[(k+1)%len(a)]
            if i==j:self.face([l,r,b[i%len(b)]],reg)
            else:
                mid=(i+j-1)//2
                for n in range(i,j):
                    base=([l] if n<=mid else [])+([r] if n>=mid else [])
                    self.face(base+[b[(n+1)%len(b)],b[n]],reg)
    def fan(self,row,center,reg):
        for i,v in enumerate(row):self.face([row[i-1],v,center],reg)
    def compact(self):
        used=sorted(set(v for f in self.f for v in f))
        dic={v:i for i,v in enumerate(used)}
        self.f=[[dic[v] for v in f] for f in self.f]
        self.seam={(dic[a],dic[b]) for a,b in self.seam if a in dic and b in dic}
        for name in ['p','w','attr']:setattr(self,name,[getattr(self,name)[i] for i in used])
        print(len(used),'verts',sum(len(f)-2 for f in self.f),'tris', Counter(self.reg))
        return self

def duck():
    s=Skin()
    v=s.point
    # y, z of spine, half span, height, sweep of the section, edge count
    spine=[
        (-.821,.356,.224,.176,0,12),
        (-.738,.360,.353,.302,0,16),
        (-.613,.362,.463,.399,0,16),
        (-.445,.366,.552,.463,0,16),
        (-.273,.368,.612,.503,0,16),
        (-.115,.365,.640,.522,0,16),
        ( .058,.357,.648,.51862109375,0,16),
        ( .238,.349,.622,.49,0,16),
        ( .419,.344,.567,.444,0,16),
        ( .578,.351,.479,.377,0,16),
        ( .711,.396,.375,.303,-.018,16),
        ( .809,.483,.276,.216,-.031,12),
        ( .887,.594,.210,.140,-.056,12),
        ( .963,.709,.147,.088,-.065,10),
        (1.021,.832,.087,.045,-.049,8),
        (1.045,.910,.042,.018,-.023,6)]
    trunk=[]
    for i,(y,z,rx,rz,sl,n) in enumerate(spine):
        loop=[]
        for j in range(n):
            a=j*TAU/n
            d=cos(a)
            x=rx*sin(a)*(1-.048*d)
            h=z+rz*d
            if 6<=i<=12: h+=.009*sin(2*a)**2
            yy=y+sl*d
            loop.append(v((x,yy,h),smooth((yy-.491+(h-.5)*.115)/.454),'tail'))
        trunk.append(loop)
    breast=v((0,-.861,.351))
    s.fan(trunk[0],breast,'body')
    s.cut(trunk[0][3],breast,trunk[0][-3])
    for i,(a,b) in enumerate(zip(trunk,trunk[1:])):
        skip=([0,1,14,15] if 1<=i<=4 else [])+([2,3,12,13] if 4<=i<=5 else [])
        s.join(a,b,'body' if i<11 else 'tail',skip)
        s.cut(a[len(a)//2],b[len(b)//2])
        if i<11:
            for u in [1,-1]:s.cut(a[u*(len(a)//4)],b[u*(len(b)//4)])
    s.fan(trunk[-1],v((0,1.055,.943),1,'tail'),'tail')
    # Open the top of the chest under the head. Move the edges into
    # the submandibular hollow. The nearest wing corner shares one point.
    front=[(1,0),(1,1),(1,2),(2,2),(3,2),(4,2),(5,2),(5,1),(5,0)]
    neck=[]
    for k,(i,j) in enumerate(front+[(i,-j) for i,j in front[1:-1][::-1]]):
        x,y,h=[(0,-.759,.636),(.146,-.734,.625),(.241,-.675,.618),(.32,-.56,.65),
            (.368,-.427,.701),(.365,-.268,.754),(.282,-.152,.811),(.158,-.081,.856),(0,-.061,.866)][min(k,16-k)]
        p=trunk[i][j]
        s.p[p]=(x if k<=8 else -x,y,h)
        s.w[p]={'body':.89,'head':.11}
        neck.append(p)
    # Jaw and skull. Heights towards nape rise to clear sloping back.
    contours=[
      # count, yc, rx, ry, z front, z back, cheek fullness
      (16,-.434,.339,.325,.677,.876,0),
      (20,-.462,.372,.373,.722,.904,0),
      (24,-.482,.413,.413,.804,.946,.006),
      (24,-.492,.449,.44,.900,1.014,.013),
      (24,-.494,.463,.457,.992,1.101,.018),
      (24,-.491,.464,.46,1.083,1.188,.014),
      (24,-.482,.447,.445,1.201,1.28,.008),
      (24,-.474,.401,.409,1.331,1.376,0),
      (20,-.466,.317,.33,1.436,1.45,0),
      (16,-.458,.214,.232,1.504,1.503,0),
      (10,-.444,.121,.152,1.546,1.54,0)]
    head=[neck]
    for i,(n,y,rx,ry,z0,z1,puff) in enumerate(contours):
        row=[]
        for j in range(n):
            a=TAU*j/n
            z=z0+(z1-z0)*(.5-.5*cos(a))
            d=abs((a+pi)%TAU-pi)
            r=puff*exp(-((d-.91)/.45)**2)+.015*exp(-((d-.52)/.195)**2-((z-1.151)/.133)**2)
            x=(rx+r)*sin(a)
            yy=y-(ry+r)*cos(a)
            row.append(v((x,yy,z),[.32,.66,.915,1][min(i,3)]))
        skip=([0,1,22,23] if 3<=i<=7 else [])+([2,21] if 6<=i<=7 else [])
        s.join(head[-1],row,'neck' if i==0 else 'head',skip)
        s.cut(head[-1][len(head[-1])//2],row[n//2])
        if i==0:
            for j in row:s.attr[j]=(0,1)
        head.append(row)
    for side in [-1,1]:
        s.cut(*[r[side*round(len(r)/4)] for r in head[1:]])
    s.cut(*head[-2],head[-2][0])
    # Supporting arcs for the eye sockets, above the bill.
    bridge=v((0,-.928,1.219),1)
    for sign in [1,-1]:
        upper=[bridge,v((sign*.117,-.924,1.213),1),v((sign*.228,-.882,1.193),1)]
        cheek=v((sign*.24,-.894,1.098),1)
        for j in [0,1]:
            for a,b in (([head[7][sign*i] for i in range(3)],upper),
                    (upper,[head[8][sign*i] for i in range(3)])):
                s.face([a[j],a[j+1],b[j+1],b[j]],'head')
        a,b,c,d,e,f=head[6][2*sign],head[6][3*sign],head[7][2*sign],head[7][3*sign],head[8][2*sign],head[8][3*sign]
        s.face([a,b,cheek,c],'head')
        s.face([c,cheek,upper[2]],'head')
        s.face([cheek,b,d,upper[2]],'head')
        s.face([upper[2],d,f,e],'head')
    # Graft the upturned double lip with its concave, open smile.
    outline=[(7,0),(7,1),(7,2),(6,2),(5,2),(4,2),(3,2),(3,1),(3,0)]
    lips=[head[i][j] for i,j in outline+[(i,-j) for i,j in outline[1:-1][::-1]]]
    bill=[ # transverse stations from bridge to chin, on the positive half
       [(0,.956,1.115),(.089,.942,1.092),(.150,.928,1.036),(.205,.895,1.005),(.224,.869,.964),(.204,.867,.913),(.156,.866,.862),(.086,.89,.82),(0,.897,.807)],
       [(0,1.004,1.113),(.088,1.00,1.089),(.15,.982,1.036),(.205,.964,1.010),(.226,.935,.967),(.198,.928,.912),(.151,.932,.861),(.084,.953,.81),(0,.964,.797)],
       [(0,1.108,1.067),(.093,1.099,1.057),(.161,1.071,1.025),(.207,1.036,1.012),(.224,.981,.968),(.19,.96,.915),(.138,.992,.85),(.077,1.036,.808),(0,1.05,.796)],
       [(0,1.169,1.074),(.092,1.154,1.06),(.161,1.125,1.039),(.21,1.069,1.025),(.222,1.019,.972),(.18,.994,.913),(.133,1.037,.86),(.074,1.082,.83),(0,1.102,.823)],
       [(0,1.184,1.025),(.095,1.172,1.013),(.17,1.129,.993),(.212,1.067,.994),(.207,1.025,.956),(.164,.998,.929),(.121,1.033,.891),(.068,1.085,.871),(0,1.099,.866)],
       [(0,1.162,.989),(.094,1.151,.982),(.164,1.108,.967),(.195,1.047,.968),(.189,.993,.953),(.146,.97,.924),(.113,1.005,.9),(.063,1.048,.883),(0,1.063,.879)],
       [(0,1.071,.972),(.086,1.063,.967),(.139,1.031,.96),(.17,.984,.96),(.17,.951,.955),(.13,.957,.93),(.103,.971,.92),(.06,.989,.912),(0,1,.907)]]
    for i,path in enumerate(bill):
        row=[]
        for k in range(16):
            x,ny,z=path[min(k,16-k)]
            pos=(x if k<=8 else -x,-ny,z)
            param=((k if k<=8 else k-16),i)
            if i==0:
                p=lips[k]
                s.p[p]=pos
                s.attr[p]=param
                s.w[p]={'head':1}
            else:p=v(pos,1,'head',param)
            row.append(p)
        if i:
            s.join(lips,row,'bill' if i<=5 else 'mouth')
            s.cut(lips[4],row[4])
            s.cut(lips[-4],row[-4])
        lips=row
    s.fan(lips,v((0,-.948,.951),1,'head',(0,7)),'mouth')
    # Swept crown. The loop frames turn continuously over the hook.
    row=head[-1]
    for i,(x,y,z,w,l,ang,n) in enumerate([
        (.033,-.424,1.567,.102,.122,8,10),
        (.107,-.349,1.593,.078,.076,38,9),
        (.155,-.297,1.621,.066,.057,32,8),
        (.174,-.278,1.659,.047,.044,-6,7),
        (.158,-.296,1.694,.024,.02,-45,6)]):
        t=ang*pi/180
        loop=[]
        for j in range(n):
            a=TAU*j/n-pi*.25
            u=w*cos(a)
            f=l*sin(a)
            loop.append(v((x+.707*(u+f*cos(t)),y+.707*(-u+f*cos(t)),z-f*sin(t)),1,'head',(j/n,i+1)))
        s.join(row,loop,'crest')
        s.cut(row[len(row)//2],loop[n//2])
        row=loop
    s.fan(row,v((.125,-.323,1.71240234375),1,'head',(0,6)),'crest')
    # Wing outline from leading edge round the three primaries and back.
    # y, z, x at rolled feather edge
    edge=[
      (-.384,.510,.619),(-.366,.591,.604),(-.31,.665,.588),(-.213,.722,.582),
      (-.085,.738,.6),(.078,.709,.624),(.263,.644,.634),(.435,.610,.598),(.591,.613,.57),
      (.677,.607,.54),(.698,.579,.523),(.679,.529,.52),(.62,.481,.543),(.511,.435,.58),
      (.579,.423,.546),(.609,.387,.527),(.581,.332,.535),(.49,.28,.57),(.315,.244,.636),
      (.372,.207,.61),(.335,.171,.605),(.257,.151,.63),(.081,.153,.651),(-.097,.201,.666),
      (-.242,.28,.651),(-.34,.385,.633)]
    for side,bone in [(1,'wingR'),(-1,'wingL')]:
        def wp(x,y,z,weight,d):
            return v((x*side,y,z),weight,bone,(d,0))
        opening=[(4,3),(4,2),(5,2),(6,2),(6,3),(6,4),(5,4),(4,4)]
        row=[trunk[i][side*j] for i,j in opening]
        for k,(x,y,z) in enumerate([(.555,-.268,.56),(.365,-.268,.754),
               (.455,-.121,.694),(.52,.032,.652),(.596,.072,.547),(.633,.013,.443),(.627,-.119,.429),(.594,-.247,.458)]):
            if k==1:continue
            p=row[k]
            s.p[p]=(side*x,y,z)
            wt=[.10,0,.05,.055,.09,.12,.14,.123][k]
            s.w[p]={bone:wt,'body':1-wt}
        # Shoulder fold / undersurface
        loop=[]
        for x,y,z,wt in [(.601,-.26,.541,.33),(.55,-.219,.623,.24),(.519,-.116,.665,.187),
             (.556,-.011,.631,.185),(.626,.06,.536,.31),(.666,.012,.421,.438),
             (.658,-.121,.412,.46),(.632,-.238,.449,.404)]:
            loop.append(wp(x,y,z,wt,-3))
        s.cut(row[0],loop[0])
        s.join(row,loop,'axilla')
        row=loop
        loop=[]
        for x,y,z,wt in [(.617,-.299,.531,.611),(.594,-.263,.61,.48),(.568,-.204,.65,.38),
              (.557,-.10,.68,.333),(.587,.008,.649,.324),(.627,.132,.583,.42),(.635,.248,.503,.52),(.625,.339,.436,.75),(.662,.255,.415,.71),
              (.677,.165,.363,.722),(.687,.03,.34,.782),(.679,-.113,.33,.776),
              (.658,-.224,.372,.763),(.64,-.273,.445,.68)]:
            loop.append(wp(x,y,z,wt,-2))
        s.cut(row[0],loop[0])
        s.align(row,loop,[0,2,3,4,6,9,11,12],'inside')
        row=loop
        loop=[]
        for x,y,z,wt in [
              (.612,-.347,.519,.91),(.601,-.332,.581,.865),(.584,-.289,.642,.702),
              (.566,-.208,.692,.57),(.578,-.09,.705,.511),(.614,.062,.668,.514),(.628,.235,.607,.61),
              (.596,.401,.561,.805),(.543,.563,.563,.94),(.517,.638,.565,.982),(.55,.572,.486,.997),
              (.60,.454,.432,.997),(.549,.554,.383,1),(.578,.448,.316,1),(.63,.283,.262,1),
              (.628,.304,.202,1),(.647,.201,.198,1),(.655,.052,.203,1),(.658,-.094,.237,1),
              (.648,-.218,.308,.982),(.634,-.304,.407,.964)]:
            loop.append(wp(x,y,z,wt,-1))
        s.cut(row[0],loop[0])
        s.align(row,loop,[0,1,3,4,5,6,7,11,13,15,17,18,19,20],'inside')
        row=loop
        for k in (0,1,2,3):
            loop=[]
            choices=list(range(26)) if k<2 else ([0,2,3,4,5,6,7,9,11,13,15,17,18,20,22,23,24,25] if k==2 else [0,3,5,7,11,15,18,22,24])
            for j in choices:
                y,z,x=edge[j]
                if k>0:
                    a=(.913,.695,.388)[k-1]
                    if j in [13,18] and k==1:a=.971
                    y=a*y+(1-a)*.046
                    z=a*z+(1-a)*.449
                    x=x*a+(1-a)*.70+(.060,.100,.082)[k-1]*(.65+.35*smooth((.69-y)/.45))
                    if k==1 and j==13: z+=.013
                    if k==1 and j==14: z-=.009
                    if k==1 and j==18: z+=.009
                    if k==1 and j==19: z-=.012
                wt=1-(.304 if k==0 else .124 if k==1 else 0)*smooth((z-.475)/.217)*(1-smooth((y-.09)/.41))
                loop.append(wp(x,y,z,wt,k))
            if k==0:s.cut(row[0],loop[0])
            if k==0:s.align(row,loop,[0,1,2,3,4,5,6,7,8,10,12,13,15,17,18,19,21,22,23,24,25],'inside')
            if k==1:s.join(row,loop,'outer')
            if k==2:s.align(loop,row,choices,'outer')
            if k==3:s.align(loop,row,[0,2,4,6,8,10,12,14,16],'outer')
            row=loop
        s.fan(row,wp(.788,.045,.459,1,4),'outer')
    return s.compact()

def wake():
    s=Skin()
    loops=[]
    for r,h,t in [(.82,.0322265625,0),(.98,.01220703125,1)]:
        loops.append([s.point((r*sin(i*TAU/32),-r*cos(i*TAU/32),h),1,'low',(i,t)) for i in range(32)])
    s.join(*loops,'wake')
    return s.compact()
if __name__=='__main__':duck();wake()
