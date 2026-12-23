from math import *
import numpy as np
from collections import Counter
from inspect_ref import read
def unit(x): return x/np.linalg.norm(x)
class Clay:
    def __init__(self,name,limit):
        self.name='m3-'+name
        self.P=[];self.F=[];self.T=[];self.limit=limit
    def pt(self,*p):
        self.P.append(np.array(p[0] if len(p)==1 else p,dtype=float))
        return len(self.P)-1
    def put(self,indices,uv):
        assert len(indices)==len(uv)==3 and len(set(indices))==3
        self.F.append(tuple(indices));self.T.append(np.array(uv))
    def quad(self,f,t):
        a,b,c,d=[self.P[i] for i in f]
        for idx in ([(0,1,2),(2,3,0)] if (a-c)@(a-c)<(b-d)@(b-d) else [(1,2,3),(3,0,1)]):
            self.put([f[i] for i in idx],[t[i] for i in idx])
    def belt(self,A,B,f):
        n=len(A)
        for i in range(n):
            j=(i+1)%n
            self.quad([A[i],A[j],B[j],B[i]],f(i))
    def cap(self,R,uv,center=None):
        if center is not None:
            for i,k in enumerate(R):
                t=[R[i-1],k,center]
                self.put(t,[uv(p) for p in t])
        else:
            r=R[:]
            while len(r)>2:
                tri=[r[-1],r[0],r[1]]
                self.put(tri,[uv(p) for p in tri])
                r=r[1:]
                r=r[-1:]+r[:-1] if len(r)%2 else r
    def measure(self):
        P=np.array(self.P);F=np.array(self.F);uv=np.array(self.T)
        assert len(self.F)<=self.limit
        V=P[F];A=V[:,1]-V[:,0];B=V[:,2]-V[:,0]
        S=np.linalg.norm(np.cross(A,B),axis=1)
        T=abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
        D=np.sqrt(T/S)
        edges=Counter((int(a),int(b)) for f in F for a,b in zip(f,np.roll(f,1)))
        bound=[(a,b) for a,b in list(edges) if not edges[b,a]]
        assert max(edges.values())==1 and min(S)>1e-6
        assert not bound or np.allclose(P[np.array(bound),2],P[:,2].min())
        links=[]
        for f in F:
            s=set(f)
            for old in links.copy():
                if s&old:links.remove(old);s|=old
            links.append(s)
        self.components=len(links); self.density=D;self.bounds=P.min(0),P.max(0)
        ref=read('refs/'+self.name.replace('-far','')+'.glb')[0]
        self.delta=np.ptp(P,axis=0)/np.ptp(ref,axis=0)-1
        print(self.name,len(F),'shells',len(links),'bounds',P.min(0).round(3),P.max(0).round(3),'delta %',(100*self.delta).round(1),'density',round(min(D),1),'under',np.sum(D<70))
        return self

# The swept lips and saddles each have their own axis, inclination and UV height
# z, center x/y, radii x/y, axial twist, band tilt, vertical coordinate
strata={
'a':[
 (-1.2,.20,.09,1.72,1.65,0,0,451),
 (-.04,.2,.08,1.72,1.70,.02,.035,591),
 (.59,.11,.15,1.4,1.39,.10,.14,509),
 (1.11,-.02,.1,1.17,1.27,.15,.18,429),
 (1.64,-.16,.04,1.00,1.10,.08,.115,220),
 (2.01,-.15,-.05,1.19,1.22,.01,.12,150),
 (2.37,-.13,-.2,1.39,1.43,-.12,.13,95),
 (2.94,-.08,-.22,1.29,1.43,-.09,.093,43),
 (3.19,-.045,-.22,1.08,1.22,-.08,.02,10)],
'b':[
 (-1.2,.04,-.38,2.75,2.75,0,0,468),
 (-.04,-.02,-.37,2.71,2.71,.02,.04,591),
 (.84,-.28,-.12,2.42,2.32,.11,.08,520),
 (1.99,.05,.23,2.82,2.67,.04,.16,414),
 (2.68,.15,.30,2.73,2.34,-.02,.22,356),
 (3.57,.29,.27,2.19,1.99,-.07,.24,270),
 (4.29,.04,-.03,1.81,1.81,-.14,.19,198),
 (4.84,-.25,-.20,2.06,2.13,-.18,.24,137),
 (5.35,-.52,-.40,2.45,2.4,-.13,.21,86),
 (6.06,-.44,-.41,2.29,2.34,-.08,.126,37),
 (6.395,-.39,-.41,1.98,2.01,-.07,.018,9)],
'c':[
 (-1.2,-.12,.05,1.03,.92,0,0,458),
 (.00,-.08,0,1.115,1.02,.05,.035,591),
 (.419,.00,.01,1.11,.98,.052,.046,535),
 (.625,.03,.01,.962,.914,.011,.068,485),
 (1.046,.025,-.02,1.077,1.029,.044,.067,433),
 (1.287,.01,-.015,.922,.866,.063,.024,350)]}
