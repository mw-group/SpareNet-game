import bpy,numpy as np
from collections import Counter
from pathlib import Path
def uvcoords(m):
    uv=np.zeros(6*len(m.f),np.float32)
    m.me.uv_layers.active.data.foreach_get('uv',uv)
    return uv.reshape(-1,3,2).astype(float)
def signed(uv):
    d=uv[:,1:]-uv[:,:1]
    return d[:,0,0]*d[:,1,1]-d[:,1,0]*d[:,0,1]
def charts(m):
    p=list(range(len(m.f)))
    def root(i):
        while p[i]!=i:i=p[i]
        return i
    e={}
    for i,f in enumerate(m.f):
        for a,b in zip(f,np.roll(f,1)):
            if tuple(sorted((a,b))) in m.seams_obj:continue
            if (b,a) in e:p[root(i)]=root(e[b,a])
            e[a,b]=i
    return np.array([root(i) for i in range(len(p))])
def save(file,pix,fmt='PNG',quality=98):
    h,w=pix.shape[:2]
    image=bpy.data.images.new('bake',width=w,height=h,alpha=False,float_buffer=True)
    pix=np.clip(pix/255,0,1)
    land=np.where(pix<.04045,pix/12.92,((pix+.055)/1.055)**2.4)
    image.pixels.foreach_set(np.concatenate([land,np.ones((h,w,1))],2).astype('f').ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format=fmt
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=quality
    sc.render.dither_intensity=0
    image.save_render(str(Path(file).resolve()),scene=sc)
    bpy.data.images.remove(image)
def layout(models,cache=False):
    bpy.ops.object.select_all(action='DESELECT')
    for m in models.values():
        m.me.uv_layers.new(name='Atlas')
        m.seams_obj={tuple(sorted(e.vertices[:])) for e in m.me.edges if e.use_seam}
        m.chart=charts(m)
        m.obj.select_set(True)
    bpy.context.view_layer.objects.active=models['body'].obj
    def edit():
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
    if not cache:
        edit()
        bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,margin=.001)
        bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode='OBJECT')
        for name,m in models.items():
            uv=uvcoords(m)
            for ch in np.unique(m.chart):
                sel=m.chart==ch
                key=Counter(m.part[sel]).most_common()[0][0]
                factor=dict(head=1.67,light=2.4,inside=.45,sole=.50,digit=1.0,hand=1.25,
                    skirt=.9,wick=.84,drip=.86,backdrop=.9,shirt=.94,boot=.95,shell=1.1).get(key,1)
                if key=='shell' and (m.v[m.f[sel]][:,:,1].mean()>-68):factor=.80
                uv[sel]*=factor
            m.me.uv_layers.active.data.foreach_set('uv',uv.astype('f').ravel())
        edit()
        bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',margin_method='FRACTION',margin=4.7/1024,shape_method='CONCAVE')
        bpy.ops.object.mode_set(mode='OBJECT')
        np.savez('tmp/uv.npz',**{k:uvcoords(m) for k,m in models.items()})
    total=0.
    rng=np.random.default_rng(29)
    chartmap=np.zeros((1024,1024,3),'f')
    for name,m in models.items():
        m.uv=np.load('tmp/uv.npz')[name]
        m.me.uv_layers.active.data.foreach_set('uv',m.uv.astype('f').ravel())
        areas=signed(m.uv)*524288
        total+=sum(areas)
        print('UV',name,len(np.unique(m.chart)),np.round(np.sum(areas)),areas.min(),Counter(m.part[areas<=0]))
        for ch in np.unique(m.chart):
            sel=m.chart==ch
            if np.any(areas[sel]<=0):print('flipped',ch,Counter(m.part[sel]),np.flatnonzero(sel & (areas<=0))[:12])
        c=rng.random((len(m.f),3))*155+90
        indices,y,x,w=texels(m.uv)
        chartmap[y,x]=c[m.chart[indices]]*(.6+w.min(axis=1)[:,None])
        o=np.bincount(y*1024+x,minlength=1024**2)
        overlap=o[y*1024+x]>1
        if overlap.any():print('repeated boundary samples',np.unique(indices[overlap])[:15],overlap.sum(),Counter(m.part[indices[overlap]]),Counter(m.chart[indices[overlap]]))
    print('Coverage %.2f'%(100*total/1024**2))
    save('tmp/layout.png',chartmap)
def texels(uv,N=1024):
    q=uv*N-.5
    mn=np.maximum(np.ceil(q.min(axis=1)).astype(int),0)
    mx=np.minimum(np.floor(q.max(axis=1)).astype(int),N-1)
    nw,nh=(mx-mn+1).T
    n=nw*nh
    i=np.repeat(np.arange(len(n)),n)
    j=np.arange(len(i))-np.repeat(np.cumsum(n)-n,n)
    x=mn[i,0]+j%nw[i]; y=mn[i,1]+j//nw[i]
    L=np.linalg.inv(q[:,1:]-q[:,:1])
    w=np.einsum('ij,ijk->ik',np.stack([x,y],1)-q[i,0],L[i])
    w=np.column_stack([1-w.sum(1),w])
    sel=w.min(1)>=-1e-7
    return i[sel],y[sel],x[sel],w[sel]
