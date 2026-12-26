"""Read the shipped accessors. Evaluate LINEAR animation at game phases,
including fractional samples of the five-person wave, in float64."""
from publish import *
from mathutils.bvhtree import BVHTree
import model
def embedded(g,data):
    v=g['bufferViews'][g['images'][0]['bufferView']]
    a=v['byteOffset']
    return data[a:a+v['byteLength']]
def loadmeshes(g,data):
    result=[]
    for m in g['meshes']:
        prim=m['primitives'][0]
        a={k:arr(g,data,v) for k,v in prim['attributes'].items()}
        assert 'NORMAL' in a and 'COLOR_0' not in a
        s=model.Surface(m['name'])
        s.f=arr(g,data,prim['indices']).reshape(-1,3).tolist()
        s.v=(a['POSITION']@axis).tolist()
        s.uv=(a['TEXCOORD_0'][s.f]*512).tolist()
        if 'WEIGHTS_0' in a:
            assert np.max(abs(a['WEIGHTS_0'].sum(axis=1)-1))<1e-5
            names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
            s.w=[{names[j]:float(v) for j,v in zip(js,ws) if v>0} for js,ws in zip(a['JOINTS_0'],a['WEIGHTS_0'])]
        else:s.w=[{}]*len(s.v)
        result.append(s)
    return result
class Player:
    def __init__(self,g,b):
        self.clips={};self.nodes={a['name']:a for a in g['nodes'] if 'mesh' not in a}
        self.bind=basis(g)
        js=g['skins'][0]['joints']
        self.inverse={g['nodes'][j]['name']:a.reshape(4,4).T for j,a in zip(js,arr(g,b,g['skins'][0]['inverseBindMatrices']))}
        for clip in g['animations']:
            channels={}
            for channel in clip['channels']:
                target=channel['target'];sampler=clip['samplers'][channel['sampler']]
                assert sampler['interpolation']=='LINEAR'
                times=arr(g,b,sampler['input']).ravel().astype(float)*30
                values=arr(g,b,sampler['output'])
                assert np.max(abs(values[0]-values[-1]))<1e-5
                channels[g['nodes'][target['node']]['name'],target['path']]=values
            assert set(k for k,v in channels)==set(bones)
            self.clips[clip['name']]=(times,channels)
    @lru_cache(None)
    def get(self,n,mode,t):
        times,channels=self.clips[f'{n}-{mode}']
        t=t%round(times[-1])
        i=min(len(times)-2,np.searchsorted(times,t,side='right')-1)
        x=(t-times[i])/(times[i+1]-times[i])
        f={};world={}
        for key,(p,v,_) in bones.items():
            a,b=channels[key,'rotation'][i:i+2]
            q=qr(a).slerp(qr(b),x)
            d=channels.get((key,'translation'))
            loc=np.array(self.nodes[key].get('translation',[0,0,0])) if d is None else d[i]*(1-x)+d[i+1]*x
            A=np.array(q.to_matrix().to_4x4());A[:3,3]=loc
            if p:A=world[p]@A
            world[key]=A
            B=A@self.inverse[key]
            r=axis.T@B[:3,:3]@axis
            f[key]=(axis.T@B[:3,3]+r@v,r)
        return f
