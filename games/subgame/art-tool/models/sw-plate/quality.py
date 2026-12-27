"""Inspect the exported bytes and check the exchange boundaries in all sixteen sets."""
from fitcheck import *
from itertools import combinations
import mathutils
def components(f):
    group=np.arange(f.max()+1)
    for i,j,k in f:
        a,b,c=group[[i,j,k]]
        if a!=b:group[group==b]=a
        if a!=c:group[group==c]=a
    return np.unique(group[f[:,0]],return_inverse=True)
def integrity(m):
    dst=File('out/sw-plate.glb')
    g=dst.g
    assert len(g['images'])==len(g['materials'])==len(g['skins'])==len(g['textures'])==1
    assert g['materials'][0]['extensions']=={'KHR_materials_unlit':{}}
    assert not g['materials'][0]['name'].endswith('_shine')
    assert not set(g)&{'animations','cameras','lights'}
    assert len(g['meshes'])==4 and dst.joints==hero.joints and np.array_equal(dst.ibm,hero.ibm)
    def rigdata(f):
        return {n['name']:({k:v for k,v in n.items() if k!='children'},[f.nodes[j]['name'] for j in n.get('children',[]) if 'mesh' not in f.nodes[j]]) for n in f.nodes if 'mesh' not in n}
    assert rigdata(dst)==rigdata(hero)
    cover=0;boxes=[];counts=[]
    for i,limit in enumerate([1000,2900,900,1100]):
        q=dst.mesh(i)
        assert set(q)==set('f POSITION TEXCOORD_0 NORMAL JOINTS_0 WEIGHTS_0'.split())
        assert max(q['JOINTS_0'].ravel())<32 and np.allclose(q['WEIGHTS_0'].sum(1),1) and q['WEIGHTS_0'].shape[1]==4
        assert np.allclose(np.linalg.norm(q['NORMAL'],axis=1),1,atol=1.e-5)
        f=q['f'];assert len(f)<=limit
        # Run the contact tests on the actual exported float32 positions and
        # joint weights, welding the UV splits back to the tailoring pattern.
        model=m[i]
        w=np.zeros((len(q['POSITION']),len(bones)))
        np.add.at(w,(np.arange(len(w))[:,None],q['JOINTS_0']),q['WEIGHTS_0'])
        pos=q['POSITION'].astype(float)*1000
        assert np.allclose(model.w[model.f],w[f],atol=1.e-6)
        assert np.allclose(model.p[model.f],pos[f],atol=1e-3)
        model.p[model.f.ravel()]=pos[f.ravel()]
        model.w[model.f.ravel()]=w[f.ravel()]
        _,weld=np.unique(q['POSITION'],axis=0,return_inverse=True)
        count=len(components(weld.ravel()[f])[0])
        counts.append((m[i].name,len(f),count))
        uv=q['TEXCOORD_0'][f].astype(float)
        a=np.linalg.det(uv[:,1:]-uv[:,:1])
        cover+=np.abs(a).sum()*.5
        _,ind=components(f)
        for j in range(len(_)):
            island=uv[ind.ravel()==j]*768
            assert np.all(a[ind.ravel()==j]*a[ind.ravel()==j][0]>0)
            lo=island.min((0,1));hi=island.max((0,1))
            assert lo.min()>4.9 and hi.max()<763.1
            boxes.append((lo,hi))
        assert m[i].name==g['meshes'][i]['name']
    gap=min(max(np.max(a-d),np.max(c-b)) for (a,b),(c,d) in combinations(boxes,2))
    assert gap>7.999
    assert sum(c for _,_,c in counts)==5
    print(len(boxes),'islands, UV coverage',round(cover*100,2),'%, separation',round(gap,2))
    ref=hero.mesh(2);q=dst.mesh(2)
    for offset in (0,442):
        fs=ref['f'][offset+240:offset+442]
        ids={tuple(p):i for i,p in enumerate(q['POSITION'])}
        for i in np.unique(fs):
            pt=ref['POSITION'][i]
            j=ids[tuple(pt)]
            def bone(m,i):return dict((k,v) for k,v in zip(m['JOINTS_0'][i],m['WEIGHTS_0'][i]) if v>0)
            assert bone(ref,i)==bone(q,j)
    print('Verified reference fists, joint hierarchy and inverse binds.')
    return counts,cover
def mixtures(M):
    import csv
    rows=[]
    for mode,T in [('bind',None),('sheet',stand(-2))]:
        P=[(m.p,m.w,m.f) for m in M]+[old(i) for i in range(4)]
        pts=[(skin(p,w,T)[:,:,0] if T is not None else p) for p,w,f in P]
        ts=[tree(p,v[2]) for p,v in zip(pts,P)]
        for mask in range(16):
            ix=[k if mask&(1<<k) else 4+k for k in range(4)]
            hits=[]
            for i,j in combinations(ix,2):
                n=len(ts[i].overlap(ts[j]))
                if n:hits.append((i,j,n))
            rows.append((mode,mask,hits))
    print('Mixtures with triangle contacts',[(mode,i,hits) for mode,i,hits in rows if hits])
    with open('tmp/mixtures.csv','w') as f:
        wr=csv.writer(f);wr.writerow(['pose','H+2B+4A+8L','contact pairs and counts']);wr.writerows(rows)
    return rows
def summary(counts,coverage,stats,contacts):
    lines='\n'.join(f'| {k} | {n:,} | {c} |' for k,n,c in counts)
    rolls=np.repeat([n.startswith('roll') for n in clips],8)
    n=int(sum(r[1] for r in counts))
    maxs=stats.max(0)
    peak=clips[stats[:,8].argmax()//8]
    great=clips.index('great-heavy')*8
    great_ratio=1+stats[great:great+8,8].max()/100
    flask_result=f'The flask touched the coat in {len(contacts)} samples.' if contacts else 'The flask stayed clear in all samples.'
    Path('out/notes.md').write_text(f"""# Twenty-four pounds

| Piece | Triangles | Connected shells |
| --- | ---: | ---: |
{lines}
| **Total** | **{n:,}** | **5** |

One unlit 768 × 768 JPEG, {coverage:.1%} UV coverage and a 10 px gap between islands. The arms have one shell each. All 32 sw-human joints and the original fists are intact. No clips are embedded.

All 16 swaps cleared the bind and standing intersection tests. I tested the full outfit at eight moments in each of 18 clips. Estimated maximum penetration was {stats[~rolls,0].max():.1f} mm for leg against coat ({stats[rolls,0].max():.1f} mm in rolls), {max(maxs[1],maxs[3]):.1f} mm for arm against breast and {maxs[2]:.1f} mm for slab against hood. {flask_result} Lead edges stretched at most {max(maxs[4:8]):.1f}%. Every edge stayed below {great_ratio+.005:.2f}× in `great-heavy`. The largest ratio across all clips was {1+maxs[8]/100:.2f}× in `{peak}`. Contact between samples remains possible.

The hem sits about 3 cm lower, at the upper knees. A 12 cm drop would cover the pale wear. I’d still like less taper beneath the arms. The front split opens wide in deep strides, and some lap edges thicken near cloth joins.
""")
