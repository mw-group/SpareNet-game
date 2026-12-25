"""Signe • forms and seam layout in metres. Rows run along bone and cloth contours."""
import bpy, bmesh, math, numpy as np
from math import cos,sin,pi,exp
import rig
P=[];W=[];F=[];UV=[];T=[]; boxes={}
def sat(t):return min(1,max(0,t))
def ease(x,a,b):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def blend(a,b,t):
    return {**{k:(1-t)*v for k,v in a.items() if k not in b},**{k:v*t+a.get(k,0)*(1-t) for k,v in b.items()}}
def point(pos,w):
    P.append(np.array(pos));W.append(w if isinstance(w,dict) else {w:1})
    return len(P)-1
def face(name,*verts):
    v,q=zip(*verts)
    assert len(set(v))==len(v)
    if len(v)==4:
        # pick diagonal with better balanced triangles
        a,b,c,d=[P[i] for i in v]
        if sum((a-c)**2)>sum((b-d)**2):
            verts=verts[1:]+verts[:1]
        face(name,*verts[:3]);face(name,verts[0],*verts[2:])
    else:
        F.append(v);UV.append(q);T.append(name)
def row(r,v,u=None,cyc=True):
    ids=r+[r[0]] if cyc else r
    if u is None:u=np.linspace(0,1,len(ids))
    return [(i,(t,v)) for i,t in zip(ids,u)]
def join(name,a,b,skip=None):
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        l=a[i+1][1][0] if i<len(a)-1 else 10
        r=b[j+1][1][0] if j<len(b)-1 else 10
        if a[0][1][0]>a[-1][1][0]:
            l=1-l if l<2 else 10
            r=1-r if r<2 else 10
        if abs(l-r)<.00001 or len(a)==len(b):
            if not skip or not skip(i):face(name,a[i],a[i+1],b[j+1],b[j])
            i+=1;j+=1
        elif l<r:face(name,a[i],a[i+1],b[j]);i+=1
        else:face(name,a[i],b[j+1],b[j]);j+=1
def disc(name,r):
    a=[(i,(.5+.494*cos(2*pi*k/len(r)),.5+.494*sin(2*pi*k/len(r)))) for k,i in enumerate(r)]
    while len(a)>3:
        face(name,a[0],a[1],a[-1]);a.pop(0)
        if len(a)>3:face(name,a[-2],a[-1],a[0]);a.pop()
    face(name,*a)
def trunk(x,y,z):
    s='L' if x<0 else 'R'
    w=blend({'hips':1},{'spine':1},ease(z,.62,.805))
    w=blend(w,{'chest':1},ease(z,.76,.972))
    w=blend(w,{'neck':1},ease(z,1.038,1.157)*ease(abs(x),.196,.086))
    w=blend(w,{'head':1},ease(z,1.10,1.192))
    if z<.645:
        t=ease(z,.50,.212)
        w=blend(w,{'leg'+s:1-t,'shin'+s:t}, ease(z,.65,.145)*(.44+.26*ease(abs(x),.0,.28)))
    if z>.856:
        w=blend(w,{'arm'+s:1},.49*ease(abs(x),.128,.224)*ease(z,.843,.944))
    return w
