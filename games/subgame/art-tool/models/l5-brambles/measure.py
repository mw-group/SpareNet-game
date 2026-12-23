import numpy as np, json,struct,glob
def glb(f):
 b=open(f,'rb').read()
 s=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+s])
 def acc(i,d):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]; k=a['count']
    return np.frombuffer(b,dtype={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],offset=28+s+v.get('byteOffset',0)+a.get('byteOffset',0),count=k*d).reshape(k,d)
 p=g['meshes'][0]['primitives'][0]
 return (acc(p['attributes']['POSITION'],3)[:,[0,2,1]]*[1,-1,1],acc(p['indices'],1).reshape(-1,3) if 'indices' in p else None, g,acc(p['attributes']['TEXCOORD_0'],2) if 'TEXCOORD_0' in p['attributes'] else None)
def parts(v,f):
 u,ix=np.unique(v.round(4),axis=0,return_inverse=True)
 ix=ix.ravel()
 roots=np.arange(len(u))
 for tri in ix[f]:
    a,b,c=roots[tri]
    roots[(roots==a)|(roots==c)]=b
 return [(v[roots[ix]==k],f[roots[ix[f[:,0]]]==k]) for k in dict.fromkeys(roots[ix])]
if __name__=='__main__':
 for name in sorted(glob.glob('refs/*.glb')):
    v,f,g,_=glb(name);print(name,len(v),len(f))
    for a,b in parts(v,f):
     print('%4d'%len(b),np.round(a.min(0),2),'..',np.round(a.max(0),2))
