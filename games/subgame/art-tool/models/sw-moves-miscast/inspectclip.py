from contacts import *
import source
def playback():
    verify.DUR={n:d*30 for n,d in TIMES.items()}
    return Glb('out/sw-moves-miscast.glb')
def solo(p):
    j=list(bind).index(p)
    mask=(data[1][:,j]==1)
    y=((data[0][:,:3]-bind[p][0])@bind[p][1])[:,1]
    return np.where((y>y[mask].max()-.0001)&mask)[0]
SOLES={p+k:solo(p+k) for k in SIDES for p in ['shin','tip']}
def formid(n):
    if '-' in n:return FORM.index(n.split('-')[-1])
    return 1 if n in ('topple','stamp') else 2 if n in ('sweep','lash') else 0
def segment(x):
    ii=np.where(x)[0]
    return [i for i in np.split(ii,np.where(np.diff(ii)>1)[0]+1) if len(i)>=2]
STRIKERS={'stamp':'shinR','sweep':'tipR','lash':'tipL'}
def speed(n,pts,times):
    d=pts-np.array([travel(n,t) for t in times])[:,None]*Y
    vel=np.linalg.norm(np.diff(d,axis=0),axis=1)/np.diff(times)
    i=np.argmax(vel)
    return float(vel[i]),float((times[i]+times[i+1])/2)
def geometry():
    g,b=source.read('refs/sw-miscast.glb');G,B=source.read('out/sw-moves-miscast.glb')
    for j in g:
        if j not in ('animations','accessors','bufferViews','buffers'):assert g[j]==G[j]
    k=g['animations'][0]['samplers'][0]['input'];ix=g['accessors'][k]['bufferView']
    assert G['accessors'][:k]==g['accessors'][:k] and G['bufferViews'][:ix]==g['bufferViews'][:ix]
    assert b[:g['bufferViews'][ix]['byteOffset']]==B[:g['bufferViews'][ix]['byteOffset']]
    # Weld UV and shading duplicates only for this connected component count
    ind=np.unique(data[0][:,:3].round(6),axis=0,return_inverse=True)[1]
    graph=defaultdict(set)
    for tri in ind[data[2]]:
        for i in tri:graph[i].update(tri)
    count=0
    while graph:
        todo={next(iter(graph))}
        while todo:
            u=todo.pop()
            if u in graph:todo.update(graph.pop(u))
        count+=1
    return count
def audit(work,full=True):
    result={};summary={};strikes={};allhits={};slides={}
    for n,end in TIMES.items():
        times=work.clips[n][0]/30 if full else np.arange(round(end*30)+1)/30
        pts=[];floors=[];angles=[];gaps=[];hits=defaultdict(list);sole={p:[] for p in SOLES}
        ramps=[];reach=[];maxradius=0
        rows=[];root=0
        for idx,t in enumerate(times):
            f=work.pose(n,t*30)
            root=max(root,np.linalg.norm(f['root'][0]))
            P=skin(data,f)
            if n.startswith('open') and .35-1e-6<=t<=1.55:maxradius=max(maxradius,max(np.linalg.norm(P[:,:2],axis=1)))
            floors.append(P[:,2].min())
            for p,ids in SOLES.items():
                sole[p].append(P[ids]-Y*travel(n,t))
            for k in SIDES:
                for a,b in [('arm','fore'),('fore','tip'),('leg','shin')]:
                    angles.append(unit(f[a+k][1][:,1])@unit(f[b+k][1][:,1]))
                    gaps.append(np.linalg.norm(tail(f,a+k)-f[b+k][0]))
            if n in WINDOWS:pts.append(tail(f,STRIKERS.get(n,'tipL')))
            for pair in collisions(P):hits['/'.join(pair)].append(idx)
        allhits[n]=sum(map(len,hits.values()))
        print(n, 'hits',[(a,[round(float(times[i]),4) for i in h[:10]]) for a,h in hits.items()],flush=True)
        summary[n]=[float(min(floors)),float(np.degrees(np.arccos(min(angles)))),float(max(gaps)),float(root),float(maxradius)]
        if n in WINDOWS:
            ts=np.arange(round(end*30)+1)/30
            strikes[n]=(speed(n,np.array(pts),times),speed(n,np.array([tail(work.pose(n,t*30),STRIKERS.get(n,'tipL')) for t in ts]),ts))
            print('speeds',strikes[n])
        slides[n]=[]
        if n in list(TIMES)[:11]:
            for key,cloud in sole.items():
                cloud=np.array(cloud)
                # Find continuous stance on flat soles, including planted arm tips.
                landed=(np.mean(cloud[:,:,2],axis=1)<.002)
                for ii in segment(landed):
                    if times[ii[-1]]-times[ii[0]]<.0166:continue
                    delta=np.max(np.linalg.norm(np.ptp(cloud[ii],axis=0),axis=1))
                    slides[n].append((key,float(times[ii[0]]),float(times[ii[-1]]),float(delta)))
        print('stats',np.round(summary[n],6),[(k,round(t,3),round(u,3),round(d*1000,3)) for k,t,u,d in slides[n]])
    return summary,strikes,allhits,slides
if __name__=='__main__':
    print('shells',geometry())
    work=playback()
    import json
    r=audit(work)
    Path('tmp/stats.json').write_text(json.dumps(r,indent=2))
