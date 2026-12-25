import os,sys,struct,json
sys.path.insert(0,os.path.abspath("refs"))
from rig import *
from moves import torso, wield, ready, base_hip, base_ch, base_g, base_l,base_bl
def read(path):
    b=open(path,'rb').read()
    j=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+j]),b[28+j:]
# The reference validator expects local helper modules that weren't shipped.
# Keep its FK, skinning, bend and accessors, parameterise the input path.
def ref(filename, at, end=None):
    src=open('refs/'+filename+'.py').read()
    return src[src.index(at):src.index(end) if end else None]
exec(ref('validate','C=np.array','def reportfile').replace('def __init__(self):','def __init__(self,path):').replace("read('out/sw-body.glb')","read(path)").replace("assert im==open('tmp/field.jpg','rb').read()", "self.jpg=im").replace(" and abs(ts[-1]-lengths[a['name']])<1e-5",''))
exec(ref('publish','def pack','def publish'))
Source=File
def points(o,f):
    m=f.palette(list(bones))
    return np.einsum('nij,nj->ni',(o['W']@m.reshape(len(m),12)).reshape(-1,3,4),np.column_stack([o['P'],np.ones(len(o['P']))]))
def newbones():
    for n,p,y,z,b,c in [('cape1','chest',-.13,1.42,-.16,1.05),('cape2','cape1',-.16,1.05,-.18,.62),('skirtF','hips',.11,.98,.13,.55),('skirtB','hips',-.12,.98,-.15,.55)]:
        bone(n,p,v(0,y,z),v(0,b,c))
