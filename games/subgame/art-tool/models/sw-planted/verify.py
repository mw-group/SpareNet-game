"""Read and skin the delivered file with no Blender dependency."""
import numpy as np
from PIL import Image
from io import BytesIO
from form import *
import pack
def trs(node):
    x,y,z,w=node.get('rotation',[0,0,0,1])
    M=np.eye(4)
    M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(node.get('scale',[1,1,1]))
    M[:3,3]=node.get('translation',[0,0,0])
    return M
class File:
    def __init__(self,path='out/sw-planted.glb'):
        g,b=pack.read(path);self.g=g
        assert len(g['meshes'])==len(g['skins'])==len(g['images'])==len(g['materials'])==1
        assert g['meshes'][0]['name']=='body' and g['skins'][0]['name']=='sw-planted'
        assert 'cameras' not in g and 'KHR_lights_punctual' not in g.get('extensionsUsed',[])
        assert not any('matrix' in n for n in g['nodes'])
        def buf(k):
            v=g['bufferViews'][k];off=v.get('byteOffset',0)
            return bytes(b[off:off+v['byteLength']])
        def data(k):
            t=g['accessors'][k]
            return np.frombuffer(buf(t['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[t['componentType']],offset=t.get('byteOffset',0)).reshape(t['count'],-1)
        a=g['meshes'][0]['primitives'][0];d=a['attributes']
        assert set(d)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
        self.j=data(d['JOINTS_0']);self.w=data(d['WEIGHTS_0'])
        assert self.w.shape[1]<=4 and np.max(abs(self.w.sum(1)-1))<1e-5
        self.f=data(a['indices']).reshape(-1,3)
        assert len(self.f)<=3000 and len(g['meshes'][0]['primitives'])==1
        self.uv=data(d['TEXCOORD_0'])[self.f].astype(float)
        self.tex=np.array(Image.open(BytesIO(buf(g['images'][0]['bufferView']))))
        assert self.tex.shape==(1024,1024,3) and g['images'][0]['mimeType']=='image/jpeg'
        s=g['skins'][0]
        self.js=s['joints'];self.inv=data(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.p=data(d['POSITION']).astype(float)
        self.nodes=g['nodes'];self.clips={}
        assert set(self.nodes[j]['name'] for j in self.js)==set(bones)
        for j in self.js:
            n=self.nodes[j];par=bones[n['name']][0]
            if par:assert j in next(n['children'] for n in self.nodes if n['name']==par)
        for anim in g['animations']:
            rows=[]
            for ch in anim['channels']:
                sm=anim['samplers'][ch['sampler']]
                assert sm['interpolation']=='LINEAR'
                times=data(sm['input']).ravel()*30
                assert np.all(np.diff(times)>0) and times[0]==0
                values=data(sm['output'])
                assert np.max(abs(values[0]-values[-1]))<2e-6
                assert np.max(abs(values[0]*2-values[1]-values[-2]))<2e-5
                j=ch['target']['node']
                if self.nodes[j]['name']=='root':assert np.max(abs(values[0]-values))<1.e-6
                rows.append((j,ch['target']['path'],values))
            assert set(j for j,prop,x in rows)==set(self.js)
            self.clips[anim['name']]=(times,rows)
        assert set(self.clips)=={'stands','aware'}
        self.bind=self.pose()
        print('file',len(self.f),'triangles',len(self.p),'split vertices',len(self.js),'joints')
    def pose(self,name=None,frame=0):
        vals=[dict(n) for n in self.nodes]
        if name:
            times,rows=self.clips[name]
            i=np.argmin(abs(times-frame))
            assert abs(times[i]-frame)<.0003
            for j,prop,V in rows:vals[j][prop]=V[i].astype(float)
        world={}
        def visit(j,m):
            world[j]=m@trs(vals[j])
            for c in vals[j].get('children',[]):visit(c,world[j])
        for j in self.g['scenes'][0]['nodes']:visit(j,np.eye(4))
        transforms=np.array([world[k] for k in self.js])@self.inv
        skin=(transforms[self.j]*self.w[:,:,None,None]).sum(1)
        P=(skin[:,:3,:3]@self.p[:,:,None])[:,:,0]+skin[:,:3,3]
        return P[:,[0,2,1]]*[1,-1,1]
    def mesh(self,name=None,t=0):
        return (self.pose(name,t),self.f,self.uv,self.tex)
    def order(self,m):
        p=np.array(m.p)
        ids=np.argmin(np.sum((self.bind[:,None,:]-p[None,:,:])**2,axis=2),axis=1)
        assert np.max(abs(self.bind-p[ids]))<1.e-5
        return ids
    def check(self,m):
        from breeze import pose,lengths
        order=self.order(m)
        for name,T in lengths.items():
            times=self.clips[name][0]
            assert times[-1]==T
            errors=[]
            for frame in times:
                p=self.pose(name,frame);exact=pose(name,float(frame)).skin(m)
                errors.append(abs(p-exact[order]).max())
            print(name,len(times),'keys',T/30,'s. max joint bake error',max(errors))
            assert max(errors)<.0004
        print('bounds',self.bind.min(0),self.bind.max(0))
if __name__=='__main__':
    gl=File()
    assert abs(gl.bind[:,2].max()-1.15)<.001
    gl.check(build())
