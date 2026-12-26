"""Cut and sew surface sections. The sleeve and the bodice share the same
armscye. Chart coordinates follow the tailoring, including the sloped joins."""
from rig import *
from hood import head,throat
from shoes import boot
from tailor import cloth as sew_rows,join
from math import copysign
def blend(a,b,t):
    t=np.clip(t,0,1)
    return {a:1-t,b:t}
def rounder(x,p=.84):return copysign(abs(x)**p,x)
class Skin:
    def __init__(self,name):
        self.name=name
        self.V=[];self.W=[];self.faces=[];self.maps=[];self.sizes={}
    def pt(self,p,w):
        self.V.append(np.array(p,float))
        self.W.append({w:1} if type(w)==str else {n:x for n,x in w.items() if x>1e-7})
        return len(self.V)-1
    def finish(self):
        # Omitted stations are construction guides, never loose mesh points.
        ids,tri=np.unique(self.faces,return_inverse=True)
        self.V=np.array(self.V)[ids]
        self.W=[self.W[i] for i in ids]
        self.faces=tri.reshape(-1,3).tolist()
        self.weights=np.array([[w.get(n,0) for n in bones] for w in self.W])
        assert abs(self.weights.sum(1)-1).max()<1e-5
        print(self.name,len(self.V),len(self.faces))
    def poly(self,name,idx,uv):
        for i in range(1,len(idx)-1):
            self.faces.append((idx[0],idx[i],idx[i+1]))
            self.maps.append((name,np.array([uv[0],uv[i],uv[i+1]])))
    cloth=sew_rows
    def cap(self,name,w,h,ring):
        self.sizes[name]=(w,h)
        uv=[(.5+.5*sin(j*2*pi/len(ring)),.5-.5*cos(j*2*pi/len(ring))) for j in range(len(ring))]
        # convex end grain
        self.poly(name,ring,uv)

def torso(m,arm):
    rings=[]
    for i,(z,w,f,b) in enumerate([
        (965,179,111,130),(1050,169,113,123),(1126,156,117,106),(1190,152,113,95),
        (1270,157,121,102),(1410,175,133,114),(1500,179,137,120),
        (1570,183,130,114),(1628,183,109,96),(1666,182,77,79),
        (1692,93,63,63),(1708,64,68,55),(1752,60,74,52),(1758,48,63,39),(1804,49,57,47)]):
        row=[]
        for j in range(20):
            t=j*pi/10
            u,d=sin(t),cos(t)
            x=w*rounder(u,.92);y=-(f if d>0 else b)*rounder(d,.77)
            zz=z
            if i==0:zz-=8*abs(d)**3
            if i in (2,3,4,5,6) and d>0:
                zz-=([0,15,37,63,18][i-2])*d**4
                y+=sin(4*t+z*.015)*7*d
            if 6<=i<=9:
                x*=1-[.17,.097,.063,-.004][i-6]*abs(u)**4
                zz+=[0,0,0,21][i-6]*(1-abs(u))
            if i==12:zz-=22*max(0,d)**10
            if i==13:zz-=21*max(0,d)**10
            if i==14:
                # The hood tapers into the high collar below the jaw strap.
                y-=11
                zz=1776-16*max(d,0)**4
            if i<=4:wt=blend('hips','spine',smooth((z-1100)/185))
            elif i<=9:
                q=smooth((abs(x)-59)/143)*[0,.15,.46,.77,.96][i-5]
                wt=blend('chest','shoulder'+('L' if x>0 else 'R'),q)
                if i==5:wt=blend('spine','chest',.64)
            else:wt=blend('chest','neck',smooth((z-1680)/75))
            if i in (0,1) and abs(x)<.01 and d>0:
                wt={'hips':.78,'legR':.11,'legL':.11}
            if i in (0,1) and abs(x)>0.01:
                wt=blend('hips','leg'+('R' if x<0 else 'L'),[.37,.1][i]*smooth(abs(x)/88))
            if i==14:wt=blend('neck','head',.44)
            if i in [7,8] and j in (4,5,6,14,15,16):row.append(None)
            else:row.append(m.pt((x,y,zz),wt))
        rings.append(row)
    offset=lambda a:a[-5:]+a[:-5]
    # The uninterrupted runs sit on the back, away from both armholes.
    # Change to shorter circuits on the narrow standing collar.
    collar=(1,3,7,9,11,13,15,17,19)
    m.cloth('coat',450,356,[offset(a) for a in rings],np.array([0,65,130,200,275,398,520,595,655,715,785,826,882,899,942])/942,
      lambda i,j:(6<=i<9 and (j%10 in (0,1,8,9))) or (i==2 and j<10),
      trim={2:(3,7),10:collar,11:collar,12:collar,13:collar,14:throat},
      longer=[(2,10,20),(4,9,21),(8,12,18)])
    for s,k in sides.items():
        # paired saddle loops along the shoulder opening
        def r(i,j):return rings[i][k*j%20]
        opening=[r(6,5),r(6,4),r(6,3),r(7,3),r(8,3),r(9,3),r(9,4),r(9,5),r(9,6),r(9,7),r(8,7),r(7,7),r(6,7),r(6,6)]
        if s=='R':
            opening=[arm.pt(m.V[q],m.W[q]) for q in opening]
        sleeve(arm if s=='R' else m,opening,s)
    head(m,rings[-1])
    legs(m,rings[0])
    apron(m,rings[3])
    weights(m)

