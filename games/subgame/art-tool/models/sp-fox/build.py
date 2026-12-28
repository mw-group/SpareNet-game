from pathlib import Path
import bpy, numpy as np
from sculpt import V,F,W,T,tags,team
from atlas import coords,bake,normals
from paint import paint
from package import glwrite,inspect

def imagefile(name,arr,jpeg=False):
 # raw bytes in sRGB, no display transform or third-party packages
 h,w=arr.shape[:2]; im=bpy.data.images.new(Path(name).stem,w,h,alpha=False,float_buffer=False)
 data=np.ones((h,w,4),dtype='f')
 data[:,:,:3]=arr[::-1]/255.
 im.pixels.foreach_set(data.ravel());im.update()
 im.filepath_raw=str(Path(name).resolve())
 im.file_format='JPEG' if jpeg else 'PNG'
 im.save(quality=100)
 bpy.data.images.remove(im)
 return bpy.data.images.load(str(Path(name).resolve()),check_existing=False)
def material(key,src):
 mat=bpy.data.materials.new(key)
 mat.use_nodes=True
 nt=mat.node_tree; nt.nodes.clear()
 out=nt.nodes.new('ShaderNodeOutputMaterial');out.location=(340,20)
 em=nt.nodes.new('ShaderNodeEmission')
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=src;tex.location=(-480,0)
 nt.links.new(tex.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
 nt.nodes.active=tex
 return mat
def geometry(name,v,f,uv,mat):
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(v,[],f.tolist())
 mesh.update()
 assert not mesh.validate(verbose=True)
 uv_layer=mesh.uv_layers.new(name='UVMap')
 uv_layer.data.foreach_set('uv',((uv/1024*[1,-1]+[0,1]).astype('f')).ravel())
 mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 mesh.materials.append(mat)
 ob=bpy.data.objects.new(name,mesh)
 bpy.context.scene.collection.objects.link(ob)
 return ob
def create(arm,ao,aa):
 for mesh in list(bpy.data.meshes):bpy.data.meshes.remove(mesh)
 for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
 for im in list(bpy.data.images):
  if im.name!='Render Result':bpy.data.images.remove(im)
 uv=coords()
 np.save('tmp/uv.npy',uv)
 norm=normals(V,F)
 tex=bake(uv,norm,ao,paint,aa)
 jpg='tmp/atlas.jpg'
 atlas=imagefile(jpg,tex,True)
 mats=[material(n,atlas) for n in ['Bramble','team']]
 objects=[]
 for i,name in enumerate(['body','team']):
  choose=np.isin(tags,team)==bool(i)
  ids,imap=np.unique(F[choose].ravel(),return_inverse=True)
  ob=geometry(name,V[ids]/1000,imap.reshape(-1,3),uv[choose],mats[i])
  ob.data.normals_split_custom_set_from_vertices(norm[ids].tolist())
  # Joint order follows the source armature, including the hold socket.
  groups={b.name:ob.vertex_groups.new(name=b.name) for b in arm.data.bones}
  for j,id in enumerate(ids):
   for k,t in W[id].items():groups[k].add([j],t,'REPLACE')
  ob.parent=arm
  ob.modifiers.new('Snowball','ARMATURE').object=arm
  objects.append(ob)
 arm.data.pose_position='REST'
 bpy.context.view_layer.update()
 out='out/sp-fox.glb'
 glwrite(out,objects,jpg)
 result=inspect(out)
 print('Verified output:',len(result),'motions;',len(F),'triangles',flush=True)
 return objects,uv,atlas,result
