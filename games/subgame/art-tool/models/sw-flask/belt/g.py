import json,struct,numpy as np
CT={5126:('f4',4),5123:('u2',2),5121:('u1',1),5125:('u4',4),5122:('i2',2),5120:('i1',1)}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]),bytearray(b[28+n:])
def save(p,j,b):
    while len(b)%4: b.append(0)
    j['buffers'][0]['byteLength']=len(b); s=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode(); s+=b' '*(-len(s)%4)
    open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(b))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(b),0x004E4942)+bytes(b))
def acc(j,b,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t,s=CT[a['componentType']]; n=N[a['type']]; st=v.get('byteStride',s*n); o=v.get('byteOffset',0)+a.get('byteOffset',0)
    r=np.array([np.frombuffer(bytes(b[o+k*st:o+k*st+s*n]),'<'+t) for k in range(a['count'])]).astype(float)
    if a.get('normalized'): r=np.maximum(r/{'i2':32767,'u2':65535,'i1':127,'u1':255}[t],-1)
    return r
def qmul(a,b):
    x,y,z,w=a; X,Y,Z,W=b; return np.array([w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z])
def qinv(q): return np.array([-q[0],-q[1],-q[2],q[3]])
def rot(q,v): return qmul(qmul(q,np.array([*v,0.])),qinv(q))[:3]
def unit(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def between(a,b):
    a=unit(a);b=unit(b); c=np.cross(a,b); q=np.array([*c,1+a@b]); return unit(q) if np.linalg.norm(q)>1e-6 else np.array([1.,0,0,0])
def axis(v,deg): h=np.radians(deg)/2; return np.array([*(unit(v)*np.sin(h)),np.cos(h)])
def slerp(a,b,t):
    d=a@b
    if d<0: b=-b; d=-d
    if d>.9995: return unit(a+(b-a)*t)
    h=np.arccos(d); return (np.sin((1-t)*h)*a+np.sin(t*h)*b)/np.sin(h)
class Rig:
    def __init__(s,j,b):
        s.j=j; s.b=b; s.n=j['nodes']; s.up={c:i for i,n in enumerate(s.n) for c in n.get('children',[])}; s.id={n['name']:i for i,n in enumerate(s.n)}
    def clip(s,name):
        a=next(a for a in s.j['animations'] if a['name']==name); s.a=a; s.ch=[(s.n[c['target']['node']]['name'],c['target']['path'],acc(s.j,s.b,a['samplers'][c['sampler']]['input'])[:,0],acc(s.j,s.b,a['samplers'][c['sampler']]['output']),a['samplers'][c['sampler']].get('interpolation','LINEAR')) for c in a['channels']]; return s
    def pose(s,t):
        p={n['name']:[np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float)] for n in s.n}
        for nm,path,T,V,ip in s.ch:
            k=int(np.clip(np.searchsorted(T,t,side='right')-1,0,len(T)-1)); l=min(k+1,len(T)-1); u=0 if l==k else np.clip((t-T[k])/(T[l]-T[k]),0,1)
            p[nm][{'translation':0,'rotation':1,'scale':2}[path]]=slerp(V[k],V[l],u) if path=='rotation' else V[k]+(V[l]-V[k])*u
        return p
    def world(s,p,name):
        i=s.id[name]; P=np.zeros(3); Q=np.array([0.,0,0,1]); chain=[]
        while i is not None: chain.append(i); i=s.up.get(i)
        for i in reversed(chain):
            t,q,_=p[s.n[i]['name']]; P=P+rot(Q,t); Q=qmul(Q,q)
        return P,Q
