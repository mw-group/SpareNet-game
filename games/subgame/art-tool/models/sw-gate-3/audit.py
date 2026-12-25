# Rasterize the actual GLB triangle streams at fixed orthographic angles.
# Work in encoded colour values as the unlit game's art target specifies.
def decode(name):
    b=Path('out/'+name+'.glb').read_bytes()
    sig,version,size,l,magic=struct.unpack('<4sIII4s',b[:20])
    assert (sig,version,size,magic)==(b'glTF',2,len(b),b'JSON')
    g=json.loads(b[20:20+l])
    blob=memoryview(b)[28+l:]
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==len(g['nodes'])==1
    assert g['materials'][0]['name']=='set' and g['meshes'][0]['name']=='hard'
    assert set(g['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    def buf(i):
        v=g['bufferViews'][i]
        return blob[v['byteOffset']:v['byteOffset']+v['byteLength']]
    assert buf(g['images'][0]['bufferView'])==jpg
    idx=np.frombuffer(buf(3),'<u2').reshape(-1,3)
    st=np.frombuffer(buf(2),'<f4').reshape(-1,2)
    p=np.frombuffer(buf(0),'<f4').reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
    ns=np.frombuffer(buf(1),'<f4').reshape(-1,3)
    assert np.max(abs(np.linalg.norm(ns,axis=1)-1))<.001
    assert 0<=st.min() and st.max()<=1,(name,st.min(),st.max())
    assert len(idx)==stats[name]['count']
    return p[idx],st[idx]*1024
def planar(p,t,view,w=240):
    scale,origin,axes=view
    a=(p-origin)@axes*scale+w/2
    z=np.full((w,w),-1e6,'f')
    v=np.zeros((w,w),'f')
    for tri,uvp in zip(a,t):
        A,B,C=tri
        d=B-A;e=C-A
        det=d[0]*e[1]-d[1]*e[0]
        if abs(det)<1e-5:continue
        l,b=np.maximum(0,np.floor(tri.min(0)[:2]).astype(int))
        r,h=np.minimum(w,np.ceil(tri.max(0)[:2]).astype(int))
        if l>=r or b>=h:continue
        x=np.arange(l,r)+.5-A[0]
        y=np.arange(b,h)[:,None]+.5-A[1]
        u=(x*e[1]-y*e[0])/det
        s=(y*d[0]-x*d[1])/det
        f=z[b:h,l:r]
        g=v[b:h,l:r]
        height=A[2]+u*d[2]+s*e[2]
        ok=(u>=0)&(s>=0)&(u+s<=1)&(height>f)
        if not ok.any():continue
        f[ok]=height[ok]
        a0,a1,a2=uvp
        U,V=(a0+(a1-a0)*u[ok,None]+(a2-a0)*s[ok,None]).astype(int).T
        g[ok]=luma[V,U]
    return v
def analyse(k):
    pairs=[decode(joinname(k,f)) for f in (0,1)]
    p=pairs[0][0].reshape(-1,3)
    origin=(p.min(0)+p.max(0))*.5
    comparisons=[]
    auditImages=[]
    vals=[[],[]]
    for az,el in [(0,0),(90,0),(180,0),(270,0),(33,24),(-32,10),(-154,34),(140,12),(0,89.99)]:
        a,h=np.deg2rad([az,el])
        axis=np.array([(cos(a),sin(a),0),(-sin(a)*sin(h),cos(a)*sin(h),cos(h)),(sin(a)*cos(h),-cos(a)*cos(h),sin(h))]).T
        view=112/np.max(abs(((p-origin)@axis)[:,:2])),origin,axis
        levels=[planar(*pair,view) for pair in pairs]
        for i,l in enumerate(levels):vals[i].append(l[l>0])
        aa,bb=[a>0 for a in levels]
        auditImages.append(np.stack([aa,(aa&bb),bb],axis=2).astype('f')[::-1]*191+27)
        comparisons.append(round(100*(aa&bb).sum()/max(1,(aa|bb).sum())))
    saveimg(np.hstack(auditImages),'tmp/mask-'+k+'.jpg')
    tones=[round(float(np.concatenate(y).mean()),1) for y in vals]
    print(k,tones,comparisons,flush=True)
    return dict(tones=tones,iou=comparisons)
jpg=Path('tmp/set.jpg').read_bytes()
luma=atlas.mean(2)
assert len(list(Path('out').glob('*.glb')))==22
quality={key:analyse(key) for key in limits}
Path('tmp/checks.json').write_text(json.dumps(quality,indent=1))
for name,me in models.items():
    if name.endswith('far'):continue
    p,_,t=meshdata(me)
    a,b,c=p.reshape(-1,3,3).transpose(1,0,2)
    u,v,w=1024*t.reshape(-1,3,2).transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    pixels=abs((v-u)[:,0]*(w-u)[:,1]-(w-u)[:,0]*(v-u)[:,1])*.5
    density=np.sqrt(pixels/area)
    print('Density',name,round(np.sqrt(pixels.sum()/area.sum())),round(float(density.min()),3),'min')
    assert density.min()>=100
    if 'low' in args:
        for i in np.where(density<100)[0][:14]:
            print(round(density[i]), np.round(a[i],3), np.round(b[i],3),np.round(c[i],3))
# Verify the seams on the fully encoded triangles. Bridge rail/deck end
# faces are forbidden at the module planes, including in the far version.
for k,axis,l,r in [('rail',0,-2,2),('ladder',2,0,1.8),('bridge',1,0,2),('eaves',0,-2,2)]:
    for far in [False,True]:
        name=joinname(k,far)
        points,st=decode(name)
        def border(x):
            mask=np.isclose(points[:,:,axis],x)
            assert not np.any(mask.all(1)),(name,x)
            return set(map(tuple,np.delete(points[mask],axis,axis=1).round(5)))
        left=border(l);right=border(r)
        assert left==right,(name,left,right)
        print(name,len(left),'boundary points')