def stack(key):
    n,limit,offset={'a':(10,170,.11),'b':(12,300,-.07),'c':(8,80,.15)}[key]
    m=Clay('stack-'+key,limit)
    rings=[]
    for j,(z,x,y,w,d,r,k,v) in enumerate(strata[key]):
        R=[]
        count=([4,7][j] if j<2 and key=="c" else n)
        for i in range(count):
            t=tau*i/count+offset+r+.04*sin(5*i+.5*j)
            swell=1+.046*cos(3*t-.37*j+.5)+.035*cos(5*t+.31*j)+.017*sin(4*t+1.1*j)
            f=k*(.70*cos(2*t+1.6-.3*j)+.86*sin(t-.7)+.4*sin(4*t-.7*j))
            R.append(m.pt(x+w*cos(t)*swell,y+d*sin(t)*swell,z+f))
        if j:
            def uv(i):
                cols=6 if key=='b' else n
                a=i%cols
                u=lambda q: 9+776*q/cols
                p,q=u(a),u(a+1)
                if key=='c':p,q=794-p,794-q
                b=strata[key][j-1][-1]
                return [(p,b),(q,b),(q,v),(p,v)]
            if len(rings[-1])!=count:
                b=strata[key][j-1][-1]
                A=rings[-1]
                i=k=0
                prev=len(A)
                while i<prev or k<count:
                    f=[A[i%prev],R[k%count]];t=[(785-776*i/prev,b),(785-776*k/count,v)]
                    if (i+.5)/prev <(k+.5)/count:
                        i+=1;f.insert(1,A[i%prev]);t.insert(1,(785-776*i/prev,b))
                    else:
                        k+=1;f.insert(1,R[k%count]);t.insert(1,(785-776*k/count,v))
                    m.put(f,t)
            else:m.belt(rings[-1],R,uv)
        rings.append(R)
    texscale={'b':82,'a':124,'c':162}[key]
    def uv(i):return (818+(m.P[i][0]-x)*texscale,795-(m.P[i][1]-y)*texscale)
    if key=='b':
        # Set the tuft directly in the crown, sharing its perimeter
        L=[m.pt(.46+.473*cos(i*tau/12),-.85+.307*sin(i*tau/12),6.396) for i in range(12)]
        for i in range(12):
            f=[R[i-1],R[i],L[i],L[i-1]]
            m.quad(f,list(map(uv,f)))
        tuft(m,L)
    elif key=="c": m.cap(R,uv)
    else: m.cap(R,uv,m.pt(x,y,z+.012))
    return m
def tuft(m,L):
    # scalloped windblown blades fanning up out of the socket
    B=[]
    for i,j in enumerate(L):
        x,y,z=m.P[j]
        h=[.060,.164,.048,.278,.055,.213,.051,.314,.059,.242,.058,.187][i]
        B.append(m.pt(x+(x-.45)*(.24 if i%2 else -.29)+h*1.04,y+(y+.85)*(.33 if i%2 else -.25),z+h))
    tip=m.pt(.57,-.84,6.493)
    for i in range(12):
        def leaf(j,rev=False):
            return (194 if rev else 252,1015-(m.P[j][2]-6.396)*293)
        m.quad([L[i-1],L[i],B[i],B[i-1]],[leaf(L[i-1],1),leaf(L[i]),leaf(B[i]),leaf(B[i-1],1)])
        m.put([B[i-1],B[i],tip],[leaf(B[i-1],1),leaf(B[i]),(217,1015)])
def allmodels():
    from walls import wall
    from shore import snail,shells,drift
    return [stack(k) for k in 'abc']+[wall(Clay,k) for k in ('long','low','end')]+[snail(Clay),shells(Clay),drift(Clay)]
if __name__=='__main__':
    for m in allmodels():m.measure()
