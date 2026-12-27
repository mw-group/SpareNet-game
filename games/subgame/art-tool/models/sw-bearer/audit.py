"""Run with python3 -B audit.py after the sheet has been written."""
from core import *
from PIL import Image
from io import BytesIO
import csv
dst=File('out/sw-bearer.glb')
assert dst.joints==hero.joints and np.array_equal(dst.ibm,hero.ibm)
def skeleton(file):
    ns=file.nodes
    return {o['name']:([p['name'] for p in ns if i in p.get('children',[])],{k:v for k,v in o.items() if k!='children'}) for i,o in enumerate(ns) if 'mesh' not in o}
assert skeleton(dst)==skeleton(hero)
assert not dst.g.get('animations') and not dst.g.get('cameras')
assert len(dst.g['materials'])==len(dst.g['textures'])==len(dst.g['images'])==1
assert dst.g['materials'][0]['extensions']=={'KHR_materials_unlit':{}}
with Image.open(BytesIO(dst.jpg)) as im:
    assert im.format=='JPEG' and im.size==(768,768)
    im.verify()
with Image.open('out/sheet.png') as im:
    assert im.size[0]==1600 and im.format=='PNG'
    im.verify()
charts=[];area=0;total=0;table=[];shell_total=0
for m,k,limit in zip(dst.models,['head','body','arms','legs'],[1214,2923,884,1164]):
    assert m['name']=='bearer-'+k
    assert set(m)==set('name POSITION NORMAL TEXCOORD_0 WEIGHTS_0 JOINTS_0 f'.split())
    assert np.allclose(np.linalg.norm(m['NORMAL'],axis=1),1,atol=1e-5)
    assert np.allclose(m['WEIGHTS_0'].sum(1),1)
    assert m['WEIGHTS_0'].shape[1]==4 and m['WEIGHTS_0'].min()>=0
    assert m['JOINTS_0'].max()<32
    idx,f=weld(m)
    assert len(f)<=limit
    total+=len(f)
    e=Counter((a,b) for a,b in np.vstack([np.roll(f,k,1)[:,:2] for k in range(3)]))
    assert max(e.values())==1
    count=len(shells(f));shell_total+=count
    table.append(f"| {m['name']} | {len(f):,} | {count} |")
    for sub in shells(m['f']):
        t=m['TEXCOORD_0'][m['f'][sub]].astype(float)*768
        lo=t.min((0,1));hi=t.max((0,1))
        assert lo.min()>=3.99 and hi.max()<=764.01
        for a,b in charts:
            assert max((lo-b).max(),(a-hi).max())>=7.999,(m['name'],lo,hi,a,b)
        charts.append((lo,hi))
        A=np.linalg.det(t[:,1:]-t[:,:1]);assert np.all(A*A[0]>0)
        area+=np.abs(A).sum()*.5
assert total<=6100
def key(a):return {tuple(t) for t in np.rint(a.astype(float)*1e6).astype(int)}
# Face, fists, and soles retain the coordinates of the hero up to float roundoff.
for m,i,subset in [(0,0,np.setdiff1d(np.arange(390),np.r_[120:133,176:189,232:245])),(2,2,np.r_[120:228,348:456]),(3,3,np.r_[281:317,557:593])]:
    src=old(i)[0][subset]
    P=dst.models[m]['POSITION'].astype(float)*1000
    assert max(min(np.linalg.norm(P-p,axis=1)) for p in src)<.0003
data=list(csv.DictReader(open('tmp/measure.csv')))
assert Counter(x['clip'] for x in data)=={x['name']:8 for x in File('refs/hero.glb').g['animations']}
print(*table,sep='\n')
print(total,shell_total,len(charts),round(area/768**2*100,2),'%',len(dst.jpg),'bytes',len(data),'poses')
for k in list(data[0].keys())[2:]:
    x=max(data,key=lambda item:float(item[k]))
    other=max([t for t in data if 'roll' not in t['clip'] and 'fall' not in t['clip']],key=lambda item:float(item[k]))
    print(k,x[k],x['clip'],x['frame'],'nonroll',other[k],other['clip'])
# Compare skinning of the emitted float32 positions using the actual joint
# indices, ignoring the UV seam splits. Use each clip's own sampled times.
names,frames,D=np.load('tmp/poses.npz').values()
assert names.tolist()==[x['clip'] for x in data]
assert np.allclose(frames,[float(x['frame']) for x in data],atol=.00051)
worst=np.zeros(len(D))
for m in dst.models:
    idx,f=weld(m)
    E=np.unique(np.sort(np.vstack([np.roll(f,i,axis=1)[:,:2] for i in range(3)]),1),axis=0)
    P=m['POSITION'][idx].astype(float)*1000
    lengths=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)
    W=np.zeros((len(P),32))
    np.put_along_axis(W,m['JOINTS_0'][idx],m['WEIGHTS_0'][idx],1)
    Q=(W[:,:,None]*np.c_[P,np.ones(len(P))][:,None,:]).reshape(len(P),-1)
    poses=(D.transpose(0,2,1,3).reshape(len(D)*3,-1)@Q.T).reshape(len(D),3,len(P)).transpose(0,2,1)
    for i in range(0,len(D),96):
        p=poses[i:i+96]
        d=p[:,E[:,0]]-p[:,E[:,1]]
        stretch=np.sqrt(np.einsum('ijk,ijk->ij',d,d))/lengths
        worst[i:i+96]=np.maximum(worst[i:i+96],stretch.max(1))
