from mathutils import Quaternion
def raw(g,bin,n,fr):
    a=next(c for c in g['animations'] if c['name']==n)
    nodes=[dict(n0) for n0 in g['nodes']]
    for c in a['channels']:
        to=c['target']
        s=a['samplers'][c['sampler']]
        t=np.frombuffer(stream(g,bin,s['input']),'<f4')
        values=np.frombuffer(stream(g,bin,s['output']),'<f4').reshape(len(t),-1)
        q=np.argmin(np.abs(t-fr/30))
        if abs(t[q]-fr/30)<1e-4 or len(t)==1:val=values[q]
        else:
            j=np.searchsorted(t,fr/30)
            if j==0 or j==len(t):val=values[q]
            else:val=mix(values[j-1],values[j],(fr/30-t[j-1])/(t[j]-t[j-1]))
        nodes[to['node']][to['path']]=val
    mats={}
    def visit(i,parent):
        el=nodes[i]
        q=el.get('rotation',[0,0,0,1])
        R=Quaternion((q[3],*q[:3])).normalized()
        m=parent@Matrix.LocRotScale(Vector(el.get('translation',[0]*3)),R,Vector(el.get('scale',[1]*3)))
        mats[i]=m
        for c in el.get('children',[]):visit(c,m)
    for i in g['scenes'][0]['nodes']:visit(i,Matrix.Identity(4))
    sk=g['skins'][0]
    local=np.frombuffer(stream(g,bin,sk['inverseBindMatrices']),'<f4').reshape(-1,4,4).transpose(0,2,1)
    skin=np.array([mats[i] for i in sk['joints']])@local
    return skin
def verify_raw():
    d,blob=read_glb('out/sp-lion.glb')
    names=bone_names(d)
    m=np.array([[w.get(b,0.) for b in names] for w in W])
    pos=np.column_stack([P[:,0],P[:,2],-P[:,1],np.full(len(P),1000)])
    for name in acts:
        errors=[]
        for fr in [0,int(.44*acts[name].frame_range[1]),int(.8*acts[name].frame_range[1])]:
            q=raw(d,blob,name,fr)
            pm=(m@q.reshape(len(q),16)).reshape(len(P),4,4)
            pt=np.einsum('vij,vj->vi',pm,pos)[:,[0,2,1]]*[1,-1,1]
            delta=np.linalg.norm(pt-pose(name,fr)*1000,axis=1)
            assert delta.max()<.01
            errors.append([round(float(delta.max()),4),np.argmax(delta).item()])
        print('COMPARE',name,errors)
verify_raw()
