from inspectrig import *
from types import SimpleNamespace
def scene():
    m=SimpleNamespace(**np.load("tmp/data.npz"))
    m.weights=json.load(open('tmp/groups.json'))
    m.charts=sorted(set(m.keys))
    return m
def matrix(t,q,s):
    x,y,z,w=q
    r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    a=np.eye(4);a[:3,3]=t;a[:3,:3]=r*s;return a
def loadmoves(m,path='refs/sp-moves.glb'):
    doc,bin=read(path)
    sk=doc['skins'][0]
    nodes=doc['nodes'];bones={nodes[k]['name']:i for i,k in enumerate(sk['joints'])}
    w=np.zeros((len(m.weights),len(bones)))
    for j,a in enumerate(m.weights):
        for key,val in a.items():w[j,bones[key]]=val/sum(a.values())
    ibm=acc(doc,bin,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
    parent={k:i for i,n in enumerate(nodes) for k in n.get('children',[])}
    basis=np.array([[.001,0,0,0],[0,0,.001,0],[0,-.001,0,0],[0,0,0,1]])
    inverse=np.linalg.inv(basis)
    m.actions={}
    m.frames={}
    m.rest=np.c_[m.pos,np.ones(len(m.pos))]
    m.w=w
    for a in doc['animations']:
        ch={}
        for c in a['channels']:
            sm=a['samplers'][c['sampler']]
            ch[c['target']['node'],c['target']['path']]=acc(doc,bin,sm['output'])
        name=a['name'];count=len(next(iter(ch.values())))
        mats=[]
        for k in range(count):
            glob={}
            def get(i):
                if i in glob:return glob[i]
                def at(attr,d):
                    if (i,attr) in ch:return ch[i,attr][k].astype(float)
                    return nodes[i].get(attr,d)
                mat=matrix(at('translation',[0]*3),at('rotation',[0,0,0,1]),at('scale',[1]*3))
                if i in parent:mat=get(parent[i])@mat
                glob[i]=mat;return mat
            mats.append(inverse@np.array([get(i) for i in sk['joints']])@ibm@basis)
        m.actions[name]=np.array(mats)
        m.frames[name]=count
def pose(m,name=None,f=0):
    if not name:return m.pos
    matrices=(m.w@m.actions[name][f].reshape(-1,16)).reshape(-1,4,4)
    return np.einsum('ijk,ik->ij',matrices[:,:3],m.rest)
