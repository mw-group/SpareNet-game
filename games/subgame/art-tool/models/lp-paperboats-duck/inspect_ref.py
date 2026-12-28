import struct,json,math
def read_glb(file):
    b=open(file,'rb').read()
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
def acc(j,b,idx):
    a=j['accessors'][idx]
    v=j['bufferViews'][a['bufferView']]
    fmt='<'+str(dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a["type"]])+{5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'}[a["componentType"]]
    return [struct.unpack_from(fmt,b,v.get('byteOffset',0)+a.get('byteOffset',0)+i*v.get('byteStride',struct.calcsize(fmt))) for i in range(a['count'])]
if __name__=='__main__':
    j,b=read_glb('refs/duck.glb')
    for i in range(2):print(j['accessors'][i])
    for i in range(0,60,4):print(i,acc(j,b,0)[i:i+4])
    print(acc(j,b,4)[:22])
    for a in j['animations']:
        print(a['name'])
        for c in a['channels']:
            s=a['samplers'][c['sampler']]
            x=acc(j,b,s['input'])
            y=acc(j,b,s['output'])
            node=j['nodes'][c['target']['node']]
            print(node['name'],c['target']['path'],x[0],x[-1],s.get('interpolation','LINEAR'))
            print(' '.join('('+','.join('%.3f'%z for z in value)+')' for value in y[::2]))
