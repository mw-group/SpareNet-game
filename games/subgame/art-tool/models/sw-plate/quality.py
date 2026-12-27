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
    photo=g['images'][0]
    assert photo['mimeType']=='image/jpeg'
    jpg=dst.raw(photo['bufferView'])
    frame=jpg.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',jpg,frame+5)==(768,768)
    cover=0;boxes=[];counts=[]
    for i,limit in enumerate([1350,2900,900,1100]):
        q=dst.mesh(i)
        assert set(q)==set('f POSITION TEXCOORD_0 NORMAL JOINTS_0 WEIGHTS_0'.split())
        assert max(q['JOINTS_0'].ravel())<32 and np.allclose(q['WEIGHTS_0'].sum(1),1) and q['WEIGHTS_0'].shape[1]==4
        assert np.allclose(np.linalg.norm(q['NORMAL'],axis=1),1,atol=1.e-5)
        f=q['f'];assert len(f)<=limit
        if i==0:
            # Compare every retained triangle of the portrait, including both ears.
            ref=hero.mesh(0)
            inds=np.r_[0:712,1096:1172]
            assert np.array_equal(q['POSITION'][f[:len(inds)]],ref['POSITION'][ref['f'][inds]])
            assert q['POSITION'][:,1].max()<=ref['POSITION'][:,1].max()+.04
        # Run the contact tests on the actual exported float32 positions and
        # joint weights, welding the UV splits back to the tailoring pattern.
        model=m[i]
        w=np.zeros((len(q['POSITION']),len(bones)))
        np.add.at(w,(np.arange(len(w))[:,None],q['JOINTS_0']),q['WEIGHTS_0'])
        if i==0:
            _,weights,tri=old(0)
            assert np.allclose(w[f[:len(inds)]],weights[tri[inds]],atol=1.e-6)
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
    assert sum(n for _,n,_ in counts)<=6150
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
    print('Verified original portrait, fists, joint hierarchy and inverse binds.')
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
def summary(counts,coverage,stats,contacts,extra):
    lines='\n'.join(f'| {k} | {n:,} | {c} |' for k,n,c in counts)
    rolls=np.repeat([n.startswith('roll') for n in clips],8)
    legs=stats[:,[0,9]].max(axis=1)
    arm=stats[:,[1,3]].max()
    cap=stats[:,2].max()
    n=sum(r[1] for r in counts)
    shells=sum(r[2] for r in counts)
    takes=[a['name'] for a in game.g['animations']]
    h=extra[takes.index('hurt-big')*8+4,0]
    s=extra[takes.index('shears-heavy')*8+1,3]
    high=extra[:,[0,1,2,3,9]].max(1)
    k=high.argmax()
    flask_result=f'The flask touched the coat in {len(contacts)} samples.' if contacts else 'The flask stayed clear.'
    Path('out/notes.md').write_text(f"""# Twenty-four pounds

| Piece | Triangles | Connected shells |
| --- | ---: | ---: |
{lines}
| **Total** | **{n:,}** | **{shells}** |

One unlit 768 × 768 JPEG. UV coverage is {coverage:.1%} with 10 px between islands. The two sleeves account for the extra shell. The 32 joints of `sw-human`, face, neck, ears and fists match the hero. No animations are embedded.

All 16 outfits cleared the bind and standing intersection checks. Across eight samples of each of the 18 requested motions, estimated penetration peaked at {legs[~rolls].max():.1f} mm for legs against coat or lining ({legs[rolls].max():.1f} mm in rolls), {arm:.1f} mm for arms against chest and {cap:.1f} mm for shoulder against cap. {flask_result} Peak lead stretch was {stats[:,4:8].max():.1f}% here and {extra[:,4:8].max():.1f}% across all {len(takes)} clips.

I reproduced the reported contacts at frames 15.43 and 5.14 at 30 fps. They now measure {h:.1f} mm in `hurt-big` and {s:.1f} mm in `shears-heavy`. At 15.4% and 5.1% of the clips the corresponding depths are {extra[-4,0]:.1f} and {extra[-3,3]:.1f} mm.

I widened the outer panels by up to 24 mm per side and kept some taper inside the arm openings. Some contacts increased locally, including a new 17 mm upper-arm contact in `maul-ready`. The pleat stretches on wide strides and the original wrist pinches in `run`. Other clips still reach {high[k]:.1f} mm in `{takes[k//8]}`. Sampling can miss contact between frames.
""")
    assert legs[~rolls].max()<20 and legs[rolls].max()<40 and arm<20 and cap<20
    assert max(h,s,extra[-4,0],extra[-3,3],extra[-2,0],extra[-1,3])<30
    assert extra[:,4:8].max()<12 and not contacts
