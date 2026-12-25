"""Pack Blender loop triangles directly to guarantee identical JPEG bytes."""
from pathlib import Path
from collections import defaultdict
import numpy as np
import json, struct
from atlas import ROOT
import bpy

def check(name,objs):
    from mathutils.bvhtree import BVHTree
    points=[];tris=[];parts=[];dens=[]
    for ob in objs:
        md=ob.data
        off=len(points)
        points.extend([tuple(v.co) for v in md.vertices])
        for t in md.loop_triangles:
            tris.append(tuple(i+off for i in t.vertices))
            u,v,w=np.array([md.uv_layers[0].data[i].uv[:] for i in t.loops])
            a,b=v-u,w-u
            dens.append(1024*np.sqrt(abs(a[0]*b[1]-a[1]*b[0])/(t.area*2)))
    if '-far' not in name:
        assert min(dens)>=100, (name,min(dens))
    graph=defaultdict(set)
    for t in tris:
        for i in t:graph[points[i]].update([points[k] for k in t])
    count=0
    while graph:
        q=[next(iter(graph))];count+=1
        while q:
            p=q.pop()
            if p in graph:q.extend(graph.pop(p))
    tree=BVHTree.FromPolygons(points,tris,all_triangles=True)
    intr=[(i,j) for i,j in tree.overlap(tree) if i<j and not {points[k] for k in tris[i]}.intersection(points[k] for k in tris[j])]
    print('AUDIT',name,count,'shells',len(intr),'intersections','px/m',np.percentile(dens,[0,10,50]).round(1),np.min(points,0).round(3),np.max(points,0).round(3))
    if intr:
        print(' overlaps:',[(i,j) for i,j in intr[:30]])
        for i,j in intr[:1]:
            print(' ',i,j,[[list(np.array(points[k]).round(3).tolist()) for k in tris[t]] for t in (i,j)])
    return len(tris),count

def save(key,obs,jpeg):
    name='sw-'+key
    doc={'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Weighing Gate'},
         'scene':0,'scenes':[{'nodes':list(range(len(obs)))}],'nodes':[],'meshes':[],
         'extensionsUsed':['KHR_materials_unlit'],
         'materials':[],'textures':[{'source':0,'sampler':0}],
         'samplers':[{'minFilter':9987,'magFilter':9729,'wrapS':10497,'wrapT':10497}],
         'bufferViews':[],'accessors':[]}
    blob=bytearray()
    def view(data,target=0):
        d={'buffer':0,'byteOffset':len(blob),'byteLength':len(data)}
        if target:d['target']=target
        doc['bufferViews'].append(d)
        blob.extend(data)
        blob.extend(b'\x00'*(-len(blob)%4))
        return len(doc['bufferViews'])-1
    def accessor(data,typ):
        isindex=typ=='SCALAR'
        a=np.asarray(data,dtype='<u2' if isindex else '<f4')
        assert np.isfinite(a).all()
        acc={'bufferView':view(a.tobytes(),34963 if isindex else 34962),'componentType':5123 if isindex else 5126,'count':len(a),'type':typ}
        if typ=='VEC3':
            acc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        doc['accessors'].append(acc)
        return len(doc['accessors'])-1
    for i,obj in enumerate(obs):
        label='hard-light' if i else 'hard'
        md=obj.data
        doc['materials'].append({'name':'lit_shine' if i else 'set','extensions':{'KHR_materials_unlit':{}},
           'doubleSided':bool(('lamp' in key or 'steps' in key or key=='wall') and not i),
           'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.0}})
        idx=[];points=[];norms=[];uvs=[];seen={}
        for t in md.loop_triangles:
            nx,ny,nz=t.normal
            for loop in t.loops:
                p=md.loops[loop].vertex_index
                x,y,z=md.vertices[p].co
                u,v=md.uv_layers[0].data[loop].uv
                assert -.00001<=u<=1.00001 and -.00001<=v<=1.00001,(key,loop,u,v)
                ident=(p,u,v,nx,ny,nz)
                if ident not in seen:
                    seen[ident]=len(points)
                    points.append((x,z,-y))
                    norms.append((nx,nz,-ny))
                    uvs.append((u,1-v))
                idx.append(seen[ident])
        attrs={'POSITION':accessor(points,'VEC3'),'NORMAL':accessor(norms,'VEC3'),'TEXCOORD_0':accessor(uvs,'VEC2')}
        doc['nodes'].append({'name':label,'mesh':i})
        doc['meshes'].append({'name':label,'primitives':[{'mode':4,'attributes':attrs,'indices':accessor(idx,'SCALAR'),'material':i}]})
    doc['images']=[{'name':'pass-ink','bufferView':view(jpeg),'mimeType':'image/jpeg'}]
    doc['buffers']=[{'byteLength':len(blob)}]
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    glb=struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(blob),len(header),b'JSON')+header+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    (ROOT/'out'/(name+'.glb')).write_bytes(glb)
def export(models):
    jpeg=(ROOT/'tmp/atlas.jpg').read_bytes()
    for key,objs in models.items():
        check(key,objs)
        save(key,objs,jpeg)
