import numpy as np
from math import pi,cos,sin,sqrt,radians
from collections import defaultdict,Counter
V=[]; W=[]; F=[]; charts={}; shell=[]
A=np.array
def unit(v):return v/np.linalg.norm(v)
def weight(a,b,t):return {a:1-t,b:t}
def vert(p,b='frame'):
    V.append(A(p,dtype=float));W.append({b:1} if type(b)==str else b)
    return len(V)-1
def tile(n,w,h):
    t=len(charts);charts[t]=(n,w,h)
    return t
def tri(t,ids,uv):
    if len(set(ids))==3:F.append([t,list(ids),A(uv,float)])
def quad(t,ids,uv,diag=None):
    if diag is None:
        a,b,c,d=[V[i] for i in ids];diag=np.dot(a-c,a-c)>np.dot(b-d,b-d)*1.07
    for js in ([(0,1,3),(3,1,2)] if diag else [(0,1,2),(0,2,3)]):
        tri(t,[ids[k] for k in js],[uv[k] for k in js])
def strip(t,rows,skip=None,vs=None,closed=True):
    n=len(rows[0]); m=n if closed else n-1
    if vs is None:vs=range(len(rows))
    for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
        for i in range(m):
            if skip and skip(i,j):continue
            a=(i+1)%n
            quad(t,[lo[i],lo[a],hi[a],hi[i]],[(i,vs[j]),(i+1,vs[j]),(i+1,vs[j+1]),(i,vs[j+1])])
def cap(n,r,d=30,h=None,uv=None):
    if uv is None:uv=[(cos(2*pi*i/len(r)),sin(2*pi*i/len(r))) for i in range(len(r))]
    t=tile(n,d,h or d)
    k=list(range(len(r)))
    while len(k)>2:
        def cost(i):
            a,b,c=[uv[k[u]] for u in (i-2,i-1,i)]
            turn=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
            return (turn<=1e-6,np.linalg.norm(V[r[k[i-2]]]-V[r[k[i]]]))
        i=min(range(len(k)),key=cost);js=[k[u] for u in (i-2,i-1,i)]
        tri(t,[r[l] for l in js],[uv[l] for l in js])
        del k[i-1]
def ellipse(c,x,y,n,b,ph=0,exp=1):
    def powf(q):return np.sign(q)*abs(q)**exp
    return [vert(A(c)+A(x)*powf(cos(2*pi*i/n+ph))+A(y)*powf(sin(2*pi*i/n+ph)),b) for i in range(n)]
def orient():
    ed=defaultdict(list); links=defaultdict(list)
    for j,(_,f,uv) in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]):ed[tuple(sorted((a,b)))].append((j,a<b))
    print('edges',Counter(map(len,ed.values())))
    for key,l in ed.items():
        if len(l)!=2:
            print('bad edge',key,[charts[F[t][0]][0] for t,h in l]);continue
        (a,b),(c,d)=l
        links[a].append((c,d==b));links[c].append((a,d==b))
    done={}
    for i in range(len(F)):
        if i in done:continue
        stack=[i];done[i]=False;part=[]
        while stack:
            e=stack.pop();part.append(e)
            for j,flip in links[e]:
                if j not in done:stack.append(j);done[j]=flip^done[e]
                else:assert done[j]==flip^done[e]
        def flip(e):
            F[e][1].reverse();F[e][2]=F[e][2][::-1].copy()
        for e in part:
            if done[e]:flip(e)
        pts=A(V)[[F[e][1] for e in part]]
        if np.linalg.det(pts).sum()<0:
            for e in part:flip(e)
        shell.append(part)
    print(len(V),'v',len(F),'tri',len(shell),'shells',len(charts),'tiles')
    print([(charts[F[part[0]][0]][0],len(part)) for part in shell])
