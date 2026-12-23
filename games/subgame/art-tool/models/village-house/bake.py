def bake_ao(ob):
    select_only([ob])
    target=bpy.data.images.new("Occlusion",1024,1024,alpha=True,float_buffer=True)
    target.colorspace_settings.name='Non-Color'
    ms=[]
    for m in ob.data.materials:
        t=m.node_tree
        occ=t.nodes.new('ShaderNodeAmbientOcclusion')
        occ.inputs['Distance'].default_value=.73
        occ.samples=6
        t.links.new(occ.outputs[0],t.nodes.get('Emission').inputs[0])
        node=t.nodes.new('ShaderNodeTexImage')
        node.image=target
        t.nodes.active=node
        ms.append((t,occ,node))
    sc.cycles.samples=5
    bpy.ops.object.bake(type='EMIT',margin=0,use_clear=True)
    px=np.empty(1024*1024*4,'f')
    target.pixels.foreach_get(px)
    px=px.reshape(1024,1024,4)[::-1]
    for t,occ,node in ms:
        t.nodes.remove(occ);t.nodes.remove(node)
        t.links.new(t.nodes.get('Image Texture').outputs[0],t.nodes.get('Emission').inputs[0])
    return px[:,:,0].copy(),px[:,:,0]>.00001
def blur(x,n=2):
    for k in range(n):
        for ax in [0,1]:
            x=.5*x+.25*(np.roll(x,1,ax)+np.roll(x,-1,ax))
    return x
def extend(col,mask,n):
    for k in range(n):
        add=np.zeros_like(col)
        count=np.zeros(mask.shape,'f')
        for ax in (0,1):
            for step in (-1,1):
                m=np.roll(mask,step,ax)&~mask
                count+=m
                add[m]+=np.roll(col,step,ax)[m]
        ok=count>0
        col[ok]=add[ok]/count[ok,None]
        mask=mask|ok
    return col
charts(near,1024)
ao,mask=bake_ao(near)
log('Mask',mask.mean(),ao[mask].mean())
weight=blur(mask.astype('f'),3)
ao=blur(ao*mask,3)/np.maximum(weight,.00001)
occlusion=np.where(mask,1-ao,0)
lit=base*(1-occlusion[:,:,None]*[.61,.665,.588])+occlusion[:,:,None]*[.47,1.21,4.28]
final=extend(lit,mask,10)
image=save('tmp/mulberry',final)
for m in near.data.materials:m.node_tree.nodes.get('Image Texture').image=image
