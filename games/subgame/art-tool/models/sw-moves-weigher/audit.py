"""Measurements on the delivered skin, in metres and seconds. Run with python3 audit.py."""
from stage import *
import json
a=Asset('out/sw-moves-weigher.glb')
assert a.buf[:635920]==src.buf[:635920]
for k in ('nodes','skins','meshes','materials','images','textures','scenes'):
    assert a.g[k]==src.g[k]
assert a.g['bufferViews'][:14]==src.g['bufferViews'][:14] and a.g['accessors'][:13]==src.g['accessors'][:13]
assert list(a.clips)==list(lengths)
a.texture()
def shells(faces):
    vertices={}
    for face in faces:
        s=set(face)
        for i in face:s.update(vertices.get(i,()))
        for i in s:vertices[i]=s
    return len(set(map(id,vertices.values())))
_,weld=np.unique(a.P.round(6),axis=0,return_inverse=True)
print('shells',shells(weld[a.f[:412]]),shells(weld[a.f[412:]]))
def point(pal,n,x=None):
    if x is None:x=bones[n][1]
    return pal[:,a.names.index(n)]@np.r_[x,1.]
def peak(pts,ts):
    vel=np.linalg.norm(np.diff(pts,axis=0),axis=1)*30/np.diff(ts)
    k=vel.argmax()
    return ts[k+1]/30,vel[k]
def flex(p,n,m,l):
    h=p[:,a.names.index(n),:,:3]
    q=point(p,n);u=point(p,m)-q;v0=point(p,l)-point(p,m)
    bend=np.degrees(np.arccos(np.clip((u*v0).sum(1)/np.linalg.norm(u,axis=1)/np.linalg.norm(v0,axis=1),-1,1)))
    normal=np.cross(bones[m][1]-bones[n][1],bones[l][1]-bones[m][1])
    sign=np.sum((h@unit(normal))*np.cross(u,v0),axis=1)
    return bend*np.sign(sign)
stable={
 'dip':{'R':[(0,19),(27,48),(56,63)],'L':[(0,33),(46,63)]},
 'round':{'R':[(0,22.8),(43,49),(59,69)],'L':[(0,22.8),(51,69)]},
 'kick':{'R':[(0,1),(38,42)]},
 'open':{'R':[(0,10),(22,66)],'L':[(0,21),(33,66)]},
 'rise':{'R':[(0,18),(30,33)],'L':[(0,7),(19,33)]},
 'die':{'R':[(0,1),(13,36),(66,90)],'L':[(0,12),(24,36),(66,90)]}}
strike={'dip':'dish','tail':'poise','round':'dish','kick':'footR'}
stats={};slips=[];startdev=[];quiets=[];total=0
for n,d in lengths.items():
    times,tracks=a.clips[n]
    assert all((i,'rotation') in tracks for i in a.ids)
    assert np.all(np.diff(times)>0)
    for (joint,path),q in tracks.items():
        assert np.isfinite(q).all()
        if path=='rotation':
            assert np.max(abs(np.linalg.norm(q,axis=1)-1))<.00001
            assert (q[1:]*q[:-1]).sum(1).min()>0
    assert np.max(abs(tracks[a.ids[0],'translation']))==0
    assert np.max(abs(tracks[a.ids[0],'rotation']-tracks[a.ids[0],'rotation'][0]))==0
    assert abs(times[-1]-d)<.0001
    # Every baked sample plus the quarter frames and extra samples through impact.
    ts=np.unique(np.round(np.r_[times,np.arange(0,d+.01,.25)],4))
    total+=len(ts)
    pals=np.array([a.palette(n,t) for t in ts])
    xyz=np.array([a.skin(q) for q in pals])
    if n not in ('killed','rise'):startdev.append(np.max(abs(xyz[0]-src.sample('waits',0))))
    if n not in ('open','killed','die'):startdev.append(np.max(abs(xyz[-1]-src.sample('waits',0))))
    quiets.extend([np.max(abs(xyz[0]-xyz[1])),np.max(abs(xyz[-2]-xyz[-1]))])
    travel=np.zeros((len(ts),3))
    if n=='dip':travel[:,1]=.5*np.clip((ts-18)/9,0,1)
    slip=0.
    for k in sides:
        footmask=(a.W[:,a.names.index('foot'+k)]>.99)&(a.P[:,2]<.074)
        points=xyz[:,footmask]+travel[:,None]
        for start,end in stable.get(n,{}).get(k,[(0,d)]):
            plant=points[(ts>=start)&(ts<=end)]
            slip=max(slip,np.linalg.norm(plant-plant[0],axis=2).max()*1000)
        if n=='round' and k=='L':
            toe=points[(ts>=26)&(ts<=43)]
            ix=np.argmin(toe[len(toe)//2,:,2])
            print('pivot z',toe[:,ix,2].min(),toe[:,ix,2].max())
            slip=max(slip,np.linalg.norm(toe[:,ix]-toe[0,ix],axis=1).max()*1000)
    slips.append(slip)
    knee=np.hstack([flex(pals,'leg'+k,'shin'+k,'foot'+k) for k in sides])
    elbow=np.hstack([flex(pals,'arm'+k,'fore'+k,'hand'+k) for k in sides])
    swing=max(np.degrees(np.arccos(np.clip(pals[:,a.names.index(b),2,2],-1,1))).max() for b in ['dish','poise'])
    stats[n]=dict(floor=xyz[:,:,2].min()*1000,slip=slip,kmin=knee.min(),kmax=knee.max(),emin=elbow.min(),emax=elbow.max(),swing=swing)
    if n in strike:
        b=strike[n];end=bones[b][2] if b!='footR' else bones[b][1]+v(.019,.07,-.091)
        pts=point(pals,b,end)
        stats[n]['time'],stats[n]['speed']=peak(pts+travel,ts)
        print(n,'strike',pts[(abs(ts-(27 if n!='kick' else 20))).argmin()])
    if n=='round':
        u=pals[:,a.names.index('hips'),:,:3]@X
        print('yaw',np.degrees(np.unwrap(np.arctan2(-u[:,1],u[:,0])))[-1])
    print(n,*(k+'='+str(round(float(x),5)) for k,x in stats[n].items()),flush=True)
for x,y in [('open','killed'),('killed','rise')]:
    startdev.append(np.max(abs(a.sample(x,lengths[x])-a.sample(y,0))))
assert max(slips)<20 and max(startdev)<.00001 and max(quiets)<.00001
for name,(start,stop) in dict(dip=(.90,1.02),tail=(.90,1.02),round=(.80,1.05),kick=(.6,.7)).items():
    assert start<=stats[name]['time']<=stop
print(total,'max slip mm',max(slips),'join mm',max(startdev)*1000,'end difference',max(quiets))
json.dump({'total':total,'stats':stats,'match':max(startdev)*1000,'seam':max(quiets)},open('tmp/audit.json','w'),indent=2)
