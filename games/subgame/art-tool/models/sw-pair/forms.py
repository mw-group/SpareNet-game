"""Pattern cutting in anatomical cross-sections. Coordinates are mm, hero's right/forward/up."""
from rig import *
from math import pi
TAU=2*pi
def wt(a,b,w):return {a:1-w,b:w}
class Figure:
    def __init__(self,L):
        self.L=L
        self.pre='l-' if L else 'h-'
        self.name='light' if L else 'heavy'
        self.scale=.956 if L else .9408
        self.x0=6 if L else 518
        self.V=[];self.W=[];self.faces=[];self.coords=[]
        self.box={'coat':(0,249,500,353),'portrait':(0,0,500,238),'aR':(0,613,117,347),'aL':(128,613,117,347),'bR':(256,613,116,347),'bL':(383,613,117,347)}
        self.rings={}
        self.caps=[]
        self.make()
    def vert(self,p,w):
        self.V.append(p*.001);self.W.append({n:x for n,x in w.items() if x>0})
        return len(self.V)-1
    def face(self,verts,uvs):
        self.faces.append(verts);self.coords.append([(self.x0+x,y+6) for x,y in uvs])
    def band(self,name,a,b,t0,t1,skip=()):
        x,y,w,h=self.box[name]
        N=len(a)
        for j in range(N):
            if j in skip:continue
            k=(j+1)%N
            left=x+w*j/N;right=x+w*(j+1)/N
            self.face([a[j],a[k],b[k],b[j]],[(left,y+t0*h),(right,y+t0*h),(right,y+t1*h),(left,y+t1*h)])
    def cap(self,r,center,rx,ry,shade):
        self.face(r,[(center+rx*sin(TAU*j/len(r)),993+ry*cos(TAU*j/len(r))) for j in range(len(r))])
        self.caps.append((center,rx,shade))
    def make(self):
        L=self.L
        coat=[]; self.rings['coat']=coat
        # From turnover at neck to distressed hem. Three rows at armhole.
        for i,(z,w,f,b,uv) in enumerate([
          (1538,54,57,52,0),(1511,59,63,61,.033),(1526,92,84,82,.067),
          (1485,146,96,96,.117),(1434,162,119,113,.182),(1374,165,127,122,.24),
          (1326,160,125,116,.29),(1165,140,106,104,.439),(1002,157,115,125,.585),
          (853,188,133,151,.714),(689,204,149,170,.855),(530,219,164,181,.965),(582,173,124,133,1.)]):
            ring=[]
            for j in range(20):
                a=(j-10)*pi/10;u=sin(a);d=cos(a)
                if not L:
                    if i<=2:w,f,b=[(72,74,72),(78,81,77),(109,103,98)][i]
                    if 3<=i<=9:w+=0 # shoulder allowance below
                x=u*w; y=(f if d>=0 else b)*d;zz=z
                if i<=2:
                    zz+=(-14 if not L else 0)+[2,-30,-68][i]*max(0,d)**5+([0,0,16][i])*max(0,-d)
                    y+= [18,14,8][i] if L else [33,27,18][i]
                    if i==2:
                        x+=np.sign(u)*8*max(d,0)
                        y+=32*max(0,d)**3
                elif i<=6:
                    x*=.92 if L else 1.06
                    y*=.91 if L else 1.05
                    zz+=max(0,d)**6*(-73 if i==3 else -45 if i==4 else -19 if i==5 else -4)
                    if i==3:zz+=(1 if L else -1)*13*abs(u)**4+10*max(0,-d)
                    if not L:y-=10*(1-d)
                else:
                    x*=.945 if L else 1.
                    if i>8:
                        wave=(i-8)/3
                        x+=wave*wave*(32*u-27*d+8 if L else -6*u)
                        y-=wave*wave*(41 if L else 6)
                        if i==11:
                            zz+=([19,73,36,85,6,107,64,104,42,71,132,55,60,15,71,21,86,51,59,90][j] if L else [0,-34,29,-19,58,6,-29,9,68,21,94,20,-4,41,0,-39,38,-10,15,-44][j])
                        if i==12:
                            x=u*171;y=d*(98 if L else 119)-(12 if L else 0);zz=607 if L else 563
                    if i<12:
                        delta=[-6,14,-19,11,-9,5,-6,14,-20,17,-22,12,-13,13,-12,9,7,-4,16,-17][j]*min(1,(i-6)/3)
                        x+=delta*u;y+=delta*d
                if 3<=i<=10:
                    y+=max(d,0)**12*10+4*sin(3*a+i)
                    if j==11:y+=12
                if i<3:W=wt('neck','chest',[.42,.9,.94][i])
                elif i<=6:
                    sh='shoulder'+('R' if x>0 else 'L')
                    W=wt('chest',sh,smooth((abs(x)-60)/92)*[.92,.8,.48,.18][i-3])
                elif i==7:W=wt('spine','chest',.16)
                elif i==8:W=wt('hips','spine',.16)
                else:
                    q=[.27,.7,.89,.93][i-9]
                    W={'hips':1-q,'leg'+('R' if x>0 else 'L'):q*(.38+.25*abs(u)),'skirtF' if d>0 else 'skirtB':q*(.62-.25*abs(u))}
                ring.append(self.vert(v(x,y,zz),W))
            if i:self.band('coat',coat[-1],ring,last,uv,[4,5,14,15] if 4<=i<=6 else [])
            coat.append(ring);last=uv
        self.head(coat[0])
        # legs bifurcate across a narrow arched inseam in shadow
        bridge=[self.vert(v(0,0,643 if L else 614),{'hips':.3,'legL':.35,'legR':.35})]
        for k,s in sides.items():
            self.arm(coat,k,s)
            self.leg(([coat[-1][(10+s*j)%20] for j in range(11)]+bridge),k,s)
    def head(self,neck):
        L=self.L;prev=neck;last=1; self.rings['head']=[]
        # sagittal profile: centre line, bridge, eye, zygoma, temple, side, back
        # y values include the forward set over the neck. Upper eyelid is the datum for the texture.
        rows=[
        (1560,54,[82,78,70,56,39,15,-48],.891),
        (1574,62,[126,121,103,71,42,15,-56],.827),
        (1600,67,[120,120,104,73,50,19,-71],.731),
        (1623,71,[119,119,105,78,55,19,-81],.653),
        (1636,74,[162,124,107,91,55,13,-87],.583),
        (1657,78,[145,121,118,106,65,11,-91],.514),
        (1685,78,[123,111,107,97,64,7,-92],.431),
        (1706,79,[131,127,129,108,65,6,-91],.356),
        (1743,83,[118,117,113,100,67,5,-88],.247),
        (1768,91,[105,102,99,82,58,7,-81],.181),
        (1790,89,[70,68,63,63,39,1,-70],.115),
        (1812,58,[41,39,34,32,21,-6,-49],.04),
        (1813,32,[19,17,13,8,0,-13,-33],0)] if L else [
        (1545,76,[109,105,96,77,56,31,-53],.921),
        (1562,83,[149,146,133,105,71,27,-64],.84),
        (1597,85,[144,144,125,103,74,27,-71],.735),
        (1620,83,[141,140,127,106,75,22,-76],.653),
        (1636,82,[171,157,133,112,76,21,-80],.582),
        (1655,83,[166,149,136,116,75,20,-87],.516),
        (1680,84,[143,126,124,103,76,18,-90],.426),
        (1703,86,[149,144,143,123,79,17,-90],.342),
        (1735,89,[136,135,128,109,74,13,-86],.225),
        (1759,91,[120,118,110,97,66,12,-78],.157),
        (1780,76,[98,96,87,73,56,12,-64],.084),
        (1796,53,[66,65,61,54,39,10,-42],.029),
        (1807,29,[38,36,32,26,18,8,-25],0)]
        for i,(z,w,ys,uv) in enumerate(rows):
            ring=[]
            for j in range(20):
                q=abs(j-10);s=np.sign(j-10)
                x=s*w*([0,.197,.465,.75,.944,1][q] if q<=5 else sin(pi*q/10))
                y=ys[q] if q<=5 else ys[5]+(ys[5]-ys[6])*cos(pi*q/10)
                zz=z
                if i<=2:zz+=([1,-12,-3][i] if L else [-3,-9,-1][i])*max(0,cos(pi*q/10))**6
                if i==4 and q==0:zz-=10 if L else 3
                if i==3 and q==1:y+=7
                if i==5 and q==3:y+=3
                if q==5 and 2<=i<=6:
                    x+=s*[0,18,24,23,0][i-2]
                    y-=[-1,3,9,13,5][i-2];zz+=[0,-11,0,9,8][i-2]
                if q>=6 and i<=4:
                    x*=.87 if L else 1.08
                    if not L:
                        zz+=(-12 if j%2 else 0)
                        y-=9
                if L and i>=8:
                    f=max(0,(q-2)/3);f=min(f,1)
                    puff=[0,8,9,6,3][i-8]*f
                    x+=s*puff*sin(pi*q/10);y+=puff*cos(pi*q/10)
                    if i==10 or i==11:
                        amp=([1,.02,.83,.09,1,.1,.94,0,.5,.1,.91,.01,.8,0,.91,.2,.8,.14,.85,0][(j+i-10)%20])
                        x+=s*(amp-.46)*36*f
                        y+=cos(q*pi/10)*amp*17
                        zz+=(amp-.48)*[30,42][i-10]+(j%3)*3
                    x+=max(0,i-9)*7; zz+=s*4+max(0,i-9)*2-13*f
                if not L and i>=7:
                    x+=s*(6 if i in (8,9) else 3)*sin(pi*q/10)
                    x+=max(0,i-9)*4
                    if i in (7,8) and q>=4:zz-=(j%2)*17
                if i>=8 and not L:zz-=5*abs(s)*sin(pi*q/10)
                if i<2:W=wt('neck','head',[.42,.96][i])
                else:W={'head':1}
                ring.append(self.vert(v(x,y,zz),W))
            self.band('portrait',prev,ring,last,uv)
            prev=ring;last=uv;self.rings['head'].append(ring)
        self.cap(ring,49,47,19,122)
    def arm(self,C,k,s):
        L=self.L;name='a'+k; self.rings[name]=[]
        # from armpit around the front, over the outside and back
        j=10+s*5
        prev=[C[6][j],C[6][j-s],C[5][j-s],C[4][j-s],C[3][j-s],C[3][j],C[3][j+s],C[4][j+s],C[5][j+s],C[6][j+s]]
        A,E=bones['arm'+k][1:];W=bones['fore'+k][2]
        axis=(E-A)/.315
        inward=v(-.642788*s,0,-.766044)
        last=0; cuff=(L==(s<0))
        for i,(dist,w,h,t) in enumerate([(86,72,74,.092),(179,58,63,.224),(270,66,66,.343),(314,53,57,.417),(355,78,72,.506),(412,63,65,.574),(450,65,62,.662),(472,37,36,.706),(499,27,27,.739),(563,47,46,.764),(599,47,46,.826),(612,31,34,.849),(635,37,42,.907),(677,40,44,.962),(711,28,38,1)]):
            ring=[]
            for j in range(10):
                a=j*pi/5;u=cos(a);d=sin(a)
                if i in (8,9) and not cuff:break
                D=dist
                rr=1 if L else 1.06
                if i<=6:
                    D+=[0,6,20,-14,-23,9,-12][i]*d*s+[0,0,-5,6,11,5,8][i]*u
                    rr+=.085*cos(a*4+i*1.3)+.046*sin(3*a)
                    if not L:D+=6
                if i>=7:rr=1.
                if i in (9,10) and not cuff:w=31;h=32
                center=(A+(E-A)*D/315 if D<315 else E+(W-E)*(D-315)/267)*1000
                p=center+(w*u*inward+h*d*Y)*rr
                if i==0:
                    p+=v(-11*s,0,4)
                    p=mix(p,self.V[prev[j]]*1000,.47*max(u,0))
                if i in (4,5,6) and not L:p+=inward*(10+6*max(0,u))
                if i>=12:
                    p+=inward*[6,15,23][i-12]
                    if j in (3,4):
                        p+=(-inward*15+Y*7)*[.78,1,0][i-12]
                    if i==14:p+=axis*(7*u-10*d*d-5)
                    if i==13:p+=axis*(6*u)
                if i<2:wt0=wt('shoulder'+k,'arm'+k,[.76,1][i])
                elif i<=5:wt0=wt('arm'+k,'fore'+k,[.04,.46,.92,1][i-2])
                elif i<=11:wt0=wt('fore'+k,'hand'+k,[0,0,0,.08,.12,.47][i-6])
                else:wt0=wt('hand'+k,'fingers'+k,[0,.26,.85][i-12])
                if cuff and i>=9 and i<=11:wt0={'hand'+k:1}
                if cuff and i==8:wt0=wt('fore'+k,'hand'+k,.07)
                ring.append(self.vert(p,wt0))
            if not ring:continue
            self.band(name,prev,ring,last,t)
            if i==13:
                # Turn two radial edges outward then bring the thumb over the first knuckle.
                idx=len(self.faces)-7
                old=self.faces.pop(idx);tex=np.array(self.coords.pop(idx))-[self.x0,6]
                new=[]
                for m,l in enumerate(old):
                    shift=axis*(14 if m<2 else 6)-inward*(10 if m<2 else 2)+Y*(15 if m in (0,3) else 14)
                    new.append(self.vert(1000*self.V[l]+shift,{'hand'+k:1}))
                inner=.55*tex+.45*tex.mean(0)
                for j in range(4):
                    r=(j+1)%4
                    self.face([old[j],old[r],new[r],new[j]],[tex[j],tex[r],inner[r],inner[j]])
                self.face(new,inner)
            last=t;prev=ring;self.rings[name].append(ring)
        cx=128 if s==1 else 189
        tip=self.vert(sum(self.V[ii] for ii in ring)*100+axis*13,{'fingers'+k:1})
        for j in range(10):
            self.face([ring[j],ring[(j+1)%10],tip],[(cx+24*sin(TAU*i/10),993+18*cos(TAU*i/10)) for i in (j,j+1)]+[(cx,993)])
        self.caps.append((cx,24,1))
    def leg(self,prev,k,s):
        name='b'+k;self.rings[name]=[]
        last=0
        for i,(z,x,y,w,f,b,t) in enumerate([
            (507,87,10,69,68,68,.11),(452,90,10,76,74,78,.197),(394,90,0,62,62,71,.282),
            (362,91,-4,70,63,69,.334),(286,90,-7,55,51,60,.462),(187,88,-8,41,39,46,.607),
            (106,87,-2,36,53,49,.72),(63,87,16,43,94,79,.80),(34,87,60,54,145,127,.923),(0,87,62,52,137,123,1)]):
            ring=[]
            for j in range(12):
                a=pi*j/6;u=sin(a);d=cos(a)
                xx=x+w*u;yy=y+(f if d>=0 else b)*d;zz=z
                if i<6:
                    zz+=u*[10,24,-12,-15,9,6][i]+d*[6,-6,13,7,-6,2][i]
                    xx+=u*5*cos(4*a+i)
                if i>6:
                    xx+=u*d*10-5*max(0,d)
                    if i==7:zz+=10*(1-d)
                    if i==8:zz-=9*max(d,0)
                if i<5:W=wt('leg'+k,'shin'+k,smooth((589-z)/148))
                else:
                    W=wt('shin'+k,'foot'+k,smooth((155-z)/89))
                    if yy>100:W=wt('foot'+k,'toe'+k,smooth((yy-100)/80))
                ring.append(self.vert(v(xx*s,yy,zz),W))
            self.band(name,prev,ring,last,t);last=t;prev=ring;self.rings[name].append(ring)
        self.cap(ring,288 if s==1 else 428,61,19,33)
