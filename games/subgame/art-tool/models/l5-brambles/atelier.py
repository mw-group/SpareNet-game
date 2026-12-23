"""Surface lofts and shared atlas. Coordinates are in metres, Z up.
Swatch coordinates run from 0 to 1 along and up each painting.
"""
import numpy as np
from math import pi, tau, sin,cos,atan2
from collections import Counter
from pathlib import Path
V=np.array
Z=V([0.,0.,1.]); X=V([1.,0.,0.]); F=V([0.,-1.,0.])
def unit(a):
    return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def dot(a,b):return np.sum(a*b,axis=-1)
def mix(a,b,t):return (1-t)*a+t*b
def col(t):return np.asarray(t)[...,None]
def sat(a):return np.clip(a,0,1)
def smooth(t):
    t=sat(t);return t*t*(3-2*t)
def hermite(data,t):
    a=np.array(data,float);t=np.array(t)
    i=np.clip(np.floor(t).astype(int),0,len(a)-2)
    d=np.gradient(a,axis=0);q=col(t-i)
    return mix(a[i],a[i+1],q*q*(3-2*q))+q*(1-q)*((1-q)*d[i]-q*d[i+1])
def arc(p):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return d/d[-1]
def ortho(n,b):
    return unit(b-n*col(dot(b,n)))
def polar(u,v,a):
    return col(np.cos(a))*u+col(np.sin(a))*v
def color(hexcode):return V(list(bytes.fromhex(hexcode)),float)
# swatches have a five texel gutter on every side including atlas edges
tiles=dict(gate=(0,0,304,800), spiral=(304,0,184,800),runner=(488,0,104,800),
 cloud=(592,0,432,320),heart=(592,320,288,288),cup=(592,608,288,96),
 leaf=(880,320,144,224),straw=(880,544,144,160),
 thorn=(592,704,144,144),trunk=(736,704,144,320),stem=(880,704,144,144),
 farA=(592,848,86,176),farB=(678,848,58,176),farC=(880,848,144,50),farD=(880,898,144,50),farT=(880,948,144,76),
 wall=(0,800,296,224),wallback=(296,800,296,224))
def uv(tile,xy):
    x,y,w,h=tiles[tile]
    return (V([x,y])+5.5+np.asarray(xy)*[w-11,h-11])/1024
class Mesh:
    def __init__(self,name):
        self.name=name;self.v=[];self.faces={};self.num=0
    def point(self,p):
        self.v.append(V(p,float));return len(self.v)-1
    def ring(self,p):return [self.point(a) for a in p]
    def face(self,ids,tile,xy,rev=False):
        ids=list(ids);t=uv(tile,xy)
        assert t.min()>=0 and t.max()<=1 and len(t)==len(ids)
        k=self.num;self.num+=1
        self.faces[k]=(ids[::-1],t[::-1]) if rev else (ids,t)
        return k
    def cap(self,row,tile,center,radius,start=False):
        a=np.arange(len(row))*tau/len(row)
        self.face(row,tile,center+V(radius)*np.c_[np.cos(a),np.sin(a)],start)
    def tri(self):
        for f,u in self.faces.values():
            if len(f)==4:
                a,b,c,d=(self.v[i] for i in f)
                if np.linalg.norm(d-b)<np.linalg.norm(c-a):
                    f=f[1:]+f[:1];u=np.roll(u,-1,axis=0)
            for i in range(1,len(f)-1):
                yield (f[0],f[i],f[i+1]),u[[0,i,i+1]]
    def count(self):return sum(len(f)-2 for f,t in self.faces.values())
    def fit(self,limits,axis=(0,1,2)):
        v=V(self.v);a,b=v.min(0),v.max(0);c,d=V(limits)
        v[:,axis]=((v-a)/(b-a)*(d-c)+c)[:,axis];self.v=list(v)
    def check(self):
        t=V([f for f,u in self.tri()])
        directed=Counter((a,b) for f in t for a,b in zip(f,np.roll(f,-1)))
        e=[(i,j) for i,j in directed if (j,i) not in directed]
        over=[(i,j) for (i,j),n in directed.items() if n>1]
        used=V(self.v)[np.unique(t)]
        areas=[np.linalg.norm(np.cross(b-a,c-a)) for a,b,c in V(self.v)[t]]
        print(self.name,len(t),'tri',len(e),'border edges',len(over),'bad edges',len(self.v)-len(used),'unused',round(min(areas),6),'min area',used.min(0).round(3),used.max(0).round(3),flush=True)
        assert not over and min(areas)>1.e-7
