import os,bpy,struct,json,numpy as np
def run():
    # Reference the host exporter's tangent convention on a +X,+Y UV plane.
    me=bpy.data.meshes.new('Basis')
    me.from_pydata([(0,0,0),(1,0,0),(0,1,0)],[],[(0,1,2)])
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array([0,0,1,0,0,1],'f'))
    ob=bpy.data.objects.new('Basis',me)
    bpy.context.scene.collection.objects.link(ob)
    me.calc_tangents()
    print('Host',me.loops[0].tangent[:],me.loops[0].bitangent_sign)
    path=os.path.abspath('tmp/basis.glb')
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_tangents=True,export_texcoords=True,export_normals=True,export_yup=True)
    b=open(path,'rb').read()
    j=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+j])
    attrs=g['meshes'][0]['primitives'][0]['attributes']
    for k,t in attrs.items():
        a=g['accessors'][t];v=g['bufferViews'][a['bufferView']]
        print(k,np.frombuffer(b,dtype='f',offset=28+j+v.get('byteOffset',0),count=v['byteLength']//4).reshape(3,-1))
