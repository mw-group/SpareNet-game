"""Independent GLB audit. Only needs numpy and Python's standard library."""
from glbio import *
def quats(q):
    x,y,z,w=q.T
    return np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),
                 2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),
                 2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],axis=1).reshape(-1,3,3)
def connected(pos,faces):
    # Coincident UV and hard normal splits represent a single geometric point.
    _,idx=np.unique(np.round(pos,6),axis=0,return_inverse=True)
    parent=list(range(int(idx.max())+1))
    def root(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    for a,b,c in idx[faces]:
        parent[root(b)]=root(a)
        parent[root(c)]=root(a)
    return len({root(i) for i in range(len(parent))})
def tracks(nodes,parents,vals,K):
    mats=np.broadcast_to(np.eye(4),(K,len(nodes),4,4)).copy()
    for i,n in enumerate(nodes):
        mats[:,i,:3,3]=vals.get((i,'translation'),n['translation'])
        mats[:,i,:3,:3]=quats(vals.get((i,'rotation'),np.array([n['rotation']])))
        if i:mats[:,i]=mats[:,parents[i]]@mats[:,i]
    return mats

def subframes(nodes,parents,vals,K,sub=4):
    # glTF LINEAR is a spherical interpolation for rotations
    out={}
    u=np.arange(sub)[None,:,None]/sub
    for key,seq in vals.items():
        a=seq[:-1,None,:];b=seq[1:,None,:]
        if key[1]=='rotation':
            a=a/np.linalg.norm(a,axis=-1,keepdims=True);b=b/np.linalg.norm(b,axis=-1,keepdims=True)
            w=np.arccos(np.clip((a*b).sum(-1,keepdims=True),0,1))
            w=np.maximum(w,1e-8)
            samples=(np.sin(w*(1-u))*a+np.sin(w*u)*b)/np.sin(w)
        else:samples=a*(1-u)+b*u
        out[key]=np.vstack([samples.reshape(-1,seq.shape[1]),seq[-1:]])
    return tracks(nodes,parents,out,(K-1)*sub+1)

def image_size(data):
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return struct.unpack_from('>II',data,16)
    assert data.startswith(b'\xff\xd8')
    k=2
    while data[k]==255:
        tag=data[k+1]
        if tag in (192,193,194):return struct.unpack_from('>HH',data,k+5)[::-1]
        k+=2+struct.unpack_from('>H',data,k+2)[0]
    raise ValueError('JPEG missing image size')

def stance_slip(vertices,times,contact,vel,rung):
    # Unwrap the contact that crosses time zero. Compare identical vertices
    # over contiguous support, allowing the patch to roll along the sole.
    world=np.concatenate([vertices[:-1],vertices])
    time=np.r_[times[:-1],times[-1]+times]
    world+=time[:,None,None]*vel
    supported=np.r_[contact[:-1],contact]
    if rung:
        mask=np.broadcast_to(supported[:,None],world.shape[:2])
    else:
        y=world[:,:,1]
        mask=supported[:,None] & (y-y.min(axis=1,keepdims=True)<.002)
        world=world[:,:,[0,2]]
    biggest=0
    for k in np.where(mask.any(axis=0))[0]:
        valid=np.where(mask[:,k])[0]
        for span in np.split(valid,np.where(np.diff(valid)>1)[0]+1):
            if len(span)<2:continue
            pts=world[span,k,:]
            biggest=max(biggest,float(np.linalg.norm(pts[None]-pts[:,None],axis=-1).max()*100))
    return biggest

def audit(path='out/cv-moves.glb'):
    j,b=read(path)
    g,o=read('refs/cv-cop-1.glb')
    timing=json.loads(Path('tmp/timing.json').read_text())
    assert len(timing)==len(j['animations'])==42
    assert [a['name'] for a in j['animations']]==list(timing)
    assert all(j[k]==g[k] for k in ['nodes','materials','textures','samplers','skins','scenes'])
    inv=acc(j,b,0).reshape(-1,4,4).transpose(0,2,1)
    assert np.array_equal(inv,acc(g,o,0).reshape(-1,4,4).transpose(0,2,1))
    assert len(j['images'])==len(g['images'])==len(j['textures'])==6
    assert len(j['meshes'])==len(g['meshes'])==1
    assert len(j['meshes'][0]['primitives'])==len(g['meshes'][0]['primitives'])==3
    assert not any(k in j for k in ('cameras','extensions','extensionsUsed','extensionsRequired'))
    for image,ref in zip(j['images'],g['images']):
        img=view(j,b,image['bufferView'])
        assert img==view(g,o,ref['bufferView'])
        assert (image['name'],image['mimeType'])==(ref['name'],ref['mimeType'])
        assert image_size(img)==(4096,4096)
    for m,base in zip(j['materials'],[0,3,3]):
        pbr=m['pbrMetallicRoughness']
        assert pbr['baseColorTexture']['index']==base
        assert m['normalTexture']['index']==base+1
        assert pbr['metallicRoughnessTexture']['index']==m['occlusionTexture']['index']==base+2
    print('HD master verified: 40 joint nodes, hierarchy, bind matrices, materials and six 4096 maps match')
    pos=[];faces=[];jj=[];ww=[]
    for p,ref in zip(j['meshes'][0]['primitives'],g['meshes'][0]['primitives']):
        assert p['material']==ref['material'] and not ('targets' in p or 'extensions' in p)
        at={k:acc(j,b,i) for k,i in p['attributes'].items()}
        for k,a in at.items():assert np.array_equal(a,acc(g,o,ref['attributes'][k]))
        assert set(at)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        ii=acc(j,b,p['indices']);assert np.array_equal(ii,acc(g,o,ref['indices']))
        faces.append(ii.reshape(-1,3)+sum(map(len,pos)))
        pos.append(at['POSITION']);jj.append(at['JOINTS_0']);ww.append(at['WEIGHTS_0'])
    pos=np.vstack(pos);faces=np.vstack(faces);jj=np.vstack(jj);ww=np.vstack(ww)
    assert len(faces)<=40000 and np.isfinite(pos).all() and jj.max()<40
    assert abs(ww.sum(-1)-1).max()<1e-6
    shells=connected(pos,faces)
    print(len(faces),'triangles,',shells,'loose shells after position weld')
    nodes=j['nodes'][:-1]
    nt=len(nodes);assert nt==40
    parents={k:i for i,n in enumerate(nodes) for k in n.get('children',[])}
    count=0;worst=0;between=0;worst_name='';table=[];samples=0
    old_path=Path('out-low/cv-moves.glb')
    original={}
    if old_path.is_file():
        old,buf=read(old_path)
        assert old['nodes']==j['nodes'] and old['skins']==j['skins']
        assert np.array_equal(acc(old,buf,0),acc(j,b,0))
        original={a['name']:a for a in old['animations']}
        assert list(original)==list(timing)
    unchanged=0;changes={};deepest=0;between_name="";max_height=0;max_hand=0
    joins={}
    for a in j['animations']:
        name=a['name']
        t=timing[name]
        vel=np.array(t['vel'])[[0,2,1]]*[1,1,-1]
        ticks=np.array(t['ticks'])
        dur=ticks[-1]/30
        if t['loop']:count+=1
        K=len(ticks);samples+=K
        vals={}
        if original:
            prev=original[name]
            assert prev['extras']==a['extras'] and prev['channels']==a['channels']
            diff=[];prior={}
            for c in a['channels']:
                x=a['samplers'][c['sampler']];y=prev['samplers'][c['sampler']]
                assert np.array_equal(acc(j,b,x['input']),acc(old,buf,y['input']))
                v=acc(j,b,x['output']);base=acc(old,buf,y['output'])
                target=c['target']
                prior[target['node'],target['path']]=base.astype(float)
                if not np.array_equal(v,base):
                    diff.append((nodes[c['target']['node']]['name'],float(np.max(abs(v-base)))))
            if diff:changes[name]=diff
            else:unchanged+=1
        for c in a['channels']:
            s=a['samplers'][c['sampler']]
            assert s['interpolation']=='LINEAR'
            ts=acc(j,b,s['input'])[:,0]
            assert np.allclose(ts,ticks/30,rtol=0,atol=.0000002)
            v=acc(j,b,s['output']).astype(float)
            assert len(v)==K and np.isfinite(v).all()
            if t['loop']:assert np.array_equal(v[0],v[-1])
            target=c['target']
            if target['path']=='rotation':
                assert np.max(abs(np.linalg.norm(v,axis=-1)-1))<.000001
                assert np.all((v[1:]*v[:-1]).sum(1)>=0),name
            else:assert target['path']=='translation' and target['node']==1
            vals[target['node'],target['path']]=v
        mats=tracks(nodes,parents,vals,K)
        assert np.isfinite(mats).all() and np.allclose(mats[:,0],mats[0,0])
        if original:
            before=tracks(nodes,parents,prior,K)
            # Verify the carbine's path against the previous motion master.
            if name.startswith(('rifle-','stand-','pistol-')) or name in ('carry-low','draw'):
                for pt in ((0,0,0,1),(0,.096,.497,1),(0,.054,-.269,1)):
                    deviation=np.linalg.norm((before[:,29]-mats[:,29])@pt,axis=-1)
                    max_hand=max(max_hand,float(deviation.max()))
        if name.startswith('aim-'):
            q=(mats@inv)[:,5,:3,2][0]
            assert abs(q[1]-(.8660254 if name=='aim-up' else -.8660254))<.00001
        if name.endswith('-hold'):joins[name.split('-')[0]]=mats[0]
        if name.endswith(('-fire','-reload','-cut')) or name=='draw':
            goal=joins['pistol' if name=='draw' else name.split('-')[0]]
            assert np.max(abs(mats[-1]-goal))<.00001,name
            if name!='draw':assert np.max(abs(mats[0]-goal))<.00001,name
        if name=='throw':assert a['extras']['releaseSeconds']==.25
        if name.startswith('out-'):assert np.max(abs(mats[-1]-mats[-4]))<.000001
        if name=='jump':last=mats[-1]
        if name in ['air','land']:assert np.max(abs(last-mats[0]))<.000002
        if name=='rifle-hold' or name=='pistol-hold':
            look=mats[0,29,:3,2]
            assert np.linalg.norm(look-[0,0,1])<.000002,look
        largest=0;fine=0
        if float(np.linalg.norm(vel))>0:
            # Skin all sole vertices for both feet, unwrap a second cycle for contacts through frame zero.
            dense=subframes(nodes,parents,vals,K)
            for sign in [-1,1]:
                sel=(pos[:,1]<.061)&(pos[:,0]*sign>0)
                rest=np.column_stack([pos[sel],np.ones(sel.sum())])
                vv=np.einsum('fnijk,nk,ni->fnj',(mats@inv)[:,jj[sel],:3,:],rest,ww[sel])
                dense_v=np.einsum('fnijk,nk,ni->fnj',(dense@inv)[:,jj[sel],:3,:],rest,ww[sel])
                supported=np.array([str(sign) in c for c in t['contacts']])
                assert supported.any()
                rung=name=='ladder'
                if not rung:
                    h=vv[supported,:,1].min(axis=1)
                    max_height=max(max_height,float(abs(h).max()))
                    deepest=max(deepest,-float(dense_v[:,:,1].min()))
                locked=np.zeros(4*(K-1)+1,bool)
                locked[::4]=supported
                for r in (1,2,3):locked[r::4]=supported[:-1]&supported[1:]
                largest=max(largest,stance_slip(vv,ticks/30,supported,vel,rung))
                fine=max(fine,stance_slip(dense_v,np.arange(len(dense_v))/120,locked,vel,rung))
            if fine>between:between=fine;between_name=name
            print(name,'slip',round(largest,5),'cm, 120Hz',round(fine,5))
            if largest>worst:worst=float(largest);worst_name=name
        speed=np.linalg.norm(vel)
        sec=f'{dur:.3f}'.rstrip('0').rstrip('.') if dur else '0'
        kind='yes' if t['loop'] else 'pose' if K==1 else 'no'
        slip=f'{largest:.4f}' if speed>0 else '—'
        table.append(f'| `{name}` | {sec} | {kind} | {speed:.2f} | {slip} |')
    print("Maximum 120 Hz stance slip (cm)",between,between_name)
    print("Ground error at keys (mm)",max_height*1000,"between (mm)",deepest*1000,"max grip change (mm)",max_hand*1000)
    assert max_height<.00005 and max_hand<.00001
    print(count,'loops closed,',samples,'time samples, max slip cm',worst_name,worst)
    if original:print('Old actions, exact:',unchanged,'Adjusted:',list(changes.keys()))
    Path('tmp/report.json').write_text(json.dumps(dict(between_name=between_name,deepest=deepest,max_height=max_height,max_hand=max_hand,unchanged=unchanged,changes=changes,shells=shells,triangles=len(faces),count=count,between=between,samples=samples,worst=worst,worst_name=worst_name,table=table)))
if __name__=='__main__':audit()