def rider():
    # The two forks in the pattern are stitched into the same topology as the jacket.
    rows=[]
    for l,(y,z,w,h,angle,sw) in enumerate([
        (.330,1.018,.186,.153,12,.07),(.288,1.072,.176,.136,24,.3),
        (.239,1.133,.161,.122,37,.63),(.195,1.166,.165,.126,45,.87),
        (.133,1.205,.193,.139,48,1),(.066,1.257,.216,.152,49,1),
        (-.008,1.317,.222,.146,49,1),(-.062,1.364,.199,.122,48,1),
        (-.087,1.391,.113,.092,43,1),(-.106,1.411,.101,.091,35,1),
        (-.137,1.46,.084,.077,26,1),(-.172,1.526,.068,.064,24,1)]):
        ring=[]
        for i in range(16):
            t=i*pi/8
            x=w*sin(t);r=h*cos(t)
            if 3<=l<=8 and cos(t)>0:r+=.026*min(1,(l-3)*.65,(9-l)*.67)*min(1,cos(t)*1.75)
            p=[x,y+cos(radians(angle))*r,z+sin(radians(angle))*r]
            b=weight('hips','spine',sw)
            if l>=9:b=weight('spine','head',[.12,.55,1.][l-9])
            if l>=4 and l<=7 and i in (3,4,5,11,12,13):
                b=weight('spine','arm'+('R' if i<8 else 'L'),[.21,.39,.39,.24][l-4])
            ring.append(vert(p,b))
        rows.append(ring)
    strip(tile('jacket',285,218),[r[8:]+r[:8] for r in rows],lambda i,j:4<=j<=6 and i in [3,4,11,12])
    cap('collar',rows[-1],25)
    mid=vert((0,.318,.84),'hips')
    for s,side in [(-1,'L'),(1,'R')]:
        def v(x,y,z,b):return vert((s*x,y,z),b)
        th='thigh'+side; sh='shin'+side
        def hip(t):return weight('hips',th,t)
        def knee(t):return weight(th,sh,t)
        leg=[[rows[0][i*s] for i in range(9)]+[mid]]
        leg.append([v(*p,hip(t)) for p,t in zip([
            (.028,.447,.845),(.084,.413,.837),(.159,.394,.854),(.200,.388,.906),(.212,.356,.961),(.217,.269,1.006),(.166,.198,1.014),(.108,.158,.99),(.058,.178,.937),(.035,.261,.86)],
            [.18,.22,.28,.35,.35,.38,.42,.44,.44,.28])])
        # width, centre, top and bottom rails of bent legs
        def legrow(x,w,y,z,yt,zt,yb,zb,b,powr=1):
            rr=[]
            for i in range(10):
                a=(i-3.5)*pi/5
                d=sin(a);f=abs(d)**powr
                xx=x+w*np.sign(cos(a))*abs(cos(a))**powr
                yy=y*(1-f)+(yt if d>=0 else yb)*f
                zz=z*(1-f)+(zt if d>=0 else zb)*f
                rr.append(v(xx,yy,zz,b))
            leg.append(rr)
        legrow(.167,.109,.192,.925,.121,1.037,.233,.81,hip(.69))
        V[leg[-1][8]]=A((s*.094,.127,.947))
        V[leg[-1][9]]=A((s*.074,.183,.889))
        legrow(.201,.109,.089,.90,.06,1.006,.115,.799,hip(.97))
        legrow(.232,.09,-.021,.884,-.051,.973,.069,.795,knee(.08))
        legrow(.251,.096,-.082,.858,-.15,.934,.044,.788,knee(.295),.86)
        legrow(.251,.092,-.09,.817,-.177,.849,.032,.778,knee(.645),.86)
        legrow(.247,.086,-.045,.761,-.125,.742,.047,.765,knee(.87))
        legrow(.24,.079,.001,.711,-.065,.678,.075,.741,knee(.98))
        legrow(.234,.089,.043,.667,-.028,.63,.121,.704,sh,.84)
        legrow(.227,.079,.105,.606,.036,.564,.182,.64,sh,.88)
        legrow(.216,.061,.174,.52,.118,.488,.234,.539,sh,.86)
        legrow(.216,.068,.198,.476,.093,.465,.277,.507,sh,.77)
        legrow(.218,.075,.154,.45,.012,.457,.288,.474,sh,.62)
        legrow(.218,.078,.15,.418,-.005,.419,.289,.442,sh,.54)
        legrow(.218,.076,.15,.395,.002,.393,.285,.419,sh,.54)
        strip(tile('leg',154,304),leg,vs=None)
        cap('sole',leg[-1],43,72)
        ar='arm'+side;fo='fore'+side
        def elbow(t):return weight(ar,fo,t)
        def shoulder(t):return weight('spine',ar,t)
        sleeve=[[rows[j][i*s] for i,j in [(4,7),(3,7),(3,6),(3,5),(3,4),(4,4),(5,4),(5,5),(5,6),(5,7)]]]
        def armrow(c,x,y,b,e=1,hand=False):
            rr=[]
            for i in range(10):
                a=i*pi/5
                p=A(c)+A(x)*np.sign(cos(a))*abs(cos(a))**e+A(y)*np.sign(sin(a))*abs(sin(a))**e
                if hand and i==7:p+=A([-.014,.012,-.007])
                rr.append(v(*p,b))
            sleeve.append(rr)
        armrow((.22,-.031,1.302),(.068,-.066,.091),(.035,.098,.019),shoulder(.72))
        armrow((.268,-.063,1.278),(.08,-.061,.077),(.047,.092,-.007),shoulder(.91))
        armrow((.299,-.09,1.235),(.074,-.062,.06),(.049,.077,-.014),ar)
        armrow((.32,-.112,1.185),(.054,-.063,.052),(.058,.059,-.009),elbow(.08))
        armrow((.355,-.143,1.127),(.042,-.069,.051),(.066,.04,-.015),elbow(.235))
        armrow((.365,-.174,1.1),(.025,-.061,.052),(.081,.023,-.015),elbow(.59))
        armrow((.369,-.214,1.074),(.012,-.048,.062),(.079,.005,-.012),elbow(.81))
        armrow((.363,-.253,1.056),(.005,-.04,.076),(.082,-.015,-.012),elbow(.99),.83)
        armrow((.347,-.32,1.025),(0,-.029,.063),(.064,-.012,-.006),fo,.84)
        armrow((.337,-.369,1.005),(0,-.021,.051),(.054,-.01,-.001),fo,.8)
        armrow((.333,-.39,1.003),(0,-.016,.044),(.048,-.007,0),fo,.8)
        for j,k,p in [
            (1,0,(.258,-.088,1.392)),(1,1,(.265,-.017,1.407)),(1,2,(.269,.043,1.371)),(1,3,(.251,.099,1.29)),
            (1,4,(.221,.11,1.24)),(1,5,(.207,.067,1.19)),(1,6,(.199,.015,1.176)),(1,7,(.198,-.064,1.209)),
            (1,8,(.223,-.117,1.272)),(1,9,(.243,-.132,1.347)),
            (2,5,(.222,-.01,1.167)),(2,6,(.202,-.083,1.189)),(2,7,(.219,-.137,1.244))]:
            V[sleeve[j][k]]=A(p)*[s,1,1]
        t=tile('arm',159,270)
        strip(t,sleeve)
        # Wide leather cuffs flowing into the curled fingers. A ridge per digit across the fist.
        glove=[]
        for j,(yy,zz,dy,dz) in enumerate([(-.421,1.005,-.012,.046),(-.459,.997,-.019,.043),(-.48,.969,-.019,.013),(-.462,.942,-.012,-.009)]):
            rr=[]
            for i in range(16):
                k=min(i,16-i);sg=1 if i<8 else -1
                x=.335+sg*[0,.015,.03,.045,.06,.062,.055,.033,0][k]
                if k>=5 and sg<0:x-=[.011,.009,.006,0][k-5]
                r=[.91,1.04,.89,.98,.66,-.03,-.74,-.97,-1][k]
                yy1=yy+dy*r+(.005 if sg>0 else -.002)*k/4
                zz1=zz+dz*r
                if j==3 and k==3:zz1+=.004
                rr.append(v(x,yy1,zz1,fo))
            glove.append(rr)
        u1=[0,.47,.88,1.27,1.78,2.43,3.22,4.05,5,5.95,6.78,7.57,8.22,8.73,9.12,9.53,10]
        p,q=sleeve[-1],glove[0]
        k=l=0
        while l<16 or k<10:
            if k<10 and (l==16 or k+.5 < (u1[l]+u1[l+1])/2):
                tri(t,[p[k%10],p[(k+1)%10],q[l%16]],[(k,11),(k+1,11),(u1[l],12)])
                k+=1
            else:
                tri(t,[p[k%10],q[(l+1)%16],q[l%16]],[(k,11),(u1[l+1],12),(u1[l],12)])
                l+=1
        for j in range(3):
            for i in range(16):
                a=(i+1)%16
                quad(t,[glove[j][i],glove[j][a],glove[j+1][a],glove[j+1][i]],[(u1[i],12+j),(u1[i+1],12+j),(u1[i+1],13+j),(u1[i],13+j)])
        cap('palm',glove[-1],32,19)
    print('suit',len(F))
