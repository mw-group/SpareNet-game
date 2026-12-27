"""Read just the supplied glTF data needed to pose the display copies."""
from pathlib import Path
import json,struct
import numpy as np

def matrix(t,q,s):
    x,y,z,w=q
    r=np.eye(4)
    r[:3,:3]=np.array([[1-2*y*y-2*z*z,2*(x*y-w*z),2*(x*z+w*y)],
                         [2*(x*y+w*z),1-2*x*x-2*z*z,2*(y*z-w*x)],
                         [2*(x*z-w*y),2*(y*z+w*x),1-2*x*x-2*y*y]])*s
    r[:3,3]=t
    return r
class GLB:
    def __init__(self,path):
        buf=Path(path).read_bytes()
        n=struct.unpack_from('<I',buf,12)[0]
        self.d=json.loads(buf[20:20+n])
        self.buf=buf[28+n:]
        self.names={node['name']:i for i,node in enumerate(self.d['nodes'])}
    def view(self,index):
        bv=self.d['bufferViews'][index];i=bv.get('byteOffset',0)
        return self.buf[i:i+bv['byteLength']]
    def acc(self,index):
        a=self.d['accessors'][index];bv=self.d['bufferViews'][a['bufferView']]
        ty={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        n={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
        stride=bv.get('byteStride',np.dtype(ty).itemsize*n)
        values=np.ndarray((a['count'],n),ty,self.buf,bv.get('byteOffset',0)+a.get('byteOffset',0),strides=(stride,np.dtype(ty).itemsize))
        if a.get('normalized'):return values.astype(float)/np.iinfo(ty).max
        return values
    def pose(self,action=None,phase=0):
        nodes=[n.copy() for n in self.d['nodes']]
        if action:
            anim=next(a for a in self.d['animations'] if a['name']==action)
            for ch in anim['channels']:
                sampler=anim['samplers'][ch['sampler']]
                times=self.acc(sampler['input']).ravel()
                vals=self.acc(sampler['output']).astype(float)
                t=phase*times[-1]
                j=max(0,int(np.searchsorted(times,t))-1)
                i=min(j+1,len(times)-1)
                v=(t-times[j])/(times[i]-times[j]) if i>j else 0
                a,b=vals[j],vals[i]
                path=ch['target']['path']
                if path=='rotation' and a.dot(b)<0:b=-b
                vec=a*(1-v)+b*v
                if path=='rotation':vec/=np.linalg.norm(vec)
                nodes[ch['target']['node']][path]=vec
        mats=np.zeros((len(nodes),4,4))
        def visit(i,base):
            n=nodes[i];M=base@matrix(n.get('translation',[0]*3),n.get('rotation',[0,0,0,1]),n.get('scale',[1]*3))
            mats[i]=M
            for j in n.get('children',[]):visit(j,M)
        for i in self.d['scenes'][0]['nodes']: visit(i,np.eye(4))
        return mats
    def skin(self,mats):
        skin=self.d['skins'][0]
        return mats[skin['joints']]@self.acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    def model(self,index=0,skin=None):
        p=self.d['meshes'][index]['primitives'][0]
        a=p['attributes']
        v=self.acc(a['POSITION']).astype(float)
        if skin is not None:
            joints=self.acc(a['JOINTS_0']);weights=self.acc(a['WEIGHTS_0'])
            final=np.einsum('ijab,ij->iab',skin[joints],weights)
            v=np.einsum('iab,ib->ia',final[:,:3],np.c_[v,np.ones(len(v))])
        return v,self.acc(p['indices']).reshape(-1,3),self.acc(a['TEXCOORD_0'])
    def image(self):return self.view(self.d['images'][0]['bufferView'])

if __name__=='__main__':
    g=GLB('refs/sw-hero.glb')
    for a in ['maul-idle','maul-ready','maul-guard','pole-idle','pole-ready','maul-heavy','rule-light1','rule-heavy','maul-walk','maul-run','ready']:
        for t in ([0,.28,.5,.65,.9] if 'rule' in a or 'heavy' in a else [0]):
            mats=g.pose(a,t)
            r,l=mats[[3,9]]
            print(a,t,'R',r[:3,3].round(2),'Y',r[:3,1].round(2),'Z',r[:3,2].round(2),'L local',(np.linalg.inv(r)@l)[:3,3].round(3))

def unit(v):return v/np.linalg.norm(v)
def frame(y,z):
    y=unit(y);x=unit(np.cross(y,z))
    return np.array([x,y,np.cross(x,y)]).T
def aim(m,axis):
    a=m[:,1];b=unit(axis)
    x,y,z=np.cross(a,b)
    skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return (np.eye(3)+skew+skew@skew/(1+np.dot(a,b)))@m

def display(hero,style,distance):
    # Angles for the still display only. Preserve the original shoulder span,
    # segment lengths and curled fingers. Constrain both palm sockets to the haft.
    action,phase,origin,forward,edge=[
        ('ready',0,[-.143,1.163,.485],[-.762,.608,.25],[-.48,-.76,.32]),
        ('maul-ready',0,[-.168,1.052,.456],[-.825,.423,.39],[-.08,-.85,.45]),
        ('pole-ready',0,[-.153,1.094,.476],[-.82,.62,.27],[-.52,-.66,.22]),
        ('maul-ready',0,[-.155,1.22,.398],[-.53,.84,.214],[-.58,-.48,.42]),
    ][style]
    mat=hero.pose(action,phase)
    T=np.eye(4);T[:3,:3]=frame(forward,edge);T[:3,3]=origin
    u=T[:3,1]
    for idx,reach,side in [(3,0,-1),(9,distance,1)]:
        grip=T[:3,3]-u*reach
        sh=mat[idx+3,:3,3]
        inner=np.linalg.inv(mat[idx])@mat[[idx-1,idx,idx+1]]
        pole=np.array([side*.84,-.55,-.31])
        elbow=mat[idx+2,:3,3]
        for it in range(9):
            normal=frame(u,grip-elbow)
            dest=np.eye(4)
            dest[:3,:3]=normal; dest[:3,3]=grip
            wrist=(dest@inner[-1])[:3,3]
            length=np.linalg.norm(wrist-sh)
            d=unit(wrist-sh)
            run=(.315**2-.267**2+length**2)/(2*length)
            elbow=sh+d*run+unit(pole-d*d.dot(pole))*np.sqrt(max(0,.315**2-run**2))
        assert length<.583,(idx,length)
        mat[[idx-1,idx,idx+1]]=dest@inner
        mat[idx+3,:3,:3]=aim(mat[idx+3,:3,:3],elbow-sh)
        a=aim(mat[idx+2,:3,:3],wrist-elbow)
        fore=aim(mat[idx+1,:3,:3],wrist-elbow)
        mat[idx+2,:3,:3]=frame(wrist-elbow,.54*a[:,2]+.46*fore[:,2])
        mat[idx+2,:3,3]=elbow
    return mat,T