assert np.allclose(worst,[float(x['edge']) for x in data],atol=.00006)
assert worst.max()<2
print('Decoded peak edge length ratio',worst.max())
# Check each triangle across the face. Only the back of the skull under
# the hair was simplified to make room for the twist.
p,w,f,t=old(0)
def tri_set(points,faces):
    keys=[tuple(v) for v in np.round(points.astype(float),6)]
    return {tuple(sorted(keys[i] for i in row)) for row in faces}
front=f[:712][np.all(p[f[:712],2]>0,1)]
model=dst.models[0]
assert tri_set(p/1000,front)<=tri_set(model['POSITION'],model['f'])
print('Face triangles matched',len(front))
# Slice the forearm at one-millimetre intervals perpendicular to the bone
# and compare the outermost surface available for shield attachment.
axis=unit(home['handL']-home['foreL'])
out=unit(np.cross([0,0,1],axis))
def section(file):
    m=file.models[2];idx,f=weld(m);P=m['POSITION'][idx]*1000.-home['foreL']
    E=np.unique(np.sort(np.vstack([np.roll(f,i,axis=1)[:,:2] for i in range(3)]),axis=1),axis=0)
    E=E[(P[E]+home['foreL'])[:,:,0].min(1)>0]
    res=[]
    for level in np.arange(0,261):
        s,t=(P[E]@axis).T
        q=(s<=level)&(t>level)|(s>level)&(t<=level)
        a,b=P[E[q]].transpose(1,0,2);frac=(level-s[q])/(t[q]-s[q])
        res.append(((a+frac[:,None]*(b-a))@out).max())
    return np.array(res)
r=section(dst)-section(hero)
print('Outside of shield forearm, maximum added radius in mm',np.max(r))
assert np.max(r)<25
assert len(dst.models)==4 and shell_total==5
for row in data:
    impacts=any(word in row['clip'] for word in ('roll','fall'))
    for k in ['leg','arm','upper','head','cheek']:
        assert float(row[k]) < (40 if impacts else 20), (k,row)
    for k in ['forepad','upperpad']:
        assert float(row[k])<40, (k,row)
    assert max(float(row[k]) for k in ['flask','flasklegs'])<=5,row
print('Passed motion limits at every sampled time')

# Nearest points can fall in the middle of two edges. Supplement the
# vertex-to-surface queries in Blender at the interchangeable seams.
from motions import stand
def skin_part(file,index,d):
    m=file.models[index]
    idx,f=weld(m)
    p=m['POSITION'][idx].astype(float)*1000
    q=np.c_[p,np.ones(len(p))]
    return np.einsum('vj,vjik,vk->vi',m['WEIGHTS_0'][idx],d[m['JOINTS_0'][idx]],q),f
def segments(x,f):
    E=np.unique(np.sort(np.vstack([np.roll(f,i,1)[:,:2] for i in range(3)]),1),axis=0)
    a,b=x[E].transpose(1,0,2)
    return a,b-a
def edge_clearance(a,b):
    def dot(x,y):return np.sum(x*y,axis=-1)
    x,dx=a
    y,dy=b
    lo=12.
    for start in range(0,len(x),128):
        p=x[start:start+128];u=dx[start:start+128]
        ex=(np.abs(u)[:,None,:]+np.abs(dy)[None,:,:])*.5
        diff=(p+u*.5)[:,None,:]-(y+dy*.5)[None,:,:]
        i,j=np.where((np.abs(diff)<lo+ex).all(2))
        if not i.size:continue
        t=p[i]-y[j];u=u[i];v=dy[j]
        c=np.cross(u,v);n=dot(c,c)+1e-12
        s=dot(c,np.cross(v,t))/n;r=dot(c,np.cross(u,t))/n
        ok=(s>=0)&(s<=1)&(r>=0)&(r<=1)
        lo=np.linalg.norm(t[ok]+s[ok,None]*u[ok]-r[ok,None]*v[ok],axis=1).min(initial=lo)
        for diff,side in [(t,v),(t+u,v),(-t,u),(v-t,u)]:
            h=np.clip(dot(diff,side)/dot(side,side),0,1)
            lo=np.linalg.norm(diff-h[:,None]*side,axis=1).min(initial=lo)
    return lo
for label,d in [('bind',np.broadcast_to(np.eye(4)[:3],(len(rig),3,4))),('relaxed',stand())]:
    for torso,other in [(hero,dst),(dst,hero),(dst,dst)]:
        x,f=skin_part(torso,1,d)
        for j,lo,hi in [(0,1440,1610),(2,1110,1390),(3,780,1080)]:
            y,g=skin_part(other,j,d)
            def band(p,h):
                return segments(p,h[(p[h,1].max(1)>lo)&(p[h,1].min(1)<hi)])
            gap=edge_clearance(band(x,f),band(y,g))
            if gap<12: print(label,torso.models[1]['name'],other.models[j]['name'],'edge clearance',round(gap,3))
            assert gap>=10,(label,j,gap)