def cutweight(z,d):
    width=100+176*smooth((.43-d)/1.0)
    return np.clip(.5+(575-z)/(2*width),0,1)
def legs(m,base):
    bridge=m.pt((0,0,895),'hips')
    for s,k in sides.items():
        rings=[[base[(j*k)%20] for j in range(11)]+[bridge]]
        leg,shin,foot='leg'+s,'shin'+s,'foot'+s
        pants=[(852,94,-2,81,91,101),(780,99,-4,76,89,94),(650,104,-11,67,81,73),
               (583,102,-16,72,69,78),(542,107,-8,66,68,62),(482,111,0,72,69,76),
               (438,112,3,54,61,67)]
        for i in range(17):
            row=[]
            for j in range(12):
                t=(j-2)*pi/6
                u,d=sin(t),cos(t)
                if i<7:
                    z,x,y,w,f,b=pants[i]
                    xx=x+w*rounder(u,.93)
                    yy=y-(f if d>0 else b)*rounder(d,.88)
                    zz=z
                    if i>=2:
                        zz+=sin(t*2+i*3.5)*(17 if i<=5 else 7)
                        yy+=7*cos(3*t+i)
                        if i<=5: yy-=14*max(0,-d)**3
                else:
                    xx,yy,zz=boot(i,j)
                    z=zz
                wt=blend('hips',leg,[.68,.96][i]) if i<2 else blend(leg,shin,cutweight(z,d))
                if i>9:wt=blend(shin,foot,smooth((168-z)/77))
                if yy< -127:wt=blend(foot,'toe'+s,smooth((-yy-127)/70))
                row.append(m.pt((xx*k,yy,zz),wt))
            rings.append(row)
        m.cloth('leg'+s,155,470,[a[-1:]+a[:-1] for a in rings],np.array([0,82,173,303,370,422,482,527,562,597,690,810,855,897,993,1036,1063,1092])/1092,
            # Lengthen the return at the heel and the long leather wraps.
            # Do not disturb the toe hinge or either heel-strike contact.
            trim={11:(3,5),12:(1,6),13:(6,),17:(6,)},
            longer=[(8,7,11),(9,1,6),(14,7,11),(16,7,13)])
        # Work across the sole in pairs so triangles flex at the toe joint.
        m.sizes['sole'+s]=(42,79)
        for loop in ((1,2,3),(0,1,3,4),(11,0,4),(10,11,4,6),(9,10,6,7),(9,7,8)):
            m.poly('sole'+s,[row[j] for j in loop],
                   [(.5+.5*sin(j*pi/6),.5-.5*cos(j*pi/6)) for j in loop])

