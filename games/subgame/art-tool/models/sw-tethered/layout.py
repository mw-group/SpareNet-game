"""Keep the painted UV charts from the first edition. ground.npz is a UV
and occlusion layer indexed by cage vertex. The plume unrolls in two
matched halves with separate charts for the parts beyond the fork."""
import numpy as np
from collections import defaultdict

def uv_charts(m,name,src):
    ids=src[name+'_tris']
    uv=src[name+'_uv']
    islands=src[name+'_grp']
    exact={tuple(sorted(t)):dict(zip(t,tex)) for t,tex in zip(ids,uv)}
    by_vert=defaultdict(set);charts=defaultdict(dict)
    for g,face,row in zip(islands,ids,uv):
        for idx,point in zip(face,row):
            by_vert[idx].add(g)
            charts[g][idx]=point
    answer=[];order=[]
    for t,tri in zip(m.tagsT,m.ids[m.FT]):
        if name=='body':
            if t in ['head','hair','wisp']:
                j=next((k for k,chart in enumerate(m.maps) if all(i in chart for i in tri)),None)
                if j is not None:
                    answer.append([m.maps[j][i] for i in tri])
                    order.append(j)
                    continue
            tri=np.where(tri>=m.tail_start,tri-m.tail_start+624,tri)
        patch=exact.get(tuple(sorted(tri)))
        if patch is None:
            k,=set.intersection(*(by_vert[i] for i in tri))
            patch=charts[k]
        answer.append([patch[i] for i in tri])
        order.append(-1)
    a=np.array(answer,dtype=float)
    for j in set(order)-{-1}:
        mask=np.array(order)==j
        tr=a[mask]
        # Orient continuous islands, keeping the taper and the part consistent.
        det=np.linalg.det(tr[:,1:]-tr[:,:1])
        if np.median(det)>0:tr[:,:,0]*=-1
        if j<2:
            x,y=[(725,537),(917,577)][j];fx=1.18;fy=1.19 if j==0 else 1.065
        elif j<8:
            x=656+61*(j-2);y=806
            fx=1.04;fy=.8 if j<6 else .66
        else:
            x=656+62*(j-8);y=927;fx=1.05;fy=1.
        a[mask]=(tr*[fx,-fy]+[x,1024-y])/1024
    assert a.min()>0 and a.max()<1
    m.uv=a
    m.original=src[name+'_ao']
    m.ob.data.uv_layers[0].data.foreach_set('uv',a.astype('f').ravel())
    print('active charts',len(charts),name)

def old_shading(m):
    if m.ob.name=='body':
        use=(m.ids<16*21)|(m.ids>=m.tail_start)
        k=np.where(m.ids[use]<16*21,m.ids[use],m.ids[use]-m.tail_start+624)
    else:
        use=(m.ids>=134)|((m.ids>=49)&(m.ids<=84))
        k=m.ids[use]
    m.ao[use]=m.original[k]
