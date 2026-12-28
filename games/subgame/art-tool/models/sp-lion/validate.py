a,x=read_glb(ref)
b,y=read_glb(out)
def bone_names(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
def timings(g,d):
    result={}
    for a0 in g['animations']:
        starts=[];ends=[]
        for s0 in a0['samplers']:
            tim=np.frombuffer(stream(g,d,s0['input']),'<f4')
            starts.append(float(tim[0]));ends.append(float(tim[-1]))
        result[a0['name']]=max(ends)-min(starts)
    return result
A=timings(a,x);B=timings(b,y)
assert A==B and bone_names(a)==bone_names(b)
assert a['nodes']==b['nodes'] and a['skins']==b['skins'] and a['animations']==b['animations']
for i in [a['skins'][0]['inverseBindMatrices']]+[s0[k] for act in a['animations'] for s0 in act['samplers'] for k in ['input','output']]:
    assert stream(a,x,i)==stream(b,y,i)
print('Verified',len(A),'animations and',len(bone_names(b)),'joints')
ntri=0
for m in b['meshes']:
    q=m['primitives'][0];at=q['attributes']
    counts={b['accessors'][i]['count'] for i in at.values()}
    assert len(counts)==1
    assert max(np.frombuffer(stream(b,y,q['indices']),'<u2'))<max(counts)
    assert set(at)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert np.allclose(np.frombuffer(stream(b,y,at['WEIGHTS_0']),'<f4').reshape(-1,4).sum(axis=1),1,atol=.000001)
    assert np.allclose(np.linalg.norm(np.frombuffer(stream(b,y,at['NORMAL']),'<f4').reshape(-1,3),axis=1),1,atol=.00001)
    ntri+=b['accessors'][q['indices']]['count']//3
assert ntri==len(F) and ntri<=5500
assert len(b['images'])==1 and part(b,y,b['images'][0]['bufferView'])[:2]==bytes([255,216])
assert len(b['meshes'])==2 and [m['name'] for m in b['materials']]==['body','team']
print('Verified geometry and JPEG')
report=f"""# Sunruff · winter lion

{ntri:,} triangles. One 1024 × 1024 JPEG for unlit base colour. The {len(sizes)} UV charts cover {abs(np.linalg.det(UV[:,1:]-UV[:,:1])).sum()*50:.1f}% of the atlas with 10 px gutters. Four influences maximum.

The body has {shells[0]} connected shell. The team mesh has {shells[1]} loose shells for the scarf and two earmuff puffs. The matching edges share positions and weights. Welding the material boundaries gives {shell_count(F)} continuous closed surface. The teal scarf keeper stays untinted.

## Motion check

Read both GLBs after export. All {len(A)} action names and durations match. The original sampled channels, hierarchy, rest transforms and inverse bind matrices match byte for byte in the binary streams.

| Action | sp-moves (s) | sp-lion (s) |
|---|---:|---:|
"""
for k in A:report+=f'| {k} | {A[k]:.2f} | {B[k]:.2f} |\n'
report+=f"""
All {len(bone_names(b))} bone names match in order, with none missing or added.

"""+', '.join('‘'+n+'’' for n in bone_names(b))+'.\n'
Path('out/notes.md').write_text(report+Path('limits.md').read_text())