def body():
    global bottom,neck,holes
    holes={}
    # height, width, front and back depth, pleat amplitude, sample count, texture v
    skirt=[(.176,.423,.334,.346,.035,40,1),(.194,.422,.333,.343,.034,40,.962),(.316,.37,.311,.326,.030,40,.79),(.523,.328,.279,.313,.022,40,.51),(.65,.289,.25,.27,.013,32,.309),(.732,.245,.203,.217,.009,32,.166),(.781,.211,.163,.178,.009,24,.068),(.794,.221,.177,.184,.002,24,.042),(.824,.218,.177,.179,.001,24,0)]
    prev=None
    for j,(z,rx,fr,bk,amp,n,v) in enumerate(skirt):
        ring=[]
        for i in range(n):
            a=pi*(2*i/n-1)
            fold=cos(10*a+.6*sin(3*a)+z*2-.47)+.20*sin(6*a+.3)
            f=amp*fold*(.39+.61*ease(abs(a),.57,1.10))
            az=a+.014*sin(5*a)*ease(z,.78,.20)
            h=z+.013*(sin(3*a+.66)+.55*sin(6*a)-.30*fold)*ease(z,.70,.18)+.004*cos(3*a)*ease(z,.69,.81)
            x=(rx+f)*sin(az);y=-(fr if cos(a)>0 else bk)*cos(az)-f*cos(az)
            if abs(a)<.9:y-=.028*ease(z,.796,.597)*ease(z,.236,.55)
            if z<.84:x*=1-.056*ease(z,.35,.54)*ease(z,.88,.7)*ease(abs(x),.135,.26)
            ring.append(point([x,y,h],trunk(x,y,h)))
        if j==0:bottom=ring
        this=row(ring,v)
        if prev:join('skirt',prev,this)
        prev=this
    # sculpt shoulder saddle. The slots share a loop with each puffed sleeve.
    bands=[ring]
    bodice=[(.843,.205,.171,.161),(.875,.207,.201,.163),(.924,.225,.219,.17),(.982,.23,.208,.175),(1.039,.238,.183,.171),(1.085,.219,.151,.157),(1.108,.191,.139,.15),(1.132,.154,.123,.133),(1.143,.120,.106,.104),(1.163,.111,.106,.092)]
    for j,(z,rx,fr,bk) in enumerate(bodice):
        ring=[]
        for i in range(24):
            a=pi*(i/12-1);c=cos(a)
            h=z+(.008*c-.033*abs(sin(a))**3)*ease(z,.983,1.109)*ease(z,1.164,1.095)
            x=rx*sin(a)
            y=-(fr if c>0 else bk)*c
            if c>0:
                y+=.010*exp(-((x/.042)**2)-((z-.954)/.075)**2)
                y-=.018*exp(-((abs(x)-.111)/.071)**2-((z-.966)/.10)**2)
            if z>1.10:y-=.016*ease(z,1.10,1.16)
            if c>0:y-=.021*c*ease(z,.828,.896)*ease(z,1.069,.985)
            h+=.017*ease(abs(x),.125,.21)*ease(z,1.0,1.083)*ease(z,1.13,1.1)
            if z>=1.085:x*=1+.10*ease(z,1.17,1.068)
            if 2<j+1<6 and min(abs(i-6),abs(i-18))<2:ring.append(None)
            else:ring.append(point([x,y,h],trunk(x,y,h)))
        bands.append(ring)
    V=[1,.944,.857,.72,.571,.43,.303,.226,.147,.085,0]
    for k,(a,b) in enumerate(zip(bands,bands[1:])):
        # split UVs along the underarm from belt to armhole, above shoulder
        for side in (0,1):
            first=6+12*side
            def half(q):return [q[(i+first)%24] for i in range(13)]
            join(('bib','cross')[side],row(half(a),V[k],cyc=False),row(half(b),V[k+1],cyc=False),lambda i:2<=k<6 and (i<2 or i>=10))
    for s,idx in [(-1,6),(1,18)]:
        def b(j,i):return bands[j][idx+s*i]
        # clockwise around arm looking down from shoulder, starting at underarm
        r=[b(2,0),b(2,-1)]+[b(j,-2) for j in range(2,7)]+[b(6,i) for i in [-1,0,1]]+[b(j,2) for j in range(6,1,-1)]+[b(2,1)]
        holes[s]=r
    neck=bands[-1]
    print('torso',len(P))