def apron(m,base):
    # generous free edges on either side of the apron
    rings=[[base[i%20] for i in range(-5,6)]]
    for i,(z,w,f,d) in enumerate([(1128,175,145,9),(1040,203,180,24),(911,224,191,6),
                  (792,232,207,12),(659,236,192,0),(529,251,203,-9),(464,256,216,-17),(414,263,219,-25)]):
        a=[]
        for j in range(11):
            t=(j-5)*pi/10;u=sin(t);l=cos(t)
            x=w*rounder(u,.98)+3*sin(4*t+i)
            y=d-(f+d)*l**.69
            y+=(sin(t*8+i*.4)*12+cos(3*t+i)*11)*l
            if i<3:y-=9*l
            zz=z-l**4*[14,45,84,29,76,25,23,31][i]+u*[4,25,60,-53,30,-12,-19,-14][i]
            if i==7:zz+=[-32,16,-9,14,-33,-4,10,-12,1,13,-2][j]
            w1=smooth((1173-z)/196);lr=smooth((x+113)/226)
            wt={'apron1':w1*(1-lr),'apron2':w1*lr,'hips':1-w1}
            a.append(m.pt((x,y,zz),wt))
        rings.append(a)
    # Split the hem into irregular scallops so the abrasion has a silhouette.
    bottom=rings.pop()
    m.cloth('apron',343,365,rings,[0,.076,.19,.352,.50,.679,.832,.907],open=True,
        trim={1:(3,5,8),2:(3,8)},
        longer=[(6,0,6),(6,8,10)])
    for j in range(10):
        a,b=rings[-1][j:j+2];d,c=bottom[j:j+2]
        x=lerp(m.V[d],m.V[c],.48)
        x+=v(2,-7*cos(j*3),[7,-15,11,-19,15,-21,12,-7,-18,12][j])
        z=m.pt(x,{n:.52*m.W[d].get(n,0)+.48*m.W[c].get(n,0) for n in ['apron1','apron2']})
        p,q,r=j*.1,(j+1)*.1,(j+.48)*.1
        m.poly('apron',[a,b,z],[(p,.907),(q,.907),(r,1)])
        m.poly('apron',[a,z,d],[(p,.907),(r,1),(p,1)])
        m.poly('apron',[b,c,z],[(q,.907),(q,1),(r,1)])

def sleeve(m,opening,s):
    k=sides[s]
    R=s=='R'
    u,e,w=(A,E,W) if R else (AL,EL,WL)
    l=length(e-u);ll=length(w-e)
    a,b=unit(e-u),unit(w-e)
    rowset=[opening]
    dims=[(58,85,94),(119,91,92),(225,77,83),(359,92,85),(427,80,89),(496,86,82),
          (542,88,84),(627,75,78),(685,70,69),(750,77,73),(809,65,69),(899,82,82),
          (982,76,77),(1031,80,82),(1071,72,71),(1160,68,75),(1330,59,62),(1436,56,59),
          (1500,65,63),(1532,52,53),(1546,42,42),(1560,46,46),(1587,45,45),(1587,27,27)] if R else [
          (60,68,73),(122,68,72),(224,57,63),(279,67,74),(316,57,64),(l,70,72),
          (l+32,58,54),(l+46,72,66),(l+104,69,63),(l+115,43,47),(l+182,39,43),(l+252,26,31),(l+ll,25,28)]
    turn1=turn(-Z,a);turn2=turn(a,b)@turn1
    for i,(h,r,d) in enumerate(dims):
        row=[]
        for j in range(14):
            t=j*pi/7
            x,y=-cos(t),-sin(t)
            dh=0
            if R:
                if i in (4,5,6,7):dh=-(.4 if i==4 else .5 if i==7 else 1)*x*44
                if i in (12,13,14,15):dh=(.44 if i in (12,15) else 1)*x*42
                if i in (2,3,10,11,16,17,18,19):dh+=sin(2*t+i)*14
            elif i in (3,4,5,6,7,8):dh=sin(2*t+i)*9
            H=h+dh
            if R and i>20:
                wt='foreR'
            elif h<201:wt=blend('shoulder'+s,'arm'+s,smooth((h+24+16*x)/160))
            else:wt=blend('arm'+s,'fore'+s,smooth((h-l+(101 if R else 69))/(202 if R else 138)))
            if not R and 2<i<11:wt=blend('armL','foreL',np.clip(.5+(h-l)/295,0,1))
            if not R and i==12:wt=blend('foreL','handL',.46)
            g=smooth((h-l+124)/248)
            center=e+lerp(a,b,g)*(H-l)
            cross=r*x*k*X+d*y*Y
            vec=lerp(turn1@cross,turn2@cross,g)
            if R:
                outer=unit(a-b)
                inner=smooth((-vec@outer+5)/66)
                vec+=outer*(vec@outer)*g*(1-g)*(2.6-inner*1.6)
                if 240<h<1250:
                    width=105+inner*321
                    wt=blend('armR','foreR',np.clip(.5+(h-l)/(2*width),0,1))
                    center+=outer*(inner*22*smooth((250-abs(H-l))/181))
            if R and i in (8,9,10):
                center+=unit(a-b)*([-1,-12,4][i-8])*smooth((vec@unit(a-b)+10)/52)
            if i<20:vec*=1+.05*sin(t*3+h*.021)+.026*cos(t*5+i)
            p=center+vec
            if i<2:
                # bring underside down under the arm and crown out over it
                p+=v(k*11,0,16)*max(0,x)*(2-i)*.57
                q=e+a*(176-l)+turn1@cross
                p=lerp(p,lerp(m.V[opening[j]],q,[.34,.68][i]),smooth((.45-x)/.97))
            if R and i<3:p+=v(-[25,28,13][i]*max(0,-x)**1.35,0,0)
            if not R and i<3:p+=v([30,37,15][i]*max(0,-x)**1.4,0,0)
            row.append(m.pt(p,wt))
        rowset.append(row)
    coords=[0]+[h+98 for h,r,d in dims]
    if R:coords[-1]+=22
    # Full courses at the armholes, shoulder, elbows and wrists. Take the
    # long runs through the straight of the leather, including the inside
    # of its iron binding. Leave the two sloping needle lines in register.
    if R:
        trim={3:(1,4,6,9),4:(3,8,11),8:(4,7,12),
              15:(1,6,9),18:(2,),24:(1,3,5,9,11,13)}
        longer=[(6,10,24),(13,8,20),(16,2,5),(17,5,15),(22,0,14)]
    else:
        trim={3:(1,4,6,9),10:(1,6,11),11:(3,5,9,13)}
        longer=[]
    m.cloth('sleeve'+s,228 if R else 175,777 if R else 344,rowset,np.array(coords)/coords[-1],
            trim=trim,longer=longer)
    if not R:hand(m,row)

