"""Read and skin using the supplied exported-pose validator, also for the turntable."""
import sys,os,json,struct,io
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
from rig import *
def read(path):
    b=open(path,'rb').read()
    length=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+length]), b[28+length:]
def points(m,f):
    return (m['W'] @ f.palette(bones).reshape(len(bones),12)).reshape(-1,3,4).__matmul__(m['P4'][:,:,None])[:,:,0]
def meshinit(g,data):
    from validate import File,C
    r=File.__new__(File)
    r.g,r.bin=g,data
    skin=g['skins'][0];r.joints=skin['joints']
    r.nodes=g['nodes'];r.ids={n['name']:i for i,n in enumerate(r.nodes)}
    r.bind=dict(zip(r.joints,r.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
    r.meshes=[]
    for m in g['meshes']:
        p=m['primitives'][0];attrs=p['attributes']
        P=r.arr(attrs['POSITION'])@C
        J=r.arr(attrs['JOINTS_0']).astype(int);W=r.arr(attrs['WEIGHTS_0'])
        weights=np.zeros((len(P),len(bones)))
        for k,j in enumerate(r.joints):
            weights[:,list(bones).index(r.nodes[j]['name'])]=(W*(J==k)).sum(1)
        F=r.arr(p['indices']).astype(int).reshape(-1,3)
        r.meshes.append(dict(P=P,P4=np.c_[P,np.ones(len(P))],W=weights,U=r.arr(attrs['TEXCOORD_0']),F=F))
    b=g['bufferViews'][g['images'][0]['bufferView']]
    r.image=data[b['byteOffset']:b['byteOffset']+b['byteLength']]
    r.clips={}
    for a in g['animations']:
        d={}
        for ch in a['channels']:
            s=a['samplers'][ch['sampler']];dest=ch['target']
            ts=np.round(r.arr(s['input']).ravel()*30,5)
            d[dest['node'],dest['path']]=r.arr(s['output'])
        r.clips[a['name']]=(ts,d)
    return r
def loadfile(path='refs/sw-body.glb'):
    # The archived scripts refer to a few private I/O utilities not in the kit.
    sys.modules['metrics']=sys.modules['refs.inspectglb']=sys.modules['inspectglb']=sys.modules['sample']=sys.modules[__name__]
    return meshinit(*read(path))