def skull():
    # (horizontal, forward, down) in portrait units, from the chin up.
    # The cheek and brow rows curve around the orbit into the temple.
    def make(q):
        x,d,v=q
        z=1.64-v*.0006
        w=blend({'neck':1},{'head':1},.63+.37*ease(z,1.15,1.222))
        return point([x*.000625,-d*.00062,z],w)
    # half arcs from nose out to the sideburn
    faceRows=[
    [(0,253,805),(91,235,794),(160,183,761),(199,112,707)],
    [(0,325,763),(76,309,755),(151,264,726),(205,195,688),(234,109,656)],
    [(0,366,714),(66,350,709),(132,311,691),(188,260,657),(227,196,630),(253,113,611)],
    [(0,393,661),(69,377,654),(127,338,636),(187,291,609),(233,223,587),(262,122,569)],
    [(0,396,624),(62,381,615),(115,354,595),(168,329,572),(216,284,550),(250,214,544),(270,121,531)],
    [(0,381,581),(52,377,577),(98,359,566),(136,341,544),(184,339,527),(226,299,512),(256,226,502),(270,121,493)],
    [(0,387,555),(47,384,551),(91,367,540),(133,342,518),(169,350,502),(211,324,486),(246,264,469),(267,199,463),(272,129,454)],
    [(0,383,531),(48,373,529),(87,363,516),(128,357,494),(173,359,480),(218,326,456),(250,265,435),(265,201,419),(272,135,411)],
    [(0,378,510),(27,375,505),(58,361,498),(97,361,487),(145,366,468),(192,353,448),(229,312,422),(251,259,402),(265,197,380),(276,137,371)],
    [(0,415,485),(26,406,482),(49,392,488),(68,362,477),(103,358,458),(147,366,439),(184,342,421),(218,308,396),(243,259,370),(261,200,342),(275,130,325)],
    [(0,422,455),(30,414,458),(56,393,461),(71,362,454),(101,350,436),(141,355,417),(175,331,398),(204,305,375),(227,267,348),(248,218,316),(266,127,282)],
    [(0,408,430),(31,394,436),(54,361,434),(83,344,418),(128,335,402),(162,313,382),(190,286,352),(220,263,310),(243,216,266),(257,125,233)],
    [(0,358,408),(34,345,417),(56,325,409),(94,328,391),(134,315,377),(162,295,350),(186,280,310),(211,256,264),(231,214,224),(244,120,194)],
    [(0,324,384),(35,318,380),(63,316,372),(96,321,361),(136,305,342),(162,303,305),(187,291,262),(211,257,214),(234,166,165)],
    [(0,312,345),(46,301,345),(81,304,334),(118,309,318),(154,315,279),(181,296,222),(203,250,175),(219,159,134)],
    [(0,312,304),(60,316,296),(110,325,267),(156,314,226),(181,288,187),(196,224,147),(201,149,109)],
    [(0,305,257),(55,314,242),(106,317,225),(157,305,179),(178,252,139),(177,151,89)],
    [(0,288,217),(59,302,201),(104,308,182),(140,282,141),(153,224,109),(150,145,73)]]
    # cap the face along the swept hairline from the temples over the brow
    grid=[]
    for r in faceRows:
        h=[make(q) for q in r]
        grid.append([make((-x,d,v)) for x,d,v in r[:0:-1]]+h)
    def pair(q):return [make((-x,d,v)) for x,d,v in q[:0:-1]]+[make(p) for p in q]
    # Back contours from centre nape to the seam just behind each ear
    rear=[
      [(0,-156,749),(110,-127,735),(175,-63,716),(193,25,712)],
      [(0,-232,700),(127,-212,703),(208,-137,690),(239,-58,672),(232,26,653)],
      [(0,-319,665),(136,-299,678),(224,-240,694),(282,-159,681),(306,-81,643),(269,-27,608),(255,46,609)],
      [(0,-364,601),(165,-344,620),(279,-272,646),(340,-193,612),(353,-117,571),(274,-87,567)],
      [(0,-381,535),(151,-365,544),(261,-312,569),(332,-222,533),(383,-159,527),(386,-86,485),(292,-50,462)],
      [(0,-403,445),(150,-393,458),(273,-335,458),(357,-255,440),(397,-163,430),(394,-72,398),(351,4,410),(300,55,431)],
      [(0,-399,358),(137,-384,372),(265,-329,372),(353,-255,349),(388,-174,346),(396,-93,331),(374,19,342),(338,94,381)],
      [(0,-380,278),(153,-357,287),(276,-301,290),(351,-224,279),(382,-133,259),(376,-42,244),(350,63,260),(321,136,302)],
      [(0,-334,190),(149,-308,194),(252,-256,196),(325,-169,196),(348,-66,172),(334,39,171),(307,134,198)],
      [(0,-276,126),(154,-245,125),(244,-184,124),(292,-93,118),(298,-4,105),(278,92,117),(247,166,139)],
      [(0,-212,75),(127,-183,68),(203,-115,62),(240,-33,66),(236,61,73),(214,134,91)],
      [(0,-129,30),(107,-98,22),(166,-31,33),(171,62,40),(157,124,60)]]
    # generate the side transition using a pair of contour splines
    back=[pair(q) for q in rear]
    # nape -> crown arcs are connected from ear to ear across the back
    for i in range(len(back)):back[i].reverse()
    print('head grid',len(P))
    # parameterize a single strip over the face and the back of the head
    def seq(q,xx,v):return [(id,(t,v)) for id,t in zip(q,xx)]
    front=[]
    for k,r in enumerate(grid):
        j=np.linspace(-1,1,len(r))
        ux=.5+.176*j
        vy=[.922,.866,.81,.749,.701,.658,.613,.579,.545,.504,.466,.429,.39,.345,.293,.248,.204,.16][k]
        front.append(seq(r,ux,vy))
        if k:join('head',front[k-1],front[k])
    rearUV={}
    for s in [-1,1]:
        A=[r[0 if s<0 else -1] for r in front]
        B=[]
        for k,r in enumerate(back):
            h=len(r)//2
            arc=r[:h+1] if s==1 else r[-1:h-1:-1]
            q=seq(arc,.5+s*np.linspace(.247,.50,h+1),[.922,.856,.79,.704,.615,.54,.449,.36,.29,.214,.15,.102][k])
            if k:join('head',B[-1],q)
            B.append(q)
        rearUV[s]=B
        # cheek to temple gusset
        def joint(a,b,c,d):
            u=[(i,(v,.0)) for i,v in zip(range(a,b+1),np.linspace(0,1,b-a+1))]
            v=[(i,(t,.1)) for i,t in zip(range(c,d+1),np.linspace(0,1,d-c+1))]
            n=len(F);join('head',[(A[i][0],t) for i,t in u],[(B[i][0][0],t) for i,t in v])
            table=dict(A+[q[0] for q in B])
            for j in range(n,len(F)):UV[j]=tuple(table[idx] for idx in F[j])
        joint(0,2,0,2)
        joint(6,8,5,6)
        joint(8,10,6,7)
        joint(10,12,7,8)
        joint(12,14,8,9)
        joint(14,16,9,10)
        joint(16,17,10,11)
        # an attached, rounded helix, a rolled rim and a recessed concha
        outer=[A[k][0] for k in [2,3,4,5,6]]+[B[k][0][0] for k in [5,4,3,2]]
        mid=[];inner=[]
        ear=[(298,56,602),(305,80,570),(300,91,532),(311,93,483),(326,78,446),(343,38,444),(348,-3,478),(341,-15,546),(323,10,589)]
        for x,d,v in ear:
            mid.append(make((x*s,d,v)))
            inner.append(make(((321+.58*(x-315))*s,57+(d-45)*.58,519+(v-519)*.64)))
        center=make((s*289,47,520))
        def arc(r,l):
            return [(p,(.5+l*sin(2*pi*(i+.12)/9),.5+l*cos(2*pi*(i+.12)/9))) for i,p in enumerate(r)]
        name='ear'+str(s)
        a,b,c=arc(outer,.499),arc(mid,.321),arc(inner,.205)
        for i in range(9):
            face(name,a[i-1],a[i],b[i],b[i-1])
            face(name,b[i-1],b[i],c[i],c[i-1])
            face(name,c[i-1],c[i],(center,(.5,.5)))
    def end(k):
        return rearUV[-1][k][::-1]+front[k]+rearUV[1][k]
    # chin to collar
    join('head',row(neck,1),end(0))
    # crown: a rounded fabric cap and a sculpted crest over the forehead
    arc=end(-1)
    for i,q in enumerate([
        [(0,319,164),(60,333,145),(113,314,129),(146,257,83),(151,176,58),(144,101,41),(133,36,21),(90,-40,10),(0,-80,11)],
        [(0,305,107),(61,304,95),(103,251,66),(113,172,44),(93,92,24),(61,29,8),(0,-12,0)],
        [(0,243,58),(47,241,55),(64,175,31),(52,114,12),(0,64,2)]
    ]):
        r=pair(q[:-1])
        p=make(q[-1]);r=[p]+r
        b=row(r,[.078,.047,.02][i])
        join('head',arc,b)
        arc=b
    p=make((0,165,21))
    for a,b in zip(arc,arc[1:]):face('head',a,b,(p,(.5,0)))
    # Control cage for the brow, waves and temples. Each bank follows a different sweep.
    bang={
       7:[(244,232,435),(262,175,419),(276,117,411)],
       8:[(219,273,420),(246,207,405),(261,164,391),(283,117,370)],
       9:[(179,309,420),(211,267,396),(235,225,377),(258,192,366),(291,116,330)],
       10:[(170,300,400),(198,262,380),(235,255,358),(290,234,351),(314,132,289)],
       11:[(127,319,402),(156,291,380),(179,257,357),(230,304,340),(300,297,323),(334,153,235)],
       12:[(134,304,377),(156,274,353),(172,284,325),(229,343,299),(319,334,280),(348,179,197)],
       13:[(132,300,342),(155,278,316),(167,323,283),(221,376,248),(306,354,226)],
       14:[(116,303,318),(146,295,278),(169,356,228),(222,398,189),(277,353,174)],
       15:[(105,320,267),(144,311,222),(174,386,164),(221,396,131),(248,324,124)],
       16:[(105,316,221),(145,348,179),(165,406,106),(208,368,79),(213,275,79)],
       17:[(0,288,217),(62,310,200),(101,324,183),(121,375,135),(122,411,82),(164,368,50)]}
    plait={
       17:[(0,288,217),(59,302,201),(104,308,182),(140,282,141),(153,224,109),(150,145,73)],
       9:[(174,311,421),(208,265,396),(243,199,370),(280,182,337),(316,125,325)],
       10:[(170,299,397),(194,258,375),(225,219,342),(276,206,310),(315,134,283)],
       11:[(127,319,402),(156,291,380),(184,256,352),(209,236,310),(258,241,284),(294,152,237)],
       12:[(134,304,377),(156,274,353),(177,256,318),(202,267,276),(236,259,249),(276,164,200)],
       13:[(132,300,342),(157,279,312),(179,283,265),(212,291,211),(266,206,164)],
       14:[(116,303,318),(151,293,276),(167,299,230),(206,302,175),(241,212,129)],
       15:[(105,320,267),(139,311,222),(155,313,190),(189,302,143),(214,207,99)],
       16:[(105,316,221),(130,314,178),(160,311,141),(176,279,108),(182,180,77)]}
    for k,r in enumerate(grid):
        for s in [-1,1]:
            bank=plait.get(k,bang.get(k,[])) if s<0 else bang.get(k,[])
            for j,(h,d,v) in enumerate(bank[::-1]):
                p=r[j] if s<0 else r[-j-1]
                P[p]=np.array([s*h*.000625,-d*.00062,1.64-v*.0006])
    # Relax the crown into the temples.
    adjacent={}
    for tri,name in zip(F,T):
        if name=='head':
            for i in tri:adjacent.setdefault(i,set()).update(tri)

    for id in range(min(grid[0]),len(P)):
        x,d,v=P[id][0]/.000625,-P[id][1]/.00062,(1.64-P[id][2])/.0006
        if id>inner[-1]+1:
            t=ease(x,-75,85)*ease(d,72,235)
            d+=82*t
            v-=min(v*.49,t*52)
        if v>400:
            d-=ease(v,401,443)*ease(d,115,320)*(30+10*ease(abs(x),73,120))
            d+=10*ease(v,468,425)*ease(521,v+70,v+30)*ease(abs(x),89,25)
        if v>300:
            d+=10*exp(-((v-378)/44)**2-((abs(x)-94)/45)**2)
            d+=10*exp(-((v-353)/41)**2-(x/55)**2)
        P[id]=np.array([x*.000701,-d*.00062,1.64-v*.0006])
    for iteration in range(3):
        old=np.array(P)
        for i,nb in adjacent.items():
            x,y,z=P[i]
            tip=ease(z,1.38,1.47)*ease(-y,.034,.126)*ease(x,.173,.209)
            t=ease(z,1.385,1.503)*.71+ease(z,1.38,1.35)*ease(z,1.21,1.31)*ease(y,.026,.094)*.055
            if i>=min(grid[0]):
                P[i]+=t*(old[list(nb)].mean(0)-old[i])
                P[i]+=[.009*tip,-.005*tip,.003*tip]
    peak=max(p[2] for p in P)
    for i in range(min(grid[0]),len(P)):
        x,y,z=P[i]
        P[i][2]+=(1.64-peak)*ease(z,1.49,1.61)
        P[i][0]*=1+.065*ease(y,-.12,.02)*ease(z,1.15,1.27)
    # Bend the outer lock over the temple, then turn the point back up
    for i,x,d,v in [(647,305,119,348),(666,234,269,361),(667,312,233,337),
                    (668,349,202,299),(687,320,278,319),(688,365,235,264),
                    (706,317,310,271),(707,352,273,232),(725,290,319,211),
                    (894,325,154,212),(907,263,237,146)]:
        P[i]=np.array([x*.000701,-d*.00062,1.64-v*.0006])
    print('skull',len(P))
