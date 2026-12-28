"""Fit the soft parts to the fixed motion library. Work in millimetres."""
import numpy as np
import model as M
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import collections
def fit(mesh,pose,arm,actions,full=False):
    names=[b.name for b in arm.pose.bones]
    mats=[];samples=[]
    for a in actions:
        for fr in range(0,int(a.frame_range[1])+1,1 if full else 4):
            pose(a.name,fr)
            samples.append((a.name,fr))
            mats.append([b.matrix @ b.bone.matrix_local.inverted() for b in arm.pose.bones])
    pose(None)
    mats=np.array(mats,dtype='f')[:,:,:3,:];mats[:,:,:,3]*=1000
    v=np.array(M.V,'f')
    rest=np.c_[v,np.ones(len(v),'f')]
    orig=np.array([[w.get(b,0) for b in names] for w in M.W],'f')
    faces=[tuple(p.vertices) for p in mesh.polygons]
    def zone(i):
        tag=M.T[i];x=v[faces[i][0],0]
        if tag in ('sleeve','hand'):return 'arm'+('+' if x>0 else '-')
        if tag in ('feet','legs'):return 'leg'+('+' if x>0 else '-')
        if tag in ('wrap','end','keeper'):return 'scarf'
        if tag in ('shirt','pelvis'):return 'trunk'
        if tag=='tail':return 'tail'
        return 'skull'
    gr=collections.defaultdict(list)
    for i,f in enumerate(faces):gr[zone(i)].append(f)
    vs={k:sorted({i for f in group for i in f}) for k,group in gr.items()}
    # Small corrective influences, from the joint's chain only
    budget=np.zeros(len(v),'f')
    keys=np.zeros_like(orig)
    for i,(tags,w) in enumerate(zip(M.region,M.W)):
        bs=[]
        sid='.L' if v[i,0]>0 else '.R'
        if tags & {'sleeve','hand'}:
            bs=['chest']+[s+sid for s in ('shoulder','arm1','arm2','hand')]
            budget[i]=.195 if 'sleeve' in tags else .108
        if tags & {'feet','legs'}:
            bs=['hips']+[s+sid for s in ('leg1','leg2','foot')]
            budget[i]=.225 if 'legs' in tags else .145
        if tags=={'feet'}:budget[i]*=.68
        if tags=={'pelvis'} and abs(v[i,0])>58:
            bs=['hips','spine','leg1'+sid];budget[i]=.132
        if tags=={'ears'}:
            bs=['head','ear1'+sid];budget[i]=.22
        if tags=={'tail'}:bs=['hips','tail1','tail2','tail3'];budget[i]=.13
        if 'end' in tags:bs=['spine','chest','neck'];budget[i]=.15
        for b in bs:keys[i,names.index(b)]=1
    edges=np.array([e.vertices[:] for e in mesh.edges])
    src,dst=np.vstack([edges,edges[:,::-1]]).T
    deg=np.bincount(src,minlength=len(v)).clip(1)[:,None]
    allowed=np.where(keys.sum(axis=1)>0)[0]
    def heat(delta,passes):
        for j in range(passes):
            n=np.zeros_like(delta)
            np.add.at(n,dst,delta[src])
            delta=.47*delta+.53*n/deg
        return delta
    def skinned(w):
        pos=np.zeros((len(mats),len(v),3),'f')
        for j in range(len(names)):
            sel=np.where(w[:,j]>0)[0]
            if len(sel):pos[:,sel,:]=pos[:,sel,:]+(mats[:,j]@rest[sel].T).transpose(0,2,1)*w[None,sel,j,None]
        return pos
    def distances(pos):
        corrections=[];worst={};tot=collections.Counter()
        assert np.isfinite(pos).all()
        for t,p in enumerate(pos):
            trees={}; verts=p.tolist()
            limits={k:(p[vi].min(axis=0),p[vi].max(axis=0)) for k,vi in vs.items()}
            for g,h in [('skull','arm+'),('skull','arm-'),('trunk','arm+'),('trunk','arm-'),('scarf','arm+'),('scarf','arm-'),('leg+','arm+'),('leg-','arm-'),('trunk','leg+'),('trunk','leg-'),('leg+','leg-'),('arm+','arm-'),('skull','tail'),('arm-','tail'),('leg-','tail'),('scarf','leg+'),('scarf','leg-')]:
                if (limits[g][0]>limits[h][1]).any() or (limits[h][0]>limits[g][1]).any():continue
                for a in (g,h):
                    if a not in trees:trees[a]=BVHTree.FromPolygons(verts,gr[a])
                pairs=[(l,r) for l,r in trees[g].overlap(trees[h]) if set(gr[g][l]).isdisjoint(gr[h][r])]
                if not pairs:continue
                for a,b,o in [(g,h,1),(h,g,0)]:
                    if b=='trunk' and a.startswith("arm"):continue
                    inds=set(i for ij in pairs for i in gr[b][ij[o]])
                    inds.update(n for i in list(inds) for n in M.neighbor[i] if n in vs[b])
                    for i in inds:
                        q,n,fi,d=trees[a].find_nearest(verts[i],92.)
                        if q==None or d<=10:continue
                        if sum((x-y)*z for x,y,z in zip(verts[i],q,n))>-.88*d:continue
                        tri=gr[a][fi]
                        if i in tri or any(j in M.neighbor[i] for j in tri):continue
                        if ((v[i]-v[tri[0]])**2).sum()<94**2:continue
                        if d>20:tot[g+'/'+h]+=1
                        worst[g+'/'+h]=max(worst.get(g+'/'+h,(0,0)),(round(d),t))
                        if budget[i]>0 or allowance[i]>0:corrections.append((t,i,n[:],d))
                        for j in tri:
                            if (budget[j]>0 or allowance[j]>0) and ((p[j]-q[:])**2).sum()<60**2:
                                corrections.append((t,j,(-n)[:],d*.72))
        print('contacts',len(corrections),sum(tot.values()),' | '.join(f'{k} {d} {samples[t][0]} {samples[t][1]}' for k,(d,t) in worst.items() if d>22),flush=True)
        return corrections
    # Smooth a small amount of room into the inside of bending joints.
    # The atlas is laid out on the original, relaxed silhouette.
    allowance=np.zeros(len(v))
    for idx,rg in enumerate(M.region):
        x,y,z=v[idx]
        if rg=={'sleeve'}:allowance[idx]=16
        if rg=={'hand'}:allowance[idx]=9
        if rg=={'legs'}:allowance[idx]=15
        if rg=={'feet'}:allowance[idx]=14
        if rg=={'pelvis'}:allowance[idx]=8
        if rg=={'shirt'}:allowance[idx]=6
        if rg=={'tail'}:allowance[idx]=11
        if rg=={'ears'}:allowance[idx]=9
        if rg=={'end'}:allowance[idx]=6
        if z<30:allowance[idx]=4
    w=orig.copy();add=np.zeros_like(orig)
    for loop in range(9):
        pos=skinned(w)
        c=distances(pos)
        if not c or loop==8:break
        t,i,n,d=zip(*c);i=np.array(i);t=np.array(t)
        # Project motion along each local contact normal
        dx=np.einsum('njab,nb,na->nj',mats[t],rest[i],np.array(n,'f'))-np.sum(pos[t,i]*n,axis=1)[:,None]
        dx=dx*keys[i]
        g=np.zeros_like(w)
        norm=np.zeros((len(v),1),'f')
        # retain the worst cases with enough support to avoid jitter
        loss=(np.clip(d,10,63)-10)[:,None]
        np.add.at(g,i,dx*loss**1.65)
        np.add.at(norm,i,np.maximum(150**2,np.max(abs(dx),axis=1)**2)[:,None]*loss**.65)
        g/=norm.clip(1)
        dense=np.einsum('ij,ijkl->ikl',w[i],mats[t,:,:,:3])
        local=np.einsum('ijk,ij->ik',dense,n)
        shift=np.zeros_like(v)
        prop=np.zeros((len(v),1))
        np.add.at(shift,i,local*loss**2)
        np.add.at(prop,i,loss)
        move=heat(shift/np.maximum(prop,15),3)
        offset=heat(rest[:,:3]-v+.59*move,1)
        offset*=np.minimum(1,allowance/(np.linalg.norm(offset,axis=1)+.00001))[:,None]
        offset[v[:,2]<30,2]=0
        rest[:,:3]=v+offset
        add+=.86*g
        add=heat(add.clip(0),2).astype('f')*keys
        add*=np.minimum(1,budget/(add.sum(axis=1)+1e-8))[:,None]
        w=orig*(1-add.sum(axis=1)[:,None])+add
        # never exceed a four-way blend
        drop=np.argsort(-w,axis=1)[:,4:]
        np.put_along_axis(w,drop,0,axis=1)
        w/=w.sum(axis=1)[:,None]
    # Keep the two soles level and remove local kinks where the legs
    # meet the gusset, while keeping the two legs animated independently.
    limb=[i for i,region in enumerate(M.region) if region & {'legs','feet','hand','sleeve'}]
    delta=rest[:,:3]-v
    smoothed=heat(delta,2)
    for i in limb:
        if 'feet' in M.region[i] and v[i,2]<46:smoothed[i,2]=0.
        target=v[i]*[-1,1,1]
        mirror=np.argmin(np.sum((v-target)**2,axis=1))
        shift=delta[i]*.49+smoothed[i]*.51
        if np.linalg.norm(v[mirror]-target)<6:
            shift=shift*.60+(.55*delta[mirror]+.45*smoothed[mirror])*[-1,1,1]*.40
        rest[i,:3]=v[i]+shift
    for idx in range(len(v)):
        if 'legs' in M.region[idx] and abs(v[idx,0])<60 and 118<v[idx,2]<217:
            rest[idx,:3]=rest[idx,:3]*.64+rest[list(M.neighbor[idx]),:3].mean(axis=0)*.36
    for i in np.where(allowance>0)[0]:
        M.V[i]=Vector(rest[i,:3])
    for i in allowed:
        M.W[i]={b:float(x) for b,x in zip(names,w[i]) if x>0}
