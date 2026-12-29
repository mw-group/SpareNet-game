def imagebytes(g,b,idx=0):
    bv=g['bufferViews'][g['images'][idx]['bufferView']]
    return b[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
open('tmp/police.jpg','wb').write(imagebytes(a,d))
armmat=emit('tmp/police.jpg')
arms=[];reference_normals=[]
ibm=arr(a,d,0).reshape(-1,4,4).transpose(0,2,1)
for mesh in a['meshes']:
    pr=mesh['primitives'][0];at=pr['attributes']
    v=arr(a,d,at['POSITION'])
    uv=arr(a,d,at['TEXCOORD_0']).copy();uv[:,1]=1-uv[:,1]
    faces=arr(a,d,pr['indices']).reshape(-1,3)
    am=bpy.data.meshes.new(mesh['name']);am.from_pydata(v,[],faces);am.update()
    am.uv_layers.new().data.foreach_set('uv',uv[faces].astype('f').ravel())
    am.materials.append(armmat)
    am.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'))
    reference_normals.append(arr(a,d,at['NORMAL']))
    obj=link(mesh['name'],am)
    weights=arr(a,d,at['WEIGHTS_0'])
    joints=arr(a,d,at['JOINTS_0'])
    arms.append((obj,np.column_stack([v,np.ones(len(v))]),joints,weights))
def animate(name,f):
    pos,model=solve(name,f)
    viewset(vm,model)
    mat=np.array(pos)@ibm
    skin=[]
    for (ob,v,j,w),src in zip(arms,reference_normals):
        ob.hide_render=False
        xyz=np.einsum('nkij,nj,nk->ni',mat[j],v,w)[:,:3].astype('f')
        ob.data.vertices.foreach_set('co',xyz.ravel())
        if 'sweep' not in argv or 'sheet' in argv:
            nor=np.einsum('nkij,nj,nk->ni',mat[j][:,:,:3,:3],src,w)
            nor/=np.maximum(1e-7,np.linalg.norm(nor,axis=1,keepdims=True))
            ob.data.normals_split_custom_set_from_vertices(nor.tolist())
        ob.data.update()
        skin.append(xyz)
    return skin
def review(shots,w=800,h=450,cols=2):
    pics=[]
    for name,f in shots:
        animate(name,f)
        pics.append(comp(firstperson(w,h),[173,166,153]))
    saveimage('tmp/handling.jpg',np.vstack([np.hstack(pics[i:i+cols]) for i in range(0,len(pics),cols)]))
if 'hands' in argv:
    review([('idle',0),('run',7),('fire',2),('fire',13),('aim-idle',0),('aim-fire',2),('reload-start',13),('reload-shell',4),('reload-shell',7),('reload-shell',10),('look',29),('look',68)])
def grip_test():
    panels=[]
    for name,f,y,x,dx,dz in [('idle',0,0,1,.24,.26),('idle',0,0,-1,-.13,.12),('idle',0,.348,1,0,.05),('idle',0,.348,-1,0,0),('reload-shell',6,.16,1,0,-.25),('reload-shell',6,.16,-1,-.25,-.7),('idle',0,0,-.25,-1,.45),('reload-shell',9,.16,-1,-.25,-.85)]:
        animate(name,f)
        G=solve(name,f)[1][38]
        cam.data.type='ORTHO';cam.data.ortho_scale=.225
        target=G@V((0,y,.002));v=G.to_3x3()@V((x,dx,dz))
        cam.location=target+v
        cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        panels.append(comp(picture(630,484),[171,166,156]))
    saveimage('tmp/grip.jpg',np.vstack([np.hstack(panels[i:i+2]) for i in range(0,len(panels),2)]))
if 'grip' in argv:grip_test()
if 'check' in argv:
    for n,f in [('idle',0),('reload-shell',9)]:
        pos,model=solve(n,f)
        for i in range(2,38):
            if n=='reload-shell' and i>19:break
            print(i,vec((model[38].inverted()@pos[i]).translation*1000))
        print('insertion',vec((model[38].inverted()@model[41]).translation*1000))
    review([('reload-shell',f) for f in range(16)],512,288,4)
if 'detail' in argv:
    review([('look',65),('look',71),('aim-idle',0),('idle',0),('run',8),('reload-shell',6)],960,540)
if 'sight' in argv:
    scn.cycles.samples=6
    animate('aim-idle',0)
    saveimage('tmp/notch.png',comp(firstperson(2304,1296),[166,161,139])[590:,734:1570])
if 'select' in argv:
    review([('look',i) for i in [17,26,42,50,56,62]]+[('reload-start',i) for i in (7,8)]+[('reload-shell',i) for i in (5,6)],704,396)
