import bmesh,numpy as np,bpy
from mathutils.bvhtree import BVHTree
def relax(o,passes=28):
    b=bmesh.new();b.from_mesh(o.data)
    b.verts.ensure_lookup_table();b.faces.ensure_lookup_table()
    # Select only locally folded areas of the cage. Relax with a soft one-ring falloff.
    for j in range(passes):
        b.normal_update()
        tree=BVHTree.FromBMesh(b)
        touched=set()
        for i,k in tree.overlap(tree):
            if i>=k:continue
            a,c=b.faces[i],b.faces[k]
            if not set(a.verts).intersection(c.verts):
                touched.update(a.verts);touched.update(c.verts)
        if not touched:break
        more={e.other_vert(v) for v in touched for e in v.link_edges}-touched
        if j%8==0:print('relaxing',len(touched))
        bmesh.ops.smooth_vert(b,verts=list(touched),factor=.63,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bmesh.ops.smooth_vert(b,verts=list(more),factor=.15,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    b.to_mesh(o.data);b.free();o.data.update()

def inspectUV(o,boxes):
    b=bmesh.new();b.from_mesh(o.data)
    bmesh.ops.triangulate(b,faces=b.faces[:])
    uv=b.loops.layers.uv.active
    from collections import Counter
    bad=Counter();cross=Counter()
    tris=[]
    for f in b.faces:
        p=np.array([l[uv].uv[:] for l in f.loops])*1024
        p[:,1]=1024-p[:,1]
        tris.append(p)
        x,y=p.mean(axis=0)
        label=next((k for k,(a,c,w,h) in boxes.items() if a-.01<=x<=a+w+.01 and c-.01<=y<=c+h+.01),'?')
        if label in boxes:
            a,c,w,h=boxes[label]
            if ((p<[a-.02,c-.02])|(p>[a+w+.02,c+h+.02])).any():cross[label]+=1
        else:cross[label]+=1
        v,w=p[1]-p[0],p[2]-p[0]
        if abs(v[0]*w[1]-v[1]*w[0])<.1:bad[label]+=1
    print('flat UV',bad,'bleed',cross)
    b.free()

def trim(o,boxes):
    data=o.data
    panels=np.array(list(boxes.values()),dtype=float)
    tri=data.loop_triangles
    tab=np.array(data.attributes['cloth'].data[:],dtype=object)
    kinds=np.array([v.value for v in tab])
    assert all(len(p.vertices)==3 for p in data.polygons)
    original=np.array([l.uv[:] for l in data.uv_layers.active.data])*[1024,-1024]+[0,1024]
    uv=original.reshape(-1,3,2)
    lo=panels[kinds,None,:2];hi=lo+panels[kinds,None,2:]
    uv[:]=np.maximum(lo,np.minimum(hi,uv))
    def det(q):
        a=q[:,1]-q[:,0];b=q[:,2]-q[:,0]
        return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    sign=np.sign(np.bincount(kinds,weights=det(uv)))[kinds]
    ix={}
    # The exporter splits at UV seams. Keep each continuous chart sewn.
    idx=np.array([ix.setdefault((l.vertex_index,*np.round(v,3)),len(ix)) for l,v in zip(data.loops,original)]).reshape(-1,3)
    q=np.zeros((len(ix),2));q[idx]=uv
    for j in range(70):
        f=q[idx];area=sign*det(f)
        if j==0:print('uv reversed',np.sum(area<0),'collapsed',np.sum(area<.01))
        bad=area<1.0
        if not bad.any():break
        v=f[bad]
        grad=(np.roll(v,-1,axis=1)-np.roll(v,1,axis=1))[:,:,::-1]*[1,-1]*sign[bad,None,None]
        off=grad*((1.8-area[bad])/(np.square(grad).sum((1,2))+.001))[:,None,None]
        np.add.at(q,idx[bad],off*.86)
        q[idx[bad]]=np.clip(q[idx[bad]],lo[bad],hi[bad])
    print('uv remaining',np.sum(sign*det(q[idx])<.05))
    uv[:]=q[idx]
    data.uv_layers.active.data.foreach_set('uv',np.ascontiguousarray((original-[0,1024])/[1024,-1024],dtype='f').ravel())
    data.update()
def cloth_chart(o,boxes):
    m=o.data;uv=m.uv_layers.active.data
    cape=list(boxes).index('cape')
    for p,tag in zip(m.polygons,m.attributes['cloth'].data):
        if tag.value!=cape:continue
        for i in p.loop_indices:
            x,y,z=m.vertices[m.loops[i].vertex_index].co
            u,v=uv[i].uv
            a=(1024*u-673)/345
            b=(1024*(1-v)-317)/421
            def smooth(t):
                t=max(0,min(1,t));return t*t*(3-2*t)
            fac=smooth((.48-abs(a-.5))/.118)*smooth(b/.17)*smooth((.926-b)/.34)
            a+=(.5+x/.629-a)*fac
            b+=((1.082-z)/.693-b)*fac
            uv[i].uv=((673+345*a)/1024,1-(317+421*b)/1024)
    m.update()
def unpinch(o):
    # Keep even the tiny edge loops at the folded hem separated.
    b=bmesh.new();b.from_mesh(o.data)
    for j in range(18):
        any_short=False
        for e in b.edges:
            d=e.calc_length()
            if d>=.00815:continue
            a,c=e.verts
            dp=(a.co-c.co).normalized()*(.0082-d)*.49
            a.co+=dp
            c.co-=dp
            any_short=True
        if not any_short:break
    b.to_mesh(o.data);b.free();o.data.update()

def seat(o,boxes):
    """Give the separate bag and hanging cape clearance from the clothing."""
    m=o.data
    tags=list(boxes)
    points={'cape':set(),'bag':set(),'loop':set()}
    faces=[]
    for poly,t in zip(m.polygons,m.attributes['cloth'].data):
        k=tags[t.value]
        if k in points:points[k].update(poly.vertices)
        else:faces.append(list(poly.vertices))
    bvh=BVHTree.FromPolygons([v.co for v in m.vertices],faces,all_triangles=True)
    for k in points:
        for i in sorted(points[k]):
            v=m.vertices[i]
            for it in range(4):
                q,n,idx,d=bvh.find_nearest(v.co)
                signed=(v.co-q).dot(n)
                if signed>.0078 or d>.04:break
                v.co+=n*min(.008-.96*signed,.011)
    m.update()

def face_chart(o,boxes):
    m=o.data;uv=m.uv_layers.active.data
    tag=list(boxes).index('face')
    def smooth(t):
        t=max(0,min(1,t));return t*t*(3-2*t)
    for p,t in zip(m.polygons,m.attributes['cloth'].data):
        if t.value!=tag:continue
        for i in p.loop_indices:
            x,y,z=m.vertices[m.loops[i].vertex_index].co
            u,v=uv[i].uv
            a=(1024*u-6)/301
            b=(1024*(1-v)-6)/299
            fac=smooth((.49-abs(a-.5))/.11)*smooth((.999-b)/.12)*smooth(b/.17)
            a+=(.5+x/.418-a)*fac
            b+=((1.60-z)/.389-b)*fac
            uv[i].uv=((6+301*a)/1024,1-(6+299*b)/1024)
    m.update()

def detail_group(o,mod):
    group=o.vertex_groups.new(name='Preserve')
    for v in o.data.vertices:
        x,y,z=v.co
        w=.04
        if z>1.23 and z<1.51 and abs(x)<.164 and y<-.12:w=.77
        if z<.1:w=.62
        if z<.28 and y<-.054:w=.43
        if .68<z<.95 and y>.123 and abs(x)<.14:w=.15
        if .52<z<.72 and abs(x)>.375:w=.47
        group.add([v.index],1-w,'REPLACE')
    mod.vertex_group=group.name
    mod.vertex_group_factor=.72

def repair_seams(o,boxes):
    # A collapse at a UV seam sometimes leaves a split in a formerly continuous
    # chart. Re-weld the corresponding UV corners wherever they share a border.
    me=o.data;bm=bmesh.new();bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    lay=bm.faces.layers.int['cloth']
    layer=bm.loops.layers.uv.active
    for v in bm.verts:
        adj=list(v.link_loops)
        for l in adj:
            if not l in adj:continue
            w=boxes[list(boxes)[l.face[lay]]][2]
            close=[q for q in adj if q.face[lay]==l.face[lay] and abs(q[layer].uv.x-l[layer].uv.x)*1024<.28*w]
            if len(close)>1:
                mean=sum((q[layer].uv for q in close),l[layer].uv.copy()*0)/len(close)
                for q in close:q[layer].uv=mean
    bm.to_mesh(me);bm.free();me.update()

def tab(o,boxes):
    me=o.data
    tags=list(boxes)
    faces=[list(p.vertices) for p,t in zip(me.polygons,me.attributes['cloth'].data) if tags[t.value]=='coat']
    loop={i for p,t in zip(me.polygons,me.attributes['cloth'].data) if tags[t.value]=='loop' for i in p.vertices}
    tree=BVHTree.FromPolygons([v.co for v in me.vertices],faces,all_triangles=True)
    distances=[(tree.find_nearest(me.vertices[j].co)[3],j) for j in sorted(loop)]
    if not distances:return
    closest=min(distances)[0]
    for d,j in distances:
        v=me.vertices[j]
        q,n,index,dist=tree.find_nearest(v.co)
        v.co+=(q-v.co).normalized()*max(0,closest-.0058)*max(0,1-(d-closest)/.032)
    me.update()