def bridge(m,l,r,tile,v0,v1,u0=0,u1=1,rev=False):
    """Loft two loops with different valences. Longitudinal texture seam on vertex zero."""
    i=j=0;N=len(l);M=len(r);ids=[]
    while i<N or j<M:
        a=(i+1)/N;b=(j+1)/M;A=i/N;B=j/M
        f=[l[i%N]];t=[(A,v0)]
        if a<=b:
            i+=1;f.append(l[i%N]);t.append((a,v0))
        if b<=a:
            j+=1;f.append(r[j%M]);t.append((b,v1))
        f.append(r[round(B*M)%M]);t.append((B,v1))
        ids.append(m.face(f,tile,[(mix(u0,u1,s),v) for s,v in t],rev))
    return ids
def cone(m,row,tip,tile,v0,v1,u0=0,u1=1,rev=False):
    for j,k in enumerate(row):
        a=j/len(row);b=(j+1)/len(row)
        m.face([k,row[(j+1)%len(row)],tip],tile,[(mix(u0,u1,x),v) for x,v in [(a,v0),(b,v0),((a+b)/2,v1)]],rev)

class Shoot:
    def __init__(self,m,tile,path,n=6,ref=F,spin=0,flute=.04,vspan=(0,1),ushift=0,normal=None,ellipse=1,base=None):
        p=V(path,float);self.p=p[:,:3];self.r=p[:,3];self.m=m
        t=self.t=unit(np.gradient(self.p,axis=0)) if normal is None else unit(V(normal))
        # parallel transport avoids the sudden flips of a Frenet frame
        u=[]
        for a in t:u.append(ortho(a,u[-1] if u else ref))
        u=V(u);v=np.cross(t,u);self.s=arc(self.p);self.rows=[];self.faces=[];self.horns=[]
        self.u=polar(u,v,spin+self.s*ushift)
        self.w=np.cross(t,self.u)
        self.uv=mix(*vspan,self.s)
        for i,(o,u,w,r,h) in enumerate(zip(self.p,self.u,self.w,self.r,self.s)):
            a=np.arange(n)*tau/n
            d=r*(1+flute*(np.sin(3*a-7*h+.9)+.44*np.sin(2*a+10*h)))
            pos=o+col(d)*polar(u*ellipse,w,a)
            row=m.ring(pos) if i or base is None else base
            if i:self.faces.append(bridge(m,self.rows[-1],row,tile,self.uv[i-1],self.uv[i]))
            self.rows.append(row)
    def end(self,p,tile='stem',v=1):
        cone(self.m,self.rows[-1],self.m.point(p),tile,self.uv[-1],v)
    def thorn(self,i,j,size,lean=1,detail=False,width=.8,turn=0):
        # Replace a patch of living bark by a flared shoulder, narrow wrist and a hooked point.
        m=self.m;ids,tex=m.faces.pop(self.faces[i][j]);q=V([m.v[k] for k in ids]);o=q.mean(0)
        N=unit(np.cross(q[2]-q[0],q[3]-q[1]))
        Vv=ortho(N,(q[3]+q[2]-q[1]-q[0])*.5)
        U=np.cross(Vv,N);B=lean*unit(Vv+turn*U)
        a=np.arange(4)*tau/4-3*pi/4-(.08 if detail else 0)
        up=unit(B);side=np.cross(up,N)
        if lean<0:a+=pi
        base=ids
        if detail==2:
            n=6
            ang=np.arange(n)*tau/n-3*pi/4-.19
            base=m.ring(o+size*(.097*N+width*.504*polar(U,Vv,ang)))
            ringuv=tex.mean(0)+.61*(col(np.cos(ang))*(tex[1]-tex[0])+col(np.sin(ang))*(tex[3]-tex[0]))*.49
            k=h=0
            while k<4 or h<n:
                a0=(k+1)*n;b0=(h+1)*4;f=[ids[k%4]];t=[tex[k%4]];prev=h%n
                if a0<=b0:
                    k+=1;f.append(ids[k%4]);t.append(tex[k%4])
                if b0<=a0:
                    h+=1;f.append(base[h%n]);t.append(ringuv[h%n])
                f.append(base[prev]);t.append(ringuv[prev])
                m.faces[m.num]=(f,V(t));m.num+=1
        elif detail:
            base=m.ring(o+size*(.055*N+width*.57*polar(U,Vv,a-(pi if lean<0 else 0))))
            for k in range(4):
                ind=[k,(k+1)%4];us=tex[ind];inn=mix(tex.mean(0),us,.45)
                m.faces[m.num]=([ids[k],ids[ind[1]],base[ind[1]],base[k]],np.vstack([us,inn[::-1]]));m.num+=1
        a+=atan2(turn,1)
        axis=unit(.70*N+.71*up);middle=o+size*(.522*N+.17*up)
        neck=m.ring(middle+size*width*.314*polar(side,np.cross(axis,side),a))
        bridge(m,base,neck,'thorn',.0,.59)
        cone(m,neck,m.point(o+size*(.749*N+.735*up)),'thorn',.59,1)
        self.horns.append(((self.uv[i]+self.uv[i+1])/2,(j+.5)/len(self.rows[i]),size))
    def frame(self,v):
        t=np.interp(v,self.s,np.arange(len(self.s)))
        return hermite(self.p,t),unit(hermite(self.u,t)),unit(hermite(self.w,t)),hermite(self.r[:,None],t)[...,0]

