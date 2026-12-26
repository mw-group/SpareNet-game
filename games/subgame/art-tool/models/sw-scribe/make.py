import bpy, bmesh, os,sys,time,copy
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
from form import *
from meshwork import *
start=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(path):
    image=bpy.data.images.load(os.path.abspath(path))
    image.colorspace_settings.name='Non-Color'
    f=np.zeros(image.size[0]*image.size[1]*4,dtype='f')
    image.pixels.foreach_get(f)
    return (f.reshape(image.size[1],image.size[0],4)[::-1,:,:3].mean(2)*255).copy()
def save(path,pixels):
    h,w=pixels.shape[:2]
    im=bpy.data.images.new('paint',w,h,alpha=False)
    im.pixels.foreach_set(np.concatenate([np.clip(pixels[::-1]/255,0,1),np.ones((h,w,1))],axis=-1).astype('f').ravel())
    im.file_format='JPEG' if path.endswith('jpg') else 'PNG'
    im.filepath_raw=os.path.abspath(path)
    im.save(quality=98);bpy.data.images.remove(im)
def clay(m):
    me=bpy.data.meshes.new(m.name)
    me.from_pydata(m.V*.001,[],m.T.tolist())
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free()
    for i,p in enumerate(me.polygons):
        a=list(m.T[i]); b=list(p.vertices)
        m.uv[i]=m.uv[i][[a.index(q) for q in b]]
        m.T[i]=b
    m.N=normals(m,m.V)
    m.mesh=me
    ob=bpy.data.objects.new(m.name,me)
    bpy.context.collection.objects.link(ob)
    m.obj=ob

def main():
    os.makedirs('tmp',exist_ok=True)
    os.makedirs('out',exist_ok=True)
    if "proof" in sys.argv:
        from work import proof
        proof();return
    from cleanup import prune,count_shells,separate
    from refine import reduce_body,seat_locks
    from ink import paint
    ms=model()
    body,desk,brush=ms
    # Build the accepted surface first. It supplies the skin fit and the
    # brushwork throughout the original UV charts, even on reduced panels.
    prune(body)
    trim(body,4328)
    trim(brush,len(brush.T))
    for m in ms:
        m.finish()
        clay(m)
    separate(body)
    body.N=normals(body,body.V)
    pack(ms)
    before=copy.copy(body)
    body.V=body.V.copy()
    seat_locks(body)
    cage=copy.copy(body)
    reduce_body(body,3498-len(desk.T)-len(brush.T))
    separate(body,55,('face','jaw','ear','shell','pin','digit','palm','thumb',
                      'wrist','page','cord','inkstone','tuck'))
    body.N=normals(body,body.V)
    pack(ms)
    count=sum(len(m.T) for m in ms)
    assert 3300<=count<=3500
    for m in ms:
        me=m.mesh
        me.clear_geometry()
        me.from_pydata(m.V*.001,[],m.T.tolist())
        layer=me.uv_layers.new(name='UVMap')
        coords=m.UV.reshape(-1,2)/1024
        coords[:,1]=1-coords[:,1]
        layer.data.foreach_set('uv',coords.astype('f').ravel())
        me.update()
        print(m.name,len(m.T),'triangles',len(count_shells(m)),'shells',
              max(map(len,m.W)),'influences')
    print('Final triangles',count,'geometry',time.time()-start)
    atlas=paint([cage,desk,brush],load)
    save('tmp/atlas.jpg',atlas)
    print('painted',time.time()-start)
    if 'colour' in sys.argv:
        from study import study,read_rgb,views,profile,compare
        atlas=read_rgb('tmp/atlas.jpg')
        study(ms,save,'paint',atlas)
        profile(ms,save,atlas)
        views(ms,save,atlas)
        compare(before,body,save,atlas,'shape')
        return
    from publish_scribe import deliver
    deliver(ms,atlas,save,sys.argv)
    print('done',time.time()-start)
main()
