"""Pose the supplied actors at a time in their existing clips for the fitting plates."""
import numpy as np, json, struct, io, math
from pathlib import Path
from PIL import Image

def unit(a):
    return a/np.linalg.norm(a)
def transform(t=(0,0,0),q=(0,0,0,1),s=(1,1,1)):
    x,y,z,w=unit(np.array(q))
    m=np.eye(4);m[:3,3]=t
    m[:3,:3]=np.array([[1-2*y*y-2*z*z, 2*x*y-2*w*z,2*x*z+2*w*y],
                       [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                       [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])*s
    return m
def scene_read(path):
    b=Path(path).read_bytes()
    end=20+struct.unpack_from('<I',b,12)[0]
    data=json.loads(b[20:end]); raw=b[end+8:]
    def view(i):
        v=data['bufferViews'][i]; off=v.get('byteOffset',0)
        return raw[off:off+v['byteLength']]
    def acc(i):
        a=data['accessors'][i]
        dt={5121:'B',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(view(a['bufferView']),dt,count=a['count']*n,offset=a.get('byteOffset',0)).reshape(-1,n)
    return data,acc,view
def pose(who,clip,time=0,write=False,probe=False):
    data,acc,view=scene_read('refs/sw-'+who+'.glb')
    nodes=data['nodes']
    anim=next(a for a in data['animations'] if a['name']==clip)
    for c in anim['channels']:
        s=anim['samplers'][c['sampler']]
        times=acc(s['input']).ravel(); vals=acc(s['output'])
        i=max(0,np.searchsorted(times,time,side='right')-1)
        v=vals[i]
        if i<len(times)-1:
            f=(time-times[i])/(times[i+1]-times[i])
            v2=vals[i+1]
            if len(v)==4 and v@v2<0:v2=-v2
            v=(1-f)*v+f*v2
        nodes[c['target']['node']][c['target']['path']]=v
    wm={}
    def descend(i,m):
        n=nodes[i]
        wm[i]=m@transform(n.get('translation',(0,0,0)),n.get('rotation',(0,0,0,1)),n.get('scale',(1,1,1)))
        for child in n.get('children',[]):descend(child,wm[i])
    for root in data['scenes'][0]['nodes']:descend(root,np.eye(4))
    bones={nodes[i]['name']:wm[i] for i in wm}
    if not (write or probe):return bones
    for i,im in enumerate(data['images']):
        if write:Path('tmp/%s%d.%s'%(who,i,im['mimeType'].split('/')[1])).write_bytes(view(im['bufferView']))
    objects=[]
    for i,n in enumerate(nodes):
        if 'mesh' not in n or n['name']=='lamp':continue
        for p in data['meshes'][n['mesh']]['primitives']:
            a=p['attributes'];pos=acc(a['POSITION'])
            x=np.c_[pos,np.ones(len(pos))]
            if 'skin' in n:
                skin=data['skins'][n['skin']]
                inv=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
                skinmat=np.array([wm[j] for j in skin['joints']])@inv
                wt=acc(a['WEIGHTS_0']).astype(float)
                wt/=wt.sum(axis=1)[:,None]
                joints=acc(a['JOINTS_0'])
                m=np.sum(wt[:,:,None,None]*skinmat[joints],axis=1)
                x=np.einsum('ijk,ik->ij',m,x)
                if probe:
                    for joint in ['handL','handR','fingersL','fingersR','thumbL','thumbR','indexR','indexL']:
                        k=[nodes[j]['name'] for j in skin['joints']].index(joint) if joint in [nodes[j]['name'] for j in skin['joints']] else -1
                        h=x[joints[np.arange(len(wt)),wt.argmax(axis=1)]==k,:3]
                        if not len(h):continue
                        print(n['name'],joint,len(h),'min',h.min(axis=0),'max',h.max(axis=0),'mean',h.mean(axis=0))
            else:x=x@wm[i].T
            uv=acc(a['TEXCOORD_0'])
            tri=acc(p['indices']).reshape(-1,3)
            mat=data['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
            objects.append((n['name'],x[:,:3],tri,uv,mat))
    if write:
        import pickle
        with open('tmp/'+who+'.pkl','wb') as f:pickle.dump(objects,f,protocol=4)
    return bones,objects
if __name__=='__main__':
    np.set_printoptions(precision=3,suppress=True)
    for who,clip,ts in [('hero','take',[0,.25,.38,.5,.8]),('hero','drink',[0,.25,.35,.48,.65,.8,1]),('guide','give',[0]),('guide','stand',[0])]:
        for t in ts:
            b=pose(who,clip,t)
            print(who,clip,t,*[k+str(b[k][:3,3]) for k in ['head','handL','fingersL','handR','fingersR']])
    for who,clip,t in [('hero','drink',.35),('guide','give',0)]:
        b,o=pose(who,clip,t,True,True)
        print('L',b['handL'],'R',b['handR'])
        if 'gripL' in b:print(b['gripL'])
        print([(p,len(v),len(f)) for p,v,f,u,m in o])
