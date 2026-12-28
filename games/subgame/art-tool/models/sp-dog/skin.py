import numpy as np,json,struct
from inspectrig import read,acc
from atlas import layout,pack
class Surface:
    def __init__(self):
        import bpy,bmesh
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        import sculpt as g
        self.charts=g.charts;self.team=g.team
        self.weights=g.W
        # Work as a welded mesh up until material separation
        mesh=bpy.data.meshes.new('puppy')
        mesh.from_pydata(g.P.tolist(),[],g.F)
        bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table()
        for i in range(2):
            upd=[]
            for vert in bm.verts:
                part=g.parts[vert.link_faces[0].index]
                t=.25
                if part in ('face','nape'):
                    x,y,z=vert.co
                    t=.075 if abs(x)<182 and y<-220 else .22
                if part.startswith(('leg','foot','ankle','leather','scarf')):t=.105
                if part.startswith(('socket','thumb','topjoin','streamer','throat')):t=.45
                if part in ['prick','flop','puff']:t=.35
                target=sum((e.other_vert(vert).co for e in vert.link_edges),Vector())/len(vert.link_edges)
                if vert.co.z<1:t=0
                upd.append(vert.co.lerp(target,t))
            for vert,x in zip(bm.verts,upd):vert.co=x
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.normal_update()
        print('volume',bm.calc_volume(signed=True)*1e-9,'boundary',sum(not a.is_manifold for a in bm.edges))
        par={frozenset(f):i for i,f in enumerate(g.F)}
        bm.to_mesh(mesh)
        self.pos=np.array([v.co[:] for v in mesh.vertices])
        self.n=np.array([v.normal[:] for v in mesh.vertices])
        ff=[];uu=[];kk=[]
        for tri in mesh.loop_triangles:
            f=mesh.polygons[tri.polygon_index]
            i=par[frozenset(f.vertices)]
            ff.append(tuple(tri.vertices));kk.append(g.parts[i])
            uu.append([g.UV[i][g.F[i].index(k)] for k in tri.vertices])
        self.tris=np.array(ff);self.local=np.array(uu);self.keys=np.array(kk)
        boxes=layout(g.charts)
        self.tc=np.array([pack(boxes,k,u) for k,u in zip(kk,self.local)])
        def collisions():
            b=BVHTree.FromPolygons(self.pos.tolist(),ff,all_triangles=True)
            from collections import Counter
            pairs=[(i,j) for i,j in b.overlap(b) if i<j and not set(ff[i]).intersection(ff[j])]
            print('crossings',len(pairs),Counter((kk[i],kk[j]) for i,j in pairs))
            for i,j in pairs:print(kk[i],kk[j],self.pos[list(ff[i])].mean(axis=0).astype(int),self.pos[list(ff[j])].mean(axis=0).astype(int))
            return b
        b=collisions()
        self.occl=np.zeros((len(self.pos),2))
        # cosine weighted hemisphere; two scales of ambient/contact shadow
        for i,(p,n) in enumerate(zip(self.pos,self.n)):
            z=Vector(n);x=z.orthogonal().normalized();y=z.cross(x)
            origin=Vector(p)+z*1
            oc=occ=0
            for j in range(44):
                t=(j+.5)/44;a=j*2.399963+i*1.37
                direction=(x*np.cos(a)+y*np.sin(a))*np.sqrt(t)+z*np.sqrt(1-t)
                hit,normal,face,d=b.ray_cast(origin,direction,330)
                if hit is not None:
                    oc+=(1-d/330)**2
                    occ+=max(0,1-d/82)**2
            self.occl[i]=oc/44,occ/44
        np.savez('tmp/data.npz',pos=self.pos,n=self.n,occl=self.occl,keys=self.keys,tris=self.tris,local=self.local,tc=self.tc)
        with open('tmp/groups.json','w') as fp:json.dump(self.weights,fp)
        bm.free()
    def build_objects(self,bpy,rig,img):
        self.objects=[]
        for x in list(bpy.data.materials):bpy.data.materials.remove(x,do_unlink=True)
        for isteam in [False,True]:
            name='team' if isteam else 'body'
            mat=bpy.data.materials.new(name if isteam else 'Biscuit')
            mat.use_nodes=True
            nt=mat.node_tree;nt.nodes.clear()
            tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img
            em=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
            nt.links.new(tex.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0]);nt.nodes.active=tex
            sel=np.array([k in self.team for k in self.keys])==isteam
            ids,inv=np.unique(self.tris[sel],return_inverse=True)
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata((self.pos[ids]/1000).tolist(),[],inv.reshape(-1,3).tolist())
            mesh.uv_layers.new(name='Paint').data.foreach_set('uv',self.tc[sel].astype('f').ravel())
            mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
            mesh.normals_split_custom_set_from_vertices(self.n[ids].tolist())
            obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
            obj.data.materials.append(mat)
            obj.parent=rig;obj.modifiers.new('Snowball','ARMATURE').object=rig
            groups={b.name:obj.vertex_groups.new(name=b.name) for b in rig.data.bones}
            for i,k in enumerate(ids):
                ws=self.weights[k]
                for bone,w in ws.items():groups[bone].add([i],w/sum(ws.values()),'REPLACE')
            self.objects.append(obj)
    def write(self,path,jpg):
        # Copy sampled accessors verbatim rather than resampling quaternions or changing the bind axes.
        j,b=read('refs/sp-moves.glb')
        data=bytearray()
        old=j['accessors'];views=j['bufferViews'];new=[];newviews=[]
        def store(buf):
            while len(data)%4:data.append(0)
            newviews.append(dict(buffer=0,byteOffset=len(data),byteLength=len(buf)))
            data.extend(buf)
            return len(newviews)-1
        ids={}
        def preserve(i):
            if i not in ids:
                a=old[i].copy();v=views[a['bufferView']];offset=v.get('byteOffset',0)
                a['bufferView']=store(b[offset:offset+v['byteLength']]);ids[i]=len(new);new.append(a)
            return ids[i]
        sk=j['skins'][0]
        sk['inverseBindMatrices']=preserve(sk['inverseBindMatrices'])
        for a in j['animations']:
            for s in a['samplers']:
                for k in ['input','output']:s[k]=preserve(s[k])
        def add(a,typ,ctype=5126):
            a=np.asarray(a,{5126:'<f4',5123:'<u2',5121:'u1'}[ctype])
            ac=dict(bufferView=store(a.tobytes()),type=typ,componentType=ctype,count=len(a))
            if typ=='VEC3':ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            new.append(ac)
            return len(new)-1
        bones={j['nodes'][n]['name']:i for i,n in enumerate(sk['joints'])}
        for i,obj in enumerate(self.objects):
            mesh=obj.data
            points=np.array([v.co[:] for v in mesh.vertices])[:,[0,2,1]]*[1,1,-1]
            n=np.array([x.vector[:] for x in mesh.corner_normals])[:,[0,2,1]]*[1,1,-1]
            uv=np.array([p.uv[:] for p in mesh.uv_layers.active.data]);uv[:,1]=1-uv[:,1]
            idx=np.array([x.vertex_index for x in mesh.loops])
            # Split only at UV seams
            _,keep,faces=np.unique(np.c_[idx,uv],axis=0,return_inverse=True,return_index=True)
            joints=np.zeros((len(points),4),int);weights=np.zeros((len(points),4))
            for k,v in enumerate(mesh.vertices):
                for l,g in enumerate(v.groups):
                    joints[k,l]=bones[obj.vertex_groups[g.group].name];weights[k,l]=g.weight
            vert=idx[keep]
            attrs=dict(POSITION=add(points[vert],'VEC3'),NORMAL=add(n[keep],'VEC3'),TEXCOORD_0=add(uv[keep],'VEC2'),JOINTS_0=add(joints[vert],'VEC4',5121),WEIGHTS_0=add(weights[vert],'VEC4'))
            j['meshes'][i]=dict(name=obj.name,primitives=[dict(attributes=attrs,indices=add(faces.ravel(),'SCALAR',5123),material=i)])
        j['images']=[dict(name='Biscuit',mimeType='image/jpeg',bufferView=store(open(jpg,'rb').read()))]
        j['materials'][0]['name']='Biscuit'
        j['asset']['generator']='Blender 5.1 / Biscuit'
        j['accessors']=new;j['bufferViews']=newviews
        while len(data)%4:data.append(0)
        j['buffers']=[dict(byteLength=len(data))]
        raw=json.dumps(j,separators=(',',':')).encode()
        raw+=b' '*(-len(raw)%4)
        with open(path,'wb') as f:
            f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(data),len(raw),b'JSON')+raw+struct.pack('<I4s',len(data),b'BIN\0')+data)