def sleeve(s):
    suf='L' if s<0 else 'R'
    arm,fore,hand=['arm'+suf,'fore'+suf,'hand'+suf]
    start=len(P)
    a=np.array([.637*s,0,-.771])
    b=np.array([.771*s,0,.637])
    c=np.array([0.,-1.,0.])
    orig=np.array([.2065*s,0.,1.02])
    # cuff with a turned-under edge, elbow fold, full forearm tapering to wrist
    data=[(.061,.123,.139,.026,14,.104),(.109,.123,.129,.018,12,.187),(.148,.098,.105,.013,12,.259),
          (.162,.121,.12,.013,12,.296),(.196,.119,.117,.013,12,.368),(.207,.084,.082,.012,12,.409),
          (.236,.082,.081,.013,10,.477),(.305,.084,.078,.015,10,.59),(.366,.069,.064,.01,10,.706),(.421,.052,.05,.008,10,.803)]
    def make(q):
        d,r,t,h,n,v=q
        w=blend({arm:1},{fore:1},ease(d,.092,.369))
        w=blend(w,{hand:1},ease(d,.366,.478))
        w=blend(w,{'chest':1},.28*ease(d,.146,.0))
        o=orig+d*a+h*b+max(0,d-.21)*.093*c
        ring=[]
        for i in range(n):
            theta=2*pi*i/n
            co=o-b*r*cos(theta)+c*t*sin(theta)
            co+=a*min(.024,d*.25)*cos(theta)*ease(d,.24,.04)
            # Lift the arm away from the waist enough to preserve the padding of the cuff
            inner=ease(cos(theta),-.22,.94)
            co[0]+=s*(.043*inner*ease(d,.29,.09)+.026*ease(d,.015,.15)+.018*ease(d,.26,.41))
            co[1]-=.014*ease(d,.19,.33)
            # sleeve crown and eased armhole
            co[0]+=s*(.020*inner*ease(d,.33,.168)+.008*ease(d,.339,.21))
            co[2]+=.015*ease(-cos(theta),-.29,.93)*ease(d,.147,.052)
            co[2]-=.019*inner*ease(d,.16,.08)
            # fold the top over, leave the elbow room to bend
            co[0]-=s*.023*ease(-cos(theta),.22,.99)*ease(d,.374,.246)*ease(d,.12,.206)
            co[2]-=.015*ease(-cos(theta),.22,.99)*ease(d,.374,.246)*ease(d,.12,.206)
            co[2]+=.016*ease(-cos(theta),-.6,.65)*ease(d,.238,.06)
            co[0]-=s*.030*ease(-cos(theta),.15,.92)*ease(d,.16,.06)
            ww=blend(w,{'chest':1},(.36+.19*cos(theta))*ease(d,.228,.024))
            ring.append(point(co,ww))
        return ring
    name='arm'+suf
    prev=row(holes[s],0)
    for q in data:
        r=make(q)
        u=row(r,q[-1])
        join(name,prev,u);prev=u
    # open palm fan, radial side extends into the thumb
    end=orig+.421*a+.008*b+.034*c+[s*.044,0,0]
    d=np.array([.345*s,-.107,-.933])
    # across palm toward the pinkie, from forward at -c toward back
    side=np.array([.394*s,.917,.041])
    out=np.array([.85*s,-.381,.35])
    def loc(h,x,y):
        return point(end+d*h+side*x+out*y,hand)
    # indices run medial to radial (thumb), dorsal, ulnar, palmar
    palm1=[(-.015,-.037),(-.041,-.032),(-.056,-.012),(-.055,.018),(-.036,.04),(-.003,.046),(.034,.039),(.058,.02),(.054,-.012),(.025,-.034)]
    palm2=[(-.015,-.036),(-.046,-.032),(-.068,-.009),(-.067,.018),(-.043,.039),(-.007,.043),(.035,.036),(.063,.017),(.064,-.011),(.031,-.031)]
    r1=[loc(.036,x,y) for x,y in palm1];r2=[loc(.072,x,y) for x,y in palm2]
    join(name,prev,row(r1,.884))
    join(name,row(r1,.884),row(r2,.95),lambda i:i in (0,1,2))
    # four finger roots share their interdigital borders
    high=[loc(.105-.008*abs(k-1.8),-.068+.034*k,.029-.004*abs(k-2)) for k in range(5)]
    low=[loc(.105-.008*abs(k-1.8),-.068+.034*k,-.026+.004*abs(k-2)) for k in range(5)]
    knuckle=low[1::-1]+high+low[:1:-1]
    join(name,row(r2,.95),row(knuckle,1))
    for k in range(4):
        base=[low[k],low[k+1],high[k+1],high[k]]
        finger='f'+suf+str(k)
        prev=row(base,0)
        x=-.051+.034*k
        length=[.084,.095,.086,.069][k]
        for t,delta,w,h in [(.39,-.004,.016,.021),(.82,-.018,.014,.017),(1,-.03,.010,.011)]:
            l=.098-.01*abs(k-1.5)+length*t
            r=[loc(l+.008*j*t,x*(1+.17*t)+i*w,delta+h*j) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            join(finger,prev,row(r,t*.91));prev=row(r,t*.91)
        face(finger,prev[0],prev[1],(r[2],(.25,1)),(r[3],(0,1)))
    # thumb, opposing the other digits
    r=r1[:4]+r2[3::-1]
    prev=row(r,0)
    for l,x,y,rad,t in [(.064,-.082,-.043,.025,.42),(.103,-.09,-.055,.024,.77),(.12,-.087,-.059,.016,.95)]:
        r=[]
        for k in range(6):
            a0=k*pi/3-.35
            X,Y=-cos(a0),sin(a0)
            r.append(loc(l+.32*rad*(X+Y),x+rad*(-.85*Y+.36*X),y+rad*(.85*X+.42*Y)))
        join('thumb'+suf,prev,row(r,t));prev=row(r,t)
    face('thumb'+suf,prev[0],prev[1],(r[4],(1/6,1)),(r[5],(0,1)))
    face('thumb'+suf,prev[1],prev[2],(r[3],(2/6,1)),(r[4],(1/6,1)))
    adj={}
    for f,nm in zip(F,T):
        if nm==name:
            for i in f:adj.setdefault(i,set()).update(f)
    for r in range(3):
        old=np.array(P)
        for j,nb in adj.items():
            if start<=j<start+38:
                P[j]+=(old[list(nb)].mean(0)-P[j])*(.76 if j<start+26 else .36)
            if j<start:
                x,y,z=P[j]
                P[j]+=(old[list(nb)].mean(0)-P[j])*.12
                P[j][2]+=.003*ease(z,1.01,1.065)
            if start+94<=j<start+124:
                P[j]+=(old[list(nb)].mean(0)-P[j])*.22
    # rounded shoulder cap and loose upper sleeve
    for i in range(start,start+38):
        x,y,z=P[i]
        f=ease(z,.92,1.018)
        P[i][0]+=s*f*.014
        P[i][2]+=f*(.028 if i>=start+14 else .009)
        P[i][1]*=1+.14*ease(z,.87,.947)
    for i in range(start+26,start+74):
        x,y,z=P[i]
        P[i][0]+=s*ease(z,.901,.99)*.009
    for i in range(start+104,start+210):
        x,y,z=P[i]
        off=ease(z,.693,.526)
        P[i][0]+=s*.011*off
        P[i][1]-=.018*off
    print('arm',len(P)-start)

def footwear():
    # deep inside of skirt funnels up to the boots. Split via the crotch seam.
    mid=point([0,.01,.325],{'hips':.5,'legR':.25,'legL':.25})
    start=len(P)
    for s in (-1,1):
        name='boot'+('L' if s<0 else 'R')
        suf=name[-1]
        rings=[]
        # front and heel lengths, top slopes down the vamp
        rows=[(0,.103,.227,.105,0,1),(.038,.105,.23,.102,0,.888),(.05,.098,.222,.093,0,.834),
              (.086,.098,.219,.093,0,.704),(.127,.091,.190,.087,.014,.576),(.156,.079,.112,.079,.01,.415),
              (.218,.086,.083,.084,0,.231),(.286,.082,.077,.079,0,0)]
        for j,(z,rx,fr,bk,d,v) in enumerate(rows):
            ring=[]
            w=blend({'foot'+suf:1},{'shin'+suf:1},ease(z,.054,.172))
            w=blend(w,{'leg'+suf:1},.28*ease(z,.23,.33))
            for i in range(10):
                a=(i-5)*.2*pi
                c=cos(a)
                x=rx*sin(a)*(1-.18*c**2+.10*c)
                y=(bk-fr)*.5-(fr+bk)*.5*c
                h=z-d*c+(.008 if j==0 and abs(c)<.33 else 0)
                co=[s*(.112+x-.125*y),y+.125*x,h]
                ring.append(point(co,w))
            if not j:disc('sole'+suf,ring)
            else:join(name,rings[-1],row(ring,v))
            rings.append(row(ring,v))
        # from back centre around the outside to front
        hem=[bottom[-s*i%40] for i in range(21)]
        # arch over middle and opening along hem
        inside=hem+[mid]
        join('under'+suf,row(inside,1,list(np.linspace(0,.70,21))+[.85,1]),row([ring[(1-i)%10] for i in range(10)],0))
    print('boots',len(P)-start)

def model(arm):
    me=bpy.data.meshes.new('body')
    me.from_pydata(P,[],F);me.update()
    obj=bpy.data.objects.new('body',me)
    bpy.context.collection.objects.link(obj)
    for b in arm.data.bones:obj.vertex_groups.new(name=b.name)
    for i,w in enumerate(W):
        for name,t in w.items():
            if t>.00001:obj.vertex_groups[name].add([i],t,'REPLACE')
    me.attributes.new('cloth','INT','FACE')
    me.uv_layers.new()
    for i,(name,coords) in enumerate(zip(T,UV)):
        val=list(boxes).index(name)
        me.attributes['cloth'].data[i].value=val
        x,y,u,v=boxes[name]
        for l,(a,b) in zip(me.polygons[i].loop_indices,coords):
            me.uv_layers.active.data[l].uv=((x+u*a)/1024,1-(y+v*b)/1024)
    bm=bmesh.new();bm.from_mesh(me)
    print('nonmanifold edges',len([e for e in bm.edges if not e.is_manifold]))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('volume',bm.calc_volume(signed=True))
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free();me.update()
    rig.bind(obj,arm)
    rig.action(arm,None,1)
    return obj
boxes={'head':(5,5,1014,383),'skirt':(5,398,1014,242),'bib':(5,650,305,151),'cross':(320,650,305,151),
       'armL':(635,650,187,222),'armR':(832,650,187,222),
       'bootL':(5,811,180,125),'bootR':(195,811,180,125),'ear-1':(385,811,82,89),'ear1':(477,811,82,89)}
for i,suf in enumerate(('L','R')):
    for k in range(4):boxes['f'+suf+str(k)]=(635+i*196+38*k,882,28,53)
    boxes['thumb'+suf]=(790+i*195,882,31,53)
    boxes['under'+suf]=(5+190*i,965,180,54)
    boxes['sole'+suf]=(568,810+65*i,55,55)

