"""Bake Blender local rotations. Copy the original non-motion chunks byte for byte."""
from controls import *
import copy

def keytimes(n):
    L=clips[n]
    T=np.unique(np.concatenate([t for t,q in src.anim[n].values()])).round(4)
    # Sample each swing more densely. Both branches use the very same pre-fork grid.
    T=T[T>impact(n)]
    extra=np.arange(28,35,.2) if n!='quake' else np.r_[np.arange(31,36,.2),41.9,np.arange(55,60,.2),18.6]
    return np.unique(np.round(np.r_[0,.005,np.arange(.5,impact(n),.5),14.4,28.2,extra,np.arange(L+1),T,L-.005],4))

def solve_action(n,local):
    t=keytimes(n);ps=controls(n,t)
    pos,R=arrays(ps)
    loc,rot=src.sample(n,t)
    if 'spare' in n:
        common=t<=28.2
        loc[common],rot[common]=src.sample(n.replace('spare','press'),t[common])
    use=(t>0)&(t<impact(n))
    if n=='quake':use|=(t>41.9)&(t<60)
    idx=base.idx
    # Blender pose deltas in rest-bone space
    for j in bones:
        par,h,_=bones[j];i=idx[j];idn=base.ids[i]
        if par is None:continue
        take=use.copy()
        if n=='press' and j in ('armR','foreR','handR','fingersR','fingers2R','thumbR'):take|=(t>=33)&(t<35)
        if n.startswith('low') or n=='quake':
            if j in ('hips','legL','legR','shinL','shinR','footL','footR'):continue
        r=local[j]
        q=quat(base.rot[idn])@r.T@R[take,idx[par]].transpose(0,2,1)@R[take,i]@r
        rot[take,idn]=[mq(m) for m in q]
        if j in ['hips','hill']:
            loc[take,idn]=base.loc[idn]+(pos[take,i]-h)@r@quat(base.rot[idn]).T
    # Preserve the source's exit motion until the final subframe. The two
    # approaches to the seam must have matching tangent and pose.
    loc[-1]=loc[0];rot[-1]=rot[0]
    for j in base.ids:
        for i in (1,-2):loc[i,j]=loc[0,j];rot[i,j]=rot[0,j]
        signs=np.where((rot[:-1,j]*rot[1:,j]).sum(1)<0,-1.,1.)
        rot[1:,j]*=np.cumprod(signs)[:,None]
    return t,loc,rot

def package(actions):
    g=copy.deepcopy(base.g)
    g['animations']=[];g['accessors']=g['accessors'][:19];g['bufferViews']=g['bufferViews'][:20]
    buf=bytearray(base.buf[:base.g['bufferViews'][20]['byteOffset']])
    def acc(data,kind):
        a=np.asarray(data,'<f4')
        spec=dict(bufferView=len(g['bufferViews']),type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        return len(g['accessors'])-1
    for n,(t,loc,rot) in actions.items():
        # 0.94 rounds down as a float32. Bracket the exact time with
        # identical poses so the first unequal interpolation starts later.
        if n!='quake':
            at94=int(np.argmin(abs(t-28.2)))
            t=np.insert(t,at94+1,28.20006)
            loc=np.insert(loc,at94+1,loc[at94],axis=0)
            rot=np.insert(rot,at94+1,rot[at94],axis=0)
        track=dict(name=n,channels=[],samplers=[]);g['animations'].append(track)
        key=acc(t/30,'SCALAR')
        def channel(idn,path,a):
            track['channels'].append(dict(sampler=len(track['samplers']),target=dict(node=idn,path=path)))
            track['samplers'].append(dict(input=key,output=acc(a,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for j,idn in zip(base.names,base.ids):
            channel(idn,'rotation',rot[:,idn])
            if j in ('root','hips','hill'):channel(idn,'translation',loc[:,idn])
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    with open(dest,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
