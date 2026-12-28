"""Blender mesh -> static glTF, preserving precisely one material and original JPEG payload."""
import bpy
import numpy as np
import json,struct
from pathlib import Path
def export(path,me,jpg):
    me.calc_loop_triangles()
    vi={};idx=[]
    uv=me.uv_layers.active.data
    for tri in me.loop_triangles:
        for i in tri.loops:
            v=me.vertices[me.loops[i].vertex_index]
            x,y,z=v.co;a,b,c=v.normal;u,t=uv[i].uv
            key=(x,z,-y,a,c,-b,u,1-t)
            idx.append(vi.setdefault(key,len(vi)))
    data=np.array(list(vi),'<f4')
    vlist=[];alist=[];binary=bytearray()
    def append(payload):
        view={'buffer':0,'byteLength':len(payload),'byteOffset':len(binary)}
        vlist.append(view);binary.extend(payload)
        while len(binary)%4:binary.append(0)
        return len(vlist)-1
    for a,fmt,ct in [(data[:,:3],'VEC3',5126),(data[:,3:6],'VEC3',5126),(data[:,6:],'VEC2',5126),(np.array(idx,'<u2'),'SCALAR',5123)]:
        alist.append({'bufferView':append(a.tobytes()),'componentType':ct,'count':len(a),'type':fmt})
    alist[0].update(min=data[:,:3].min(0).tolist(),max=data[:,:3].max(0).tolist())
    tex=append(jpg)
    doc={'asset':{'version':'2.0','generator':'Windbend / Blender '+bpy.app.version_string},
         'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'hard','mesh':0}],
         'meshes':[{'name':'hard','primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
         'materials':[{'name':'solid','doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'roughnessFactor':.75,'metallicFactor':0}}],
         'textures':[{'source':0}],'images':[{'bufferView':tex,'mimeType':'image/jpeg'}],
         'accessors':alist,'bufferViews':vlist,'buffers':[{'byteLength':len(binary)}]}
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(binary),len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
