import os,numpy as np
import ink

def raster(data,aa=3):
    size=512*aa

    image=np.zeros((size,size))
    for P,N,F,UV,tags in data:
        for tag in sorted(set(tags)):
            points=[];normals=[];indices=[]
            for tri,uv in zip(F[tags==tag],UV[tags==tag]):
                q=uv*aa-.5
                a,b,c=q
                M=np.stack([a-c,b-c]).T
                assert abs(np.linalg.det(M))>1e-7,tag
                x,y=np.ceil(q.min(0)).astype(int);X,Y=np.floor(q.max(0)).astype(int)
                jj,ii=np.mgrid[y:Y+1,x:X+1].reshape(2,-1)
                w=np.linalg.inv(M)@(np.stack([ii,jj])-c[:,None])
                w=np.array([*w,1-w.sum(0)]).T;sel=w.min(1)>=-1e-7
                if not sel.any():continue
                points.append(w[sel]@P[tri]);normals.append(w[sel]@N[tri])
                indices.append(np.array([ii[sel],jj[sel]]).T)
            p=np.concatenate(points);n=np.concatenate(normals);ij=np.concatenate(indices);n/=np.maximum(1e-7,np.linalg.norm(n,axis=1)[:,None])
            image[ij[:,1],ij[:,0]]=ink.paint(str(tag),p,n,(ij+.5)/aa)
    a=image.reshape(512,aa,512,aa).sum((1,3))
    count=(image>0).reshape(512,aa,512,aa).sum((1,3))
    a/=np.maximum(count,1)
    mask=count>0
    print('coverage',round(np.mean(image>0),3))
    # Extend paint into gutters before JPEG compression and mip generation.
    for step in range(9):
        orig=mask.copy()
        for axis in [0,1]:
            for v in [-1,1]:
                ids=np.roll(orig,v,axis=axis)&~mask
                a[ids]=np.roll(a,v,axis=axis)[ids]
                mask[ids]=True
    # Restore the contrast of individual bristles after supersampling.
    for radius,k in ((1,.72),(2,.24)):
        low=a.copy()
        for axis in (0,1):
            low=.5*low+.25*np.roll(low,-radius,axis)+.25*np.roll(low,radius,axis)
        a+=k*(a-low)
    a[~mask]=64
    col=a[::-1,:,None]*np.array([1.022,.998,.963])
    return np.clip(col/255.,0,1)
def finish(objs,data):
    import bpy
    ink.read(bpy.data.images.load(os.path.abspath('concept.png')))
    col=raster(data)
    img=bpy.data.images.new('Sumi',width=512,height=512,alpha=False)
    img.pixels.foreach_set(np.concatenate([col,np.ones((512,512,1))],2).astype('f').ravel())
    img.filepath_raw=os.path.abspath('tmp/ink.jpg');img.file_format='JPEG';img.save(quality=99)
    img=bpy.data.images.load(img.filepath_raw,check_existing=False)
    mat=bpy.data.materials.new('India ink')
    mat.use_nodes=True;nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    for o in objs:o.data.materials.append(mat)
