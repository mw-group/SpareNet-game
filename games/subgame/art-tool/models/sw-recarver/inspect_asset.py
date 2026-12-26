"""Read back joint channels, evaluate glTF skinning independently, and check the game file."""
import numpy as np,json,struct
from export import swap,mat,unit,contact,footprint,norm,mix
def check(ms,path='out/sw-recarver.glb'):
    data=open(path,'rb').read()
    magic,version,count,size=struct.unpack_from('<4sIII',data)
    assert len(data)==count and magic==b'glTF' and version==2
    g=json.loads(data[20:20+size]);buf=data[28+size:]
    def raw(n):
        v=g['bufferViews'][n];a=v['byteOffset'];return buf[a:a+v['byteLength']]
    def get(n):
        x=g['accessors'][n]
        return np.frombuffer(raw(x['bufferView']),{5121:'u1',5123:'<u2',5126:'<f4'}[x['componentType']]).reshape(x['count'],-1)
    assert len(g['images'])==1 and raw(g['images'][0]['bufferView'])[:2]==b'\xff\xd8'
    sk=g['skins'][0];joints=sk['joints'];nodes=g['nodes']
    inv=get(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    joint_names=[nodes[j]['name'] for j in joints];print('Skin',joint_names)
    par={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
    geom=[]
    for m,obj in zip(ms,g['meshes']):
        assert m.name==obj['name']
        d={n:get(k) for n,k in obj['primitives'][0]['attributes'].items()}
        assert set(d)=={'NORMAL','POSITION','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
        assert np.max(abs(np.linalg.norm(d['NORMAL'],axis=1)-1))<1e-5
        assert np.max(abs(d['WEIGHTS_0'].sum(1)-1))<1e-5
        assert d['TEXCOORD_0'].min()>0 and d['TEXCOORD_0'].max()<1
        geom.append(d)
    def palette(frame):
        W={0:np.eye(4)}
        for i in joints:
            n=nodes[i]
            M=np.eye(4)
            M[:3,:3]=mat(frame.get((i,'rotation'),n.get('rotation',[0,0,0,1])))
            M[:3,3]=frame.get((i,'translation'),n.get('translation',[0,0,0]))
            W[i]=W[par[i]]@M
        return np.array([W[i] for i in joints])@inv
    def coords(pal,d):
        bones=pal[d['JOINTS_0']]
        T=np.einsum('ijkl,ij->ikl',bones,d['WEIGHTS_0'])
        return (np.einsum('ijk,ik->ij',T[:,:3,:3],d['POSITION'])+T[:,:3,3])@swap
    default=palette({})
    print('Default',coords(default,geom[0]).min(0))
    assert abs(coords(default,geom[0])[:,2].min()-.02)<1e-5
    assert sum(m.count() for m in ms)<=2800
    for an in g['animations']:
        clip=an['name']
        tracks={}
        for ch in an['channels']:
            s=an['samplers'][ch['sampler']];assert s['interpolation']=='LINEAR'
            t=get(s['input']).ravel().astype(float)*30
            key=ch['target']
            tracks[key['node'],key['path']]=get(s['output']).astype(float)
        assert len(set(j[0] for j in tracks))==len(joints)
        assert np.all(np.diff(t)>0)
        def at(u):
            a=np.clip(t.searchsorted(u)-1,0,len(t)-2)
            q=np.clip((u-t[a])/(t[a+1]-t[a]),0,1)
            def interp(x):
                m=mix(x[a],x[a+1],q)
                return unit(m) if len(m)==4 else m
            return palette({k:interp(v) for k,v in tracks.items()})
        print(clip,'frames',t[-1],len(t),'closure',np.max(abs(at(0)-at(t[-1]))))
        from controls import idle,idle2,walk2
        fn=dict(idle=idle,idle2=idle2,walk2=walk2)[clip]
        err=0
        for i in range(0,len(t),3):
            if i==len(t)-2:continue
            f=fn(t[i])
            for m,d in zip(ms,geom):
                P=coords(at(t[i]),d);Q=m.pose(f)[m.ix]
                err=max(err,abs(P-Q).max())
        print('Position difference',err)
        assert err<1e-5
        if clip=='walk2':
            for k,(start,length,reach) in contact.items():
                n='foot'+k;i=joint_names.index(n)
                slip=[]
                # in contact, measure the active sole pivot in game space
                for u in np.arange(0,length+.0001,.0625):
                    ankle,theta=footprint(k,u)
                    pivot=np.array([0,.203 if theta>0 else -.071,-.076 if theta>0 else -.08])
                    M=at((start+u)%33)[i]
                    a=swap@np.array([.114 if k=='R' else -.114,reach,.08])
                    p=swap@np.array([.095 if k=='R' else -.095,0,.10])
                    C=M[:3,:3]@(p+swap@pivot)+M[:3,3]
                    E=a+swap@pivot-swap[:,1]*(u/15)
                    slip.append(norm(E-C))
                print(n,'worst planted slip mm',max(slip)*1000)
                assert max(slip)<.015
if __name__=='__main__':
    from export import assemble,init,idle
    import controls
    ms=assemble();init(ms);controls.hang+=.02-ms[0].pose(idle(0))[:,2].min()
    check(ms)
