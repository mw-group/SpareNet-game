"""Join to the approved data in vertex space. No body vertices are re-sampled."""
import json,numpy as np
def box(p,tag):
    return np.array(p['box'][str(next(i for i,c in enumerate(p['charts']) if c[0]==tag))])
def selection(g,p,include_neck):
    keep=g['mat']==0
    if include_neck:
        x,y,w,h=box(p,'neck')
        a,b=(g['uv'][g['tri']].mean(1)*4096).T
        keep|=(a>x)&(a<x+w)&(b>y)&(b<y+h)
    return keep
def boundary(g,keep):
    t=g['ids'][g['tri']]
    return np.intersect1d(t[keep],t[~keep])
def combine(stage):
    old=dict(np.load('tmp/approved/'+stage+'.npz'))
    g=dict(np.load('tmp/'+stage+'.npz'))
    src=json.load(open('tmp/approved/pages.json'))
    dst=json.load(open('tmp/pages.json'))
    far=stage=='far'
    keep=selection(old,src,far)
    bod=selection(g,dst,False)
    if far:
        # The decimated scalp has an open rim at the top of the neck.
        t=g['ids'][g['tri']]
        a,n=np.unique(np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1),axis=0,return_counts=True)
        rim=np.unique(a[n==1])
        assert len(rim)==36,len(rim)
        # remap existing throat UVs from the original neck rectangle
        u=old['uv'];h=np.unique(old['tri'][keep&(old['mat']==1)])
        b=box(src,'neck');q=box(dst,'neck')
        u[h]=(((u[h]*4096-b[:2])/b[2:])*q[2:]+q[:2])/4096
    else:rim=boundary(g,bod)
    base=boundary(old,keep)
    sel=np.unique(old['ids'][old['tri'][keep]])
    new=np.unique(g['ids'][g['tri'][~bod]])
    new=np.setdiff1d(new,rim)
    remap=np.zeros(len(old['vert']),'i')
    remap[sel]=np.arange(len(sel))
    change=np.zeros(len(g['vert']),'i')
    change[new]=len(sel)+np.arange(len(new))
    dist=np.linalg.norm(g['vert'][rim,None]-old['vert'][base][None],axis=2)
    choose=dist.argmin(1)
    # Preserve cyclic order when the far neck has irregular half-edge spacing
    assert len(np.unique(choose))==len(base),(choose,base)
    change[rim]=remap[base[choose]]
    print('Join',stage,len(base),len(rim),'max adjustment',dist.min(1).max())
    out={}
    for key in ['vert','joints','weight','n']:
        out[key]=np.vstack([old[key][sel],g[key][new]])
    v=out['vert']
    v[len(sel):,2]+=(old['vert'][:,2].max()-v[:,2].max())*np.clip((v[len(sel):,2]-1725)/35,0,1)
    t=change[g['ids'][g['tri']]]
    valid=(~bod)&(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0])
    loops=old['tri'][keep].ravel();head=g['tri'][valid].ravel()
    out['ids']=np.r_[remap[old['ids'][loops]],change[g['ids'][head]]]
    out['tri']=np.arange(len(out['ids']),dtype='i').reshape(-1,3)
    out['mat']=np.r_[old['mat'][keep],g['mat'][valid]]
    for key in ['uv','tang','bs']:
        out[key]=np.concatenate([old[key][loops],g[key][head]])
    print('Complete',stage,np.bincount(out['mat']))
    np.savez('tmp/'+stage,**out)