def hand(m,wrist):
    rows=[wrist]
    for i,(z,x,y,r,d) in enumerate([(974,295,-65,32,41),(933,298,-70,35,48)]):
        a=[]
        for j in range(14):
            t=j*pi/7
            xx=x-r*rounder(cos(t),.73)
            yy=y-d*rounder(sin(t),.72)
            zz=z
            if i==1:
                xx+=5
                zz-=10*max(0,-sin(t))
                if j in (1,2):xx-=5
            a.append(m.pt((xx,yy,zz),'handL'))
        rows.append(a)
    m.cloth('hand',117,54,rows,[0,.46,1])
    # adjacent webs, no individual joint solids
    for name,root,seq in [
        ('thumb',[a[q] for q in (0,1,2,3)],[(906,264,-105,14,15),(881,269,-110,12,13),(871,275,-111,8,9)]),
        ('index',[a[q] for q in (3,4,5,6,7)],[(910,318,-105,13,15),(865,320,-107,10.8,11.5),(822,324,-114,9.5,9.5),(813,322,-116,6.5,7.5)]),
        ('fingers',[a[q] for q in (7,8,9,10,11,12,13,0,3)],[(901,298,-53,31,31),(876,296,-57,29,30),(862,288,-60,22,26),(856,279,-60,12,21)])]:
        rows=[root]
        for i,(z,x,y,r,d) in enumerate(seq):
            row=[]
            for j in range(len(root)):
                t=j*2*pi/len(root)+dict(index=-.045,thumb=-1.67,fingers=2.27)[name]
                wt=blend('handL','fingerL' if name=='index' else 'fingersL',1 if i else .64)
                if name=='thumb':wt=blend('handL','fingerL',.3 if i==0 else .78)
                row.append(m.pt((x-r*cos(t),y-d*sin(t),z+(([0,6,10,9][i]*cos(t)+4*sin(t)) if name=='fingers' else 0)),wt))
            rows.append(row)
        m.cloth(name,dict(thumb=39,index=43,fingers=80)[name],dict(thumb=39,index=79,fingers=52)[name],rows,np.linspace(0,1,len(rows)))
        m.cap('end'+name,18,18,rows[-1])

def weights(m):
    for i,(x,z,y,rad) in enumerate([(-99,1547,-172,44),(-12,1528,-183,34),(56,1518,-169,26),(108,1510,-146,18)]):
        # Four rails at the suspension and a wider skirt. The shoulder and
        # bottom bevel are already turned into the paint on the large faces.
        name='mass'+str(i)
        m.sizes[name]=(112-i*16,69-i*8)
        n=8 if i<2 else 6
        row=None
        for j,(h,r,num,t) in enumerate([(0,.37,4,0),(.43,.26,4,.15),
                                          (.93,1,n,.327),(2.62,.963,n,1)]):
            ring=[]
            for k in range(num):
                a=k*2*pi/num
                radius=max(r*rad,8.5)
                dx=sin(a)*radius*(1.13 if num==6 else 1)
                dy=cos(a)*radius+([30,31,22,18][i] if j==0 else [19,15,12,10][i] if j==1 else 0)
                ring.append(m.pt((x+dx,y+dy,z-h*rad*1.24),'weights'))
            last=row
            row=[(ring[k%num],k/num,t) for k in range(num+1)]
            if last:join(m,name,last,row)
            if j in (0,3):
                size=16 if not j else 31-i*4
                m.cap('plug%d%d'%(i,-1 if j else 0),size,size,ring)