def helmet():
    # build the planes of the face from brow to chin. UV landmarks on the painted design.
    face=tile('face',155,140)
    ids=[]; uv=[]
    for j,(sy,ww,depth) in enumerate([(99,64,-.347),(121,66,-.36),(143,64,-.327),(155,61,-.331),(166,56,-.332),(188,46,-.332),(211,31,-.324)]):
        row=[];u=[]
        for i in range(9):
            k=i-4
            px=ww*[0,.2,.49,.78,1][abs(k)]*np.sign(k)
            py=sy
            if j==0:py+=.00235*px*px
            if j==1:py=[135,125,135,122,136,113,105,113,131][i]
            if j==2:py=145-abs(px)*.06
            if j==5:py-=abs(px)*.075
            if j==6:py-=.009*px**2
            y=depth+(.04 if j<5 else .029)*(px/65)**2
            if j in (0,1):y+=.01*(i-4)/4
            if j==1 and i in (0,8):y+=.019
            if j==1 and i in (2,4):y-=.022
            if j==4 and i==4:y-=.025
            if j==3 and i==4:y-=.012
            if j==2 and i in (2,6):y+=.009
            if j==6:y-=.01*cos(px/22)
            row.append(vert((px*.00159,y,1.548-(py-155)*.00146),'head'))
            u.append((249+px,py))
        ids.append(row);uv.append(u)
    for j in range(6):
        for i in range(8):
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            quad(face,[ids[r][c] for r,c in q],[uv[r][c] for r,c in q])
    rim=[*ids[0][4:],*[r[-1] for r in ids[1:]],*ids[-1][-2::-1],*[r[0] for r in ids[-2::-1]],*ids[0][1:4]]
    rings=[rim]
    for j in range(8):
        rr=[]
        for i,q in enumerate(rim):
            k=min(i,28-i);sg=1 if i<=14 else -1
            x,y,z=V[q]
            a=pi*k/14
            ex=sg*sin(a);ez=cos(a)
            if j==0:
                xx=x*1.075;zz=1.553+(z-1.553)*1.11
                yy=-.365+.057*(x/.108)**2-.007*ez**2
            elif j==1:
                xx=x*1.17;zz=1.553+(z-1.553)*1.225
                yy=-.369+.06*(x/.108)**2-.006*ez**2
            else:
                w,h,zc,yc=[(.136,.137,1.575,-.298),(.148,.153,1.590,-.224),(.145,.15,1.598,-.163),(.129,.132,1.604,-.101),(.091,.084,1.613,-.044),(.045,.04,1.616,-.021)][j-2]
                xx=ex*w;zz=zc+h*ez
                yy=yc
                if j==2:
                    xx=ex*.058+x*.72
                    yy+=.014*ez-.034*max(0,-ez)**2
                    zz-=.013*max(-ez,0)
                if j==3: yy+=.009*ez-.037*max(0,-ez)**2
                if j==4:yy-=.024*max(0,-ez)**2
            # raised crown spine
            if j>=2 and k==0:zz+=.00444140625
            rr.append(vert((xx,yy,zz),'head'))
        rings.append(rr)
    # Round out the upper lip above the forehead
    extra=[]
    for i,(i1,i2) in enumerate(zip(rings[2],rings[3])):
        a=pi*i/14
        p=(V[i1]+V[i2])*.5
        p[0]+=.004*sin(a)
        p[2]+=.009*cos(a)
        extra.append(vert(p,'head'))
    rings.insert(3,extra)
    strip(tile('helm',324,155),[r[14:]+r[:14] for r in rings],vs=[0,.48,1,1.5,2,3,4,5,6,6.6])
    cap('occiput',rings[-1],47)
    print('rider',len(F))
if __name__=='__main__':
    rider();helmet();orient()
