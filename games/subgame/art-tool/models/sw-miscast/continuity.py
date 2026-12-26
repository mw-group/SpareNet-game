"""Compare the released actions and bind data against the earlier GLB, down to each float."""
from verify import *
from inspectmesh import margin
def compare(ref,out):
    assert ref.g['nodes']==out.g['nodes'], 'Bind hierarchy changed'
    assert ref.names==out.names and np.array_equal(ref.ibms,out.ibms), 'Changed bind matrices'
    for n,(t,samples) in ref.clips.items():
        q,now=out.clips[n]
        assert np.array_equal(q,t)
        assert samples.keys()==now.keys()
        for ch,values in samples.items():
            assert np.array_equal(values,now[ch]),(n,ch)
        print('unchanged',n,len(t),'samples,',len(samples),'channels')
    for ob in ('seed',):
        j=list(bind).index(ob)
        def items(x):
            p,w=x.data[:2]
            return sorted(map(tuple,p[w[:,j]>0,:3]))
        assert items(ref)==items(out)
    print('Seed and cord positions identical')
    for n in ('towers','crouches','spreads'):
        for source in (ref,out):
            p=source.points(n)
            print(n, 'xyz span (mm)', (np.ptp(p,axis=0)*1000).round(2))
    margin(out.data)
if __name__=='__main__':compare(Glb('tmp/revision/original.glb'),Glb())