def iron(m):
    # Leave both sockets matched to the eight rails of the leader.
    # Eye with open sockets at the crown and heel of the forging
    rows=[]
    for j in range(12):
        t=j*pi/6
        out=X*sin(t)+Z*cos(t)
        ctr=W-Z*62+29*out
        a=[]
        for i in range(4):
            u=i*pi/2
            p=ctr+14*cos(u)*out-17*sin(u)*Y
            if i==0 and j in (0,6):a.append(None)
            else:a.append(m.pt(p,'hook'))
        rows.append(a)
    # close the torus without a coincident seam
    rows.append(rows[0])
    m.cloth('eye',47,118,[a[2:]+a[:2] for a in rows],np.arange(13)/12,lambda i,j:i in (0,5,6,11) and j in (1,2))
    first=[rows[7][0],rows[7][1],rows[6][1],rows[5][1],rows[5][0],rows[5][3],rows[6][3],rows[7][3]]
    path=[(0,99,19),(0,121,20),(-22,150,24),(-54,196,25),(-83,248,27),(-96,298,28),
          (-92,338,29),(-75,365,28),(-47,385,27),(-12,394,26),(22,390,23),
          (49,378,21),(73,353,19),(89,320,15),(97,278,9),(99,240,0)]
    ctr=[W+x*X-z*Z for x,z,r in path]
    # Match the inner and outer rails of the previous eight-sided forging.
    # Use the intervening facets for the white face and its dark return.
    rails=[0,1,3,4,5,7,8]
    a=[first];tvals=[0]
    distances=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ctr,axis=0),axis=1))]
    for j,p in enumerate(ctr[1:-1],1):
        if j==3:continue  # Straight part of the shank
        ax=unit(ctr[j+1]-ctr[j-1])
        right=np.cross(ax,Y)
        radius=path[j][2]
        row=[None]*8
        for k in rails[:-1]:
            t=pi*k/4
            if k%2:
                facet=.74*np.sign(cos(t))*right+.901*np.sign(sin(t))*Y
            else:
                facet=cos(t)*right
            row[k]=m.pt(p-radius*facet,'hook')
        a.append(row)
        tvals.append(distances[j]/distances[-1])
    m.cloth('iron',103,411,a,tvals,trim={i:(2,6) for i in range(1,len(a))})
    tip=m.pt(ctr[-1],'hook')
    for j,k in zip(rails,rails[1:]):
        m.poly('iron',[a[-1][j],a[-1][k%8],tip],[(j/8,tvals[-1]),(k/8,tvals[-1]),((j+k)/16,1)])
    # 100 mm leader, eight rails, fibres continue at all extension ratios
    rotD=turn(-Z,D)
    rings=[[m.pt(W+D*h+rotD@(9*(X*cos(t*pi/4)+Y*sin(t*pi/4))),'cord') for t in range(8)] for h in (-100,0)]
    m.cloth('cord',42,58,rings,[0,1])
    # Socket lip uses the very last cable loop. Its eight vertices lie
    # in the plane perpendicular to the cord, so there is no scale drift.
    lip=[rows[11][0],rows[11][1],rows[0][1],rows[1][1],rows[1][0],rows[1][3],rows[0][3],rows[11][3]]
    m.cloth('socket',42,22,[rings[-1][4:]+rings[-1][:4],lip],[0,1])
def build():
    m=Skin('body');arm=Skin('arm')
    torso(m,arm);iron(arm)
    for j,w in enumerate(arm.W):
        if "hook" in w:arm.V[j]=W+yaw(22)@(arm.V[j]-W)
    for a in (m,arm):a.finish()
    return [m,arm]
if __name__=='__main__':
    meshes=build()
    print(sum(len(m.faces) for m in meshes),sum((w+10)*(h+10) for m in meshes for w,h in m.sizes.values()))
    print(A,E,W)
