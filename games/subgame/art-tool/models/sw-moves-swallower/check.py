from choreography import *
import ctypes as ct
collide=ct.CDLL(os.path.abspath('tmp/proj.so')).collide
collide.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]+[ct.c_void_p]*4
def parts(m):
    p,fs,w,u=meshes[m]
    dom=np.array(list(bones))[w.argmax(1)]
    palm=np.array([n.startswith(('arm','fore','hand','thumb','fingers')) for n in dom])
    mask=(p[:,2]<3.1)&palm
    core=np.isin(dom,list(bones)[1:10]+['tail1','tail2'])
    keys=np.arange(len(p))>=(3482 if m else 3853)
    return fs[mask[fs].all(1)],fs[(core&~keys)[fs].all(1)],dom
sets=[parts(i) for i in range(2)]
def cross(p,m=0,detail=False):
    a,b,dom=sets[m]
    tr=p[np.vstack((a,b))]
    box=np.ascontiguousarray(np.hstack([tr.min(1),tr.max(1)]))
    r=np.empty(len(a),'i')
    n=collide(p.ctypes.data,len(a),len(b),a.ctypes.data,b.ctypes.data,box.ctypes.data,r.ctypes.data)
    if detail and n:
        print(np.unique(dom[a[r[:n]]],return_counts=True),p[a[r[:n]]].mean((0,1)).round(3))
    return r[:n]
def check(n):
    issues=[];last=None;vel=[]
    for t in range(clips[n]+1):
        f=sample(n,t);m=int(n=='retch' and t>=78);p=deform(f,m)
        foot=max([f.errors.get('foot'+k,0) for k in sides])
        a,b,d=sets[m]
        i=np.argmin(p[:,2])
        cs=cross(p,m)
        if len(cs) or foot>.0005 or p[i,2]<-.002:
            issues.append((t,'%s%s%s'%(' '.join(j+':'+str(l) for j,l in zip(*np.unique(d[a[cs,0]],return_counts=True))) if len(cs) else '',(' foot%.0f'%(foot*1000)) if foot>.0005 else '',(' '+d[i]+'<%.0f'%(1000*p[i,2])) if p[i,2]<-.002 else '')))
        if last:
            for j,(par,_,_) in bones.items():
                if not par:continue
                A=last.r[par].T@last.r[j];B=f.r[par].T@f.r[j]
                ang=degrees(acos(np.clip(((A.T@B).trace()-1)/2,-1,1)))
                vel.append((int(ang),j,t))
        last=f
    print(n, 'angles',sorted(vel,reverse=True)[:4])
    print(' '.join(str(t)+':'+txt for t,txt in issues))
if __name__=='__main__':
    for n in sys.argv[1:] or clips:check(n)
