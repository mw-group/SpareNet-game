"""Surface relaxation and chart boundary colour matching."""
import numpy as np
def soften(points,edges,labels,faces):
    # A small tangential relaxation around the hair roots and the sleeve gathers.
    factors={'curl-1':.37,'curl1':.37,'tie':.24,'tail1':.15,'tail-1':.15,
             'ear1':.19,'ear-1':.19,'jaw':.18,'armL':.17,'armR':.17,'handL':.125,'handR':.125}
    w=np.zeros(len(points))
    for f,t in zip(faces,labels):
        for i in f:w[i]=max(w[i],factors.get(t,0))
    # Ease the corners of the jaw and the outline of the folded kerchief.
    x,y,z=points.T
    w=np.maximum(w,.26*((z>1141)&(z<1223)&(y<-88)&(abs(x)>48)&(abs(x)<138)))
    w=np.maximum(w,.19*((z>=1390)&(z<1555)&((abs(x)>160)|(y>84))))
    w[np.bincount(edges.ravel())==8]*=.48
    high=points[:,2].max()
    for _ in range(2):
        a,b=edges.T
        dif=points[b]-points[a]
        inv=1/np.linalg.norm(dif,axis=1)**1.27
        dv=np.zeros_like(points);dn=np.zeros(len(w))
        np.add.at(dv,a,dif*inv[:,None]);np.add.at(dv,b,-dif*inv[:,None])
        np.add.at(dn,a,inv);np.add.at(dn,b,inv)
        points+=dv*(w/dn)[:,None]
    points[points[:,2]>1460,2]=1460+(points[points[:,2]>1460,2]-1460)*(high-1460)/(points[:,2].max()-1460)

def unify(o,tags,atlas,used):
    # Reconcile colour on both sides of each cut, using the edge in 3D
    # to find the corresponding interval in the other chart.
    from bake import expand
    from paint import sample
    me=o.data;uv=np.array([l.uv[:] for l in me.uv_layers.active.data])*[1024,-1024]+[0,1024]
    padded=expand(atlas.copy(),used.copy(),5)
    delta=np.zeros_like(padded);weights=np.zeros_like(used,dtype=float)
    edges={}
    for t,p in zip(me.attributes['cloth'].data,me.polygons):
        tag=tags[t.value]
        for i in range(3):
            a,b=p.vertices[i],p.vertices[(i+1)%3]
            a0,b0,c0=[uv[p.loop_start+(i+j)%3] for j in range(3)]
            if a>b:a,b=b,a;a0,b0=b0,a0
            if (a,b) not in edges:
                edges[a,b]=tag,a0,b0,c0
                continue
            tag2,a1,b1,c1=edges.pop((a,b))
            if np.array_equal(a0,a1) and np.array_equal(b0,b1): continue
            pair={tag,tag2}
            if 'head' in pair:
                r=9
                if pair=={'head'}:r=4
            elif 'jaw' in pair:r=6
            elif 'shirt' in pair and not 'apron' in pair:r=6
            elif any(k.startswith(('arm','hand','thumb','digit')) for k in pair):r=4
            elif any(k.startswith(('tie','tail','cap','grip','iron')) for k in pair):r=4
            else:continue
            n=int(max(np.linalg.norm(b1-a1),np.linalg.norm(b0-a0)))+3
            t=(np.arange(n)[:,None]+.5)/n
            def interior(a,b,c):
                d=b-a;d=np.array([-d[1],d[0]])/np.linalg.norm(d)
                d*=np.sign(np.dot(d,c-a))
                p=a+(b-a)*t
                return p,d,sample(padded,*(p+d*.87).T)
            ps,d,c=interior(a0,b0,c0);q,e,l=interior(a1,b1,c1)
            for x,norm,diff in [(ps,d,l-c),(q,e,c-l)]:
                z=np.arange(0,r,.71)
                ind=x[None,:,:]+z[:,None,None]*norm
                i,j=np.floor(ind.reshape(-1,2)).astype(int).T
                amt=np.maximum(0,1-z/r)**1.73
                np.add.at(delta,(j,i),(.49*diff[None,:,:]*amt[:,None,None]).reshape(-1,3))
                np.add.at(weights,(j,i),1.)
    # smooth differences, not facial or garment details
    for i in range(3):
        for a in (delta,weights):
            a[:]=(4*a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))*.125
    atlas+=delta/np.maximum(weights,.49)[:,:,None]
    return atlas