# Vectorised pigment lookup. All lighting is painted into the final JPEG in sRGB.
def sample(p,x,y):
    w,h=p.shape[1]-1,p.shape[0]-1
    x=sat(x)*w;y=sat(y)*h
    ix=np.minimum(x.astype(int),w-1);iy=np.minimum(y.astype(int),h-1)
    a=col(x-ix);b=col(y-iy)
    return mix(mix(p[iy,ix],p[iy,ix+1],a),mix(p[iy+1,ix],p[iy+1,ix+1],a),b)
def cyclic(p,x,y,fade=.095):
    x=x%1
    q=sample(p,fade+x*(1-fade),y)
    b=x>(1-2*fade)
    if np.any(b):
        q[b]=mix(q[b],sample(p,fade+(x[b]-1)*(1-fade),y[b]),col(smooth((x[b]-1+fade)/fade)))
    return q
def wood(u,v):
    return cyclic(bark,u,1-abs((v%2)-1))
def light(c,k):
    # Cool reflected sky in the occlusion and warm dry-brush in the sunlight
    return c*col(np.maximum(.35,1+k))+col(np.maximum(k,0))*[43,25,8]+col(np.minimum(k,0))*[2,-3,-23]
def tint(c,amount=0):
    return c*[.78,.73,.78]+[20,22,25]+col(amount)*[41,10,7]
