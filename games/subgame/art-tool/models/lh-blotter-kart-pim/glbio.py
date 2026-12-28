import struct,json,numpy as np
def read(file):
    buf=open(file,'rb').read()
    n=struct.unpack_from('<I',buf,12)[0]
    return json.loads(buf[20:20+n]),buf[28+n:]
def acc(g,b,i):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    typ={5126:'f',5121:'B',5123:'H',5125:'I'}[a['componentType']]
    x=np.frombuffer(b,typ,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(SCALAR=1,VEC3=3,VEC2=2,VEC4=4,MAT4=16)[a['type']]).reshape(a['count'],-1)
    if a.get('normalized'):x=x/np.iinfo(x.dtype).max
    return x
if __name__=='__main__':
    g,b=read('refs/kart-pim.glb')
    p,c,j,w,f=[acc(g,b,i) for i in range(5)]
    p=p[:,[0,2,1]]*[1,-1,1]
    c=(np.where(c<.00313,c*12.92,c**(1/2.4)*1.055-.055)*255).round().astype(int)
    for x in np.unique(c,axis=0):
        k=(x==c).all(axis=-1)
        print('%4d #%02x%02x%02x'%(k.sum(),*x),p[k].min(0).round(3),p[k].max(0).round(3),np.unique(j[k,0]))
    for a in g['animations']:
        print(a['name'])
        for ch in a['channels']:
            t=ch['target']
            s=a['samplers'][ch['sampler']]
            ts=acc(g,b,s['input']).flatten()
            val=acc(g,b,s['output'])
            print(g['nodes'][t['node']]['name'],t['path'],s.get('interpolation','lin'),len(ts),ts[0],ts[-1],val.min(0).round(3),val.max(0).round(3))
