from runtime import *
from check import cross,sets,collide
def regions(m):
    p,fs,w,u=meshes[m]
    d=sets[m][2]
    mask=np.char.startswith(d,('shin'))|np.char.startswith(d,'foot')
    return fs[(mask&(p[:,2]<.85))[fs].all(1)],sets[m][1]
legsets=[regions(i) for i in range(2)]
def intersections(p,a,b):
    tr=p[np.vstack((a,b))]
    box=np.ascontiguousarray(np.hstack([tr.min(1),tr.max(1)]))
    r=np.empty(len(a),'i')
    n=collide(p.ctypes.data,len(a),len(b),a.ctypes.data,b.ctypes.data,box.ctypes.data,r.ctypes.data)
    return r[:n]
def contact(n,t,k):
    if n=='bellyfall':
        if t<=8 or t>=91:return 'flat'
        if t<=31.5:return 'toe'
        return ''
    if n=='gulp':
        a,b=(32,38) if k=='L' else (27,32)
        return 'flat' if t<=a or t>=b else ''
    if n=='stamp' and k=='L' and 5<t<32:return ''
    if n=='notice' and ((k=='R' and (15<t<27 or 39<t<51)) or (k=='L' and 27<t<39)):return ''
    if n=='open':return 'flat' if t<=17+sides[k] else ('seat' if t>=29+sides[k] else '')
    if n=='killed':return 'seat'
    if n=='rise':return 'seat' if t<=13+.45*sides[k] else ('flat' if t>=23+.45*sides[k] else '')
    if n=='retch' and t>80:return ''
    return 'flat'
def hinge(M):
    # Fold from extension in the bind plane. Cross the two directed links,
    # and project on the transported hinge normal, keeping the bend sign.
    def dirs(a,b):
        A=M[:,list(bones).index(a),:3,:3]; B=M[:,list(bones).index(b),:3,:3]
        u,v=unit(axis(a)),unit(axis(b))
        d=A@u;e=B@v
        normal=A@unit(np.cross(u,v))
        return np.degrees(np.arctan2(np.sum(np.cross(d,e)*normal,axis=1),np.sum(d*e,axis=1)))
    return [np.concatenate([dirs(a+k,b+k) for k in sides]) for a,b in [('leg','shin'),('arm','fore')]]
def checkall(step=.25,strict=False):
    link=links()
    stats={}
    low=[];slips=[];turns=[];floors=[];arms=[];legs=[];impacts={};loops={};ranges=[]
    for n,end in clips.items():
        ts=np.arange(0,end+.1*step,step)
        mat=matrices(n,ts)
        ang=hinge(mat);ranges.append([[a.min(),a.max()] for a in ang])
        c=[];l=[];f=[];slip=[];track=[];prev={};vel=[]
        for t,(p,m) in zip(ts,player(n,ts)):
            f.append(p[:,2].min())
            if t%1==0 or strict or t in bank[n][0]:
                ix=cross(p,m)
                if len(ix):c.append((t,len(ix)))
                j=intersections(p,*legsets[m])
                if len(j):l.append((t,len(j)))
            if n in hits:track.append(hitpoint(n,p)-Y*travel(n,t))
            if n in ('weigh','eat') and t in (0,1,end-1,end):vel.append(p)
            for k,s in sides.items():
                mode=contact(n,t,k)
                if (n=="retch" and t==78) or not mode or k not in prev or prev[k][0]!=mode:
                    mask=(meshes[m][0][:,2]<.001)&(meshes[m][0][:,0]*s>0)
                    if mode=='toe':mask&=meshes[m][0][:,1]<-.82
                    prev[k]=(mode,mask,p[mask]-Y*travel(n,t))
                if mode:
                    mode,mask,ref=prev[k]
                    slip.append((np.linalg.norm(p[mask]-Y*travel(n,t)-ref,axis=1).max()*1000,t,k))
        if track:
            speed=np.linalg.norm(np.diff(track,axis=0),axis=1)*30/step
            j=speed.argmax()
            u=(ts[j]+ts[j+1])/60
            impacts[n]=(u,speed[j])
        if vel:
            mismatch=(vel[1]-vel[0])-(vel[3]-vel[2])
            loops[n]=[np.linalg.norm(mismatch,axis=1).max()*1000,np.linalg.norm(mismatch,axis=1).mean()*1000]
        print(n,'floor',round(1000*min(f),2),ts[np.argmin(f)],'slip',round(max(slip)[0],2),max(slip)[1:],'angles',np.round(ranges[-1],2).flatten(),'arms',c[:5],len(c),'legs',l[:5],len(l),flush=True)
        if track:print('peak',impacts[n])
        if vel:print('loop',loops[n])
        stats[n]=[min(f)*1000,max(slip)[0],len(c),len(l)]
    print(np.min(ranges,axis=0),np.max(ranges,axis=0))
    return link,stats,impacts,loops,np.array(ranges)
if __name__=='__main__':checkall(.25)