sun=unit(V([-.48,-.56,.78]))
def lightwood(sh,x,y,turn=1.4,freq=2.0,strength=0,strand=None,reps=1):
    p,u,w,r=sh.frame(y)
    N=polar(u,w,tau*x);L=dot(N,sun)
    val=.28*L-.015+.06*np.cos(tau*(x+.8*y))
    val-=.23*(1-smooth((p[...,2]+.08)/1.1))
    for h,k,s in sh.horns:
        d=np.hypot(((x-k+.5)%1-.5)*r*6.28,(y-h)*np.linalg.norm(np.diff(sh.p,axis=0),axis=1).sum())/s
        val-=.34*np.exp(-(d/.598)**2)
    if strand is not None:
        # paint the runner's contact shadow onto the host
        D=x-strand(y)/tau
        d=np.abs((D+.5)%1-.5)*tau*r
        val-=.45*np.exp(-(d/.395)**2)
        val-=.267*np.exp(-((((x-.061+.5)%1-.5)/.162)**2+((y-.500)/.10)**2))
    c=tint(wood(reps*x-y*turn+.048*np.sin(y*15+1),y*freq+.067),strength)
    return light(c,val)
def tile(name,fn):
    x,y,w,h=tiles[name];v,u=np.mgrid[0:h,0:w]
    a=fn(sat((u-5.)/(w-11)),sat((v-5.)/(h-11)))
    assert a.shape==(h,w,3),name
    atlas[y:y+h,x:x+w]=a
def paints(load):
    global bark,flora,atlas,petals
    petals=load('petals.jpg');bark=load('heartwood.jpg');flora=load('briar.jpg')
    atlas=np.zeros((1024,1024,3),'f')
def core(x,y):
    dx,dy=x-.5,y-.5
    a=np.arctan2(dy,dx);r=np.hypot(dx,dy)
    d=1-.08*smooth((r-.32)*5)
    c=sample(flora,.25+.497*dx*d,.75+.497*dy*d)
    return light(c*[.958,.89,.83]+[5,15,21],-.24*smooth((r-.39)*10))
def cup(x,y):
    a=tau*x
    c=cyclic(petals,x+.017*np.sin(2*a+y*3),y,.092)
    return light(c*[.897,.823,.79]+[7,18,23],-.32+.30*smooth(y)+.091*np.sin(a)-.062*np.cos(a))
def leaves(x,y):
    d=x-.5
    c=sample(flora,.748+.288*d,.503+.489*y)
    return light(c*[.87,1.01,.9]+[6,5,7],.17*smooth(y*2)-.19-.08*np.sign(d))
def crown(x,y):
    b=flora[:int(.499*len(flora))]
    a=tau*x
    c=cyclic(b,x*2+.013*np.sin(4*a+4*y),.025+.949*y)
    c=c*[.82,.80,.86]+[29,24,26]
    shade=-.39+.57*smooth((y-.06)/.9)+.115*np.sin(a+2.55)*np.sin(y*pi)
    shade-=.084*np.sin(4*a+2*y)*np.sin(pi*y)
    return light(c,shade)
def thorn(x,y):
    a=x*tau
    b=wood(x*.71+.11*y,.1+.34*y)[...,0]
    b=mix(b,wood((x-.71)*.71+.11*y,.1+.34*y)[...,0],smooth((x-.8)*5))
    c=mix(color('682d43'),color('e48b77'),col(smooth(y**.801)))
    c+=col(.29*(b-123)+3*np.sin(a*12+y*7)+6*np.cos(a*6+1.5*y))
    return light(c,.16*np.sin(a-.3)-.14*np.cos(a)-.11+.126*y)
def straw(x,y):
    a=x*tau
    c=mix(color("632639"),color("f0a169"),col(smooth(y*.99+.05)))
    c+=col((wood(x*.9+.013*np.sin(5*y),.46*y)[...,0]-124)*.29)
    return light(c,.11*np.sin(a*3+y*.7)+.044*np.sin(a*13+y*5)-.1*(x>.67))
def trunk(x,y):
    return light(tint(wood(x-.48*y+.01*np.cos(12*y),1.19*y+.08),.32)*[1,1.2,1],
          .23*np.cos(tau*x-.73)-.24+.24*smooth(y*4)-.26*smooth((y-.65)*3))
def stem(x,y):
    c=wood(x-.3*y,.55*y+.2)
    return light(tint(c,.36)*[.95,1.38,1.06],.27*np.cos(tau*x+.53)-.20+.14*np.sin(y*pi))
