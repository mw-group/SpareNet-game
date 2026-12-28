import numpy as np,struct,json
def parse(file):
    raw=open(file,'rb').read()
    n=struct.unpack_from("<I",raw,12)[0]
    g=json.loads(raw[20:20+n])
    def buf(i):
        b=g['bufferViews'][i]
        off=b.get('byteOffset',0)+n+28
        return raw[off:off+b['byteLength']]
    def acc(i):
        a=g['accessors'][i]
        return np.frombuffer(buf(a['bufferView']),{5126:'<f',5125:'<I',5123:'<H',5121:'B'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    return g,buf,acc
def parts(p,f):
    links=list(range(len(p)))
    def head(i):
        while links[i]!=i:
            links[i]=links[links[i]]
            i=links[i]
        return i
    ids={}
    for i,q in enumerate(p.round(5)):
        links[i]=ids.setdefault(tuple(q),i)
    for i,j,k in f:
        a,b,c=head(i),head(j),head(k)
        links[b]=links[c]=a
    parts={}
    for i in range(len(p)):parts.setdefault(head(i),[]).append(i)
    return sorted([np.array(l) for l in parts.values()],key=lambda l:-len(l))
if __name__=='__main__':
    for name in ['yard','ball']:
        g,buf,acc=parse('refs/'+name+'.glb')
        for m in g['meshes']:
            pr=m['primitives'][0]
            p=acc(pr['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
            if name=='ball':
                col=acc(2)
                print(col.min(0),col.max(0),np.unique(col,axis=0)[:10])
            f=acc(pr['indices']).reshape(-1,3)
            l=parts(p,f)
            print(m['name'],len(l))
            with open('tmp/'+m['name']+'.txt','w') as out:
                for n,i in enumerate(l):
                    q=p[i]
                    print('%4d %4d '%(n,len(i))+' '.join('%7.3f'%x for x in np.r_[q.min(0),q.max(0),q.ptp(0) if hasattr(q,'ptp') else np.ptp(q,axis=0)]),file=out)