def check():
    g,b=read('out/sw-kin.glb');gt,bt=read('out/sw-table.glb')
    assert embedded(g,b)==embedded(gt,bt)==open('tmp/household.jpg','rb').read()
    ms=loadmeshes(g,b);props=loadmeshes(gt,bt)
    p=Player(g,b)
    body=ms[0]
    marks={}
    for k in ['L','R']:
        m=next(m for m in ms if m.name=='knot'+k)
        ids=[i for i,w in enumerate(m.w) if w.get('knot'+k)==1]
        marks[k]=np.unique(np.array(m.v)[ids],axis=0)-bones['knot'+k][1]
        assert marks[k].shape==(8,3)
    reports=[]
    for n in (6,5,4,3):
        a=pi/n;r=.75/sin(a)
        for mode,L in [('idle',72),('walk',24)]:
            worst=slip=center=0.;planted={}
            for t in np.arange(0,L,.125):
                ring=[]
                for j in range(n):
                    phase=(t+(j*L/n if mode=='idle' else 0))%L
                    f=p.get(n,mode,round(phase,5))
                    assert np.linalg.norm(f['root'][0])<.00001
                    Q=rot(Z,-j*2*a+(.09*t/r if mode=='walk' else 0))
                    pair={}
                    for k in ['L','R']:
                        pos,U=f['knot'+k]
                        pair[k]=(Q@(pos-r*Y),(marks[k]@U.T+pos-r*Y)@Q.T)
                        if j==0:
                            u=(t-(6 if k=='R' else 0))%12
                            if mode=='idle' or u<=4.6:
                                foot='foot'+k
                                h,M=f[foot]
                                pts=np.array([v for v,w in zip(body.v,body.w) if w.get(foot)==1 and v[2]<.001])
                                sole=((pts-bones[foot][1])@M.T+h-r*Y)@Q.T
                                if mode=='idle' and t==0 or mode=='walk' and u==0:planted[k]=sole
                                slip=max(slip,np.linalg.norm(sole-planted[k],axis=1).max())
                    ring.append(pair)
                for j in range(n):
                    v,pts=ring[j]['R'];w,other=ring[(j+1)%n]['L']
                    center=max(center,np.linalg.norm(v-w))
                    worst=max(worst,np.linalg.norm(pts[:,None]-other[None,:],axis=2).min(axis=1).max())
            print(n,mode,'worst knot, boundary, sole mm',np.round(np.array([center,worst,slip])*1000,4))
            reports.append((n,mode,float(center*1000),float(worst*1000),float(slip*1000)))
            assert worst<.01 and center<.01 and slip<.02
    return ms,props,p,reports

def document(ms,props,reports):
    counts={m.name:len(m.f) for m in ms+props}
    shown=counts['body']+max(counts['head'+i] for i in 'ABC')+counts['skirt']+sum(counts['knot'+k] for k in 'RL')
    assert counts['body']<=550 and max(counts['head'+i] for i in 'ABC')<=170
    total=sum(len(m.f) for m in ms);furn=sum(len(m.f) for m in props)
    assert total<=1450 and shown<900 and furn<=700
    err=np.array([row[2:] for row in reports]).max(axis=0)
    heights=[np.max(np.array(next(m for m in ms if m.name=='head'+k).v)[:,2]) for k in 'ABC']
    text=f"""# The Household

| Mesh | Triangles |
| --- | ---: |
| body | {counts['body']} |
| headA / headB / headC | {counts['headA']} / {counts['headB']} / {counts['headC']} |
| skirt | {counts['skirt']} |
| knotR / knotL | {counts['knotR']} each |
| stumpR / stumpL | {counts['stumpR']} each |
| table / chair | {counts['table']} / {counts['chair']} |

**sw-kin** has {shown} triangles at most on screen and {total} across nine swappable meshes. Heights range from {min(heights):.3f} to {max(heights):.3f} m. **sw-table** has {furn} triangles. Each named mesh is one connected shell before UV splits, nine in the character file and two in the furniture file. The cloth turns up into the plates and cups at their feet.

Both files embed the identical 512 × 512 JPEG. Repeated settings, linen panels and chair rails reuse painted regions. The sheet uses unit emission. The foreground silhouette uses the supplied sw-body in its ready pose, shaded charcoal for scale.

## Playback

Choose one head, optional skirt and either knot or stump at each cuff. A half-knot ends at its partner's eight-vertex seam. The stump closes a free wrist. The unfiltered GLB contains all alternatives.

Number neighbours clockwise from above, starting at Blender −Y. Offset idle by +72k/n frames. Start walk in sync and rotate the group toward local +X at 2.7 m/s. Keep root fixed. The sheet sets the chair in a gap at 180/n degrees from the first dancer. If the ring revolves past a stationary chair, hide the chair for the small radii to avoid a leg collision.

Decoded all eight clips at eighth-frame intervals, including between bake keys. Worst knot centre error was {err[0]:.2f} mm, boundary gap {err[1]:.2f} mm and planted shoe drift {err[2]:.2f} mm.

## Artist's note

The cap and side whiskers still look angular in close profile. The woven hands read best together. The half-knot shows its flat join when viewed alone. I used slight limb stretch in the IK solve to keep the shared hands locked.

Rebuild with `node blender.mjs make.py`. Add `-- audit import` for the full geometry pass and Blender reimport.
"""
    open('out/notes.md','w').write(text)
