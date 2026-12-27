"""Surface patches in Blender space. Each brush sample is in pixels, from the top left."""
import bpy, mathutils, os, sys, struct, json, hashlib, math
from mathutils import Vector as V
from pathlib import Path
from collections import defaultdict,Counter
from math import cos,sin,pi
import numpy as np
atlas=Path('refs/chainset.jpg').read_bytes()
digest=hashlib.sha256(atlas).hexdigest()
assert digest=='2bc6030590eb2239f2c527c8abf8fd13eed9031dc9ba697a7f78a1cc62fe38a0'
bpy.ops.wm.read_factory_settings(use_empty=True)
img=bpy.data.images.load(os.path.abspath('refs/chainset.jpg'))
mat=bpy.data.materials.new('set')
mat.use_nodes=True
tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=img
mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
# Conservative interiors of the separate paintings. Negative direction mirrors a sample.
regions={
'plate':(10,10,246,244),'skin':(38,37,215,207),'bare':(298,31,490,203),
'black':(264,896,491,1010),'rust':(12,602,499,630),'pale':(11,890,241,1012),
'beam':(12,266,498,341),'two':(11,362,498,436),'scar':(12,458,498,533),
'pins':(11,554,498,581),'bolts':(11,746,498,773),
'lip':(12,649,497,677),'ink':(12,698,497,725),'steel':(12,794,497,822),'dark':(12,842,497,869),
'wood':(529,12,1008,210),'grain':(601,15,913,207),'board':(538,86,1005,145),
'strap':(886,450,1014,532),'leather':(548,462,850,649),'binding':(535,442,857,502),
'stud':(12,276,64,330),'rivet':(446,470,501,527),'pin':(237,554,274,581),
'cut':(10,650,497,660),'edge':(77,267,435,287),
}
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
def uv(t,axis=None,pix=220,s=0.5,v=0.5,flip=False,rev=False,fit=False):
    return (t,axis,pix,s,v,flip,rev,fit)
def painted(coords,style):
    if isinstance(style,str): style=uv(style)
    t,ax,pix,s,v,flip,rev,fit=style
    x,y,X1,Y1=regions[t] if isinstance(t,str) else t
    delta=np.roll(coords,-1,axis=0)-coords
    n=np.cross(delta,np.roll(delta,-1,axis=0)).sum(axis=0) if len(coords)==3 else np.cross(coords,np.roll(coords,-1,axis=0)).sum(axis=0)
    n=n/np.linalg.norm(n)
    if ax is None:ax=delta[np.argmax((delta*delta).sum(axis=1))]
    a=ax-n*np.dot(ax,n)
    if np.linalg.norm(a)<1e-5: a=delta[0]
    a=a/np.linalg.norm(a)
    b=np.cross(n,a)
    flat=coords@np.stack([a,b],axis=1)
    if rev:flat[:,0]*=-1
    if flip:flat[:,1]*=-1
    extent=np.ptp(flat,axis=0)
    scale=np.array([X1-x,Y1-y])/np.maximum(extent,1e-8)
    density=min(scale.min(),pix)
    scale=np.minimum(scale,scale.min()*1.38) if fit else [density,density]
    return (flat-flat.min(axis=0))*scale+[x,y]+([X1-x,Y1-y]-extent*scale)*[s,v]
def ring(z,x0,x1,y0,y1):
    return [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
def row(y,x0,x1,z0,z1):
    return [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]
def side(x,y0,y1,z0,z1):
    return [(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]
def shifted(ps,d):return [tuple(a+b for a,b in zip(p,d)) for p in ps]
def key(p):return tuple(round(float(v),6) for v in p)
class Form:
    def __init__(self,name):
        self.name='sw-'+name
        self.vs=[];self.vi={};self.fs=[];self.ts=[]
    def vert(self,p):
        p=key(p)
        if p not in self.vi:self.vi[p]=len(self.vs);self.vs.append(p)
        return self.vi[p]
    def face(self,outline,t='bare',holes=(),st=None):
        ps=list(outline)
        loops=[list(range(len(ps)))]
        for h in holes:
            loops.append(list(range(len(ps),len(ps)+len(h))));ps.extend(h)
        vs=[self.vert(p) for p in ps]
        if len(set(vs))!=len(vs): raise ValueError(('duplicate',ps))
        pts=np.array(ps,float)
        tc=painted(pts[:len(outline)],t) if st is None else np.array(st,float)
        if len(ps)==3: tris=[(0,1,2)]
        elif len(ps)==4:tris=[(0,1,2),(2,3,0)]
        else:
            # Use the orthogonal projection for constrained Delaunay, even when the UV is mirrored.
            n=np.cross(np.roll(pts[:len(outline)],-1,axis=0),pts[:len(outline)]).sum(axis=0)
            flat=np.delete(pts,np.argmax(abs(n)),1)
            es=[(a,b) for f in loops for a,b in zip(f,f[1:]+f[:1])]
            vs2,_,fs,ids,_,_=mathutils.geometry.delaunay_2d_cdt(list(map(V,flat)),es,[],0,1e-7)
            assert len(vs2)==len(ps),(ps,vs2)
            tris=[]
            for f in fs:
                tri=[ids[i][0] for i in f]
                px,py=flat[tri].mean(axis=0)
                inside=False
                for i,j in es:
                    (a,b),(c,d)=flat[i],flat[j]
                    if (b>py)!=(d>py) and px<(c-a)*(py-b)/(d-b)+a:inside=not inside
                if inside:tris.append(tri)
            if len(tris)!=len(ps)-2+2*len(holes):raise ValueError((len(tris),ps))
        if holes:
            tr=np.linalg.lstsq(np.c_[pts[:len(outline)],np.ones(len(outline))],tc,rcond=None)[0]
            tc=np.c_[pts,np.ones(len(ps))]@tr
        for tr in tris:
            # Reproject the return on a folded strap when it foreshortens the brush.
            U=tc[list(tr)]
            P=pts[list(tr)]
            u,sval,v=np.linalg.svd(np.linalg.pinv(P[1:]-P[0])@(U[1:]-U[0]),full_matrices=False)
            if sval[0]>1.49*sval[1]:U=painted(P,t)
            self.fs.append([vs[i] for i in tr]);self.ts.append(list(U))
    def band(self,a,b,styles='bare',skip=()):
        assert len(a)==len(b)
        for i in range(len(a)):
            if i in skip:continue
            j=(i+1)%len(a)
            self.face([a[i],a[j],b[j],b[i]],styles[i%len(styles)] if isinstance(styles,list) else styles)
    def loft(self,rs,styles='bare',bot=None,top=None):
        if bot:self.face(rs[0],bot)
        for a,b in zip(rs,rs[1:]):self.band(a,b,styles)
        if top:self.face(rs[-1],top)
    def mesh(self,limit):
        # Weld before exporting. Traverse the dual graph to orient pierced surfaces.
        edges=defaultdict(list);adj=defaultdict(list)
        for i,f in enumerate(self.fs):
            for a,b in zip(f,f[1:]+f[:1]):edges[tuple(sorted((a,b)))].append((i,a<b))
        border=[]
        for e,adjacent in edges.items():
            if len(adjacent)==1:border.append(e);continue
            assert len(adjacent)==2,(e,adjacent)
            (a,x),(b,y)=adjacent
            adj[a].append((b,x==y));adj[b].append((a,x==y))
        flip={}; count=0;vs=np.array(self.vs)
        for i in range(len(self.fs)):
            if i in flip:continue
            count+=1;q=[i];flip[i]=False
            for j in q:
                for k,r in adj[j]:
                    if k not in flip:flip[k]=flip[j]^r;q.append(k)
                    else:assert flip[k]==flip[j]^r,(j,k)
            vol=sum(np.linalg.det(vs[self.fs[k]])*(-1 if flip[k] else 1) for k in q)
            if vol<0:
                for k in q:flip[k]=not flip[k]
        for i,back in flip.items():
            if back:self.fs[i].reverse();self.ts[i].reverse()
        print(self.name,'tris',len(self.fs),'/',limit,'V',len(vs),'shells',count,'boundary',len(border),vs.min(0),vs.max(0),flush=True)
        if border and ('steps' not in self.name or len(border)!=8):
            print('open',[[self.vs[i] for i in e] for e in border][:24])
        if 'steps' in self.name:
            assert len(border)==8 and all(abs(self.vs[i][1])==1.5 for e in border for i in e)
        else:assert not border
        tree=mathutils.bvhtree.BVHTree.FromPolygons(vs.tolist(),self.fs,all_triangles=True)
        crosses=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(self.fs[i]).intersection(self.fs[j])]
        if crosses:print('intersections',len(crosses),[(vs[self.fs[i]].tolist(),vs[self.fs[j]].tolist()) for i,j in crosses[:3]])
        assert len(self.fs)<=limit and not crosses
        m=bpy.data.meshes.new('hard')
        m.from_pydata(self.vs,[],self.fs)
        m.update()
        assert not m.validate()
        m.materials.append(mat)
        layer=m.uv_layers.new(name='UVMap')
        for i,(u,v) in enumerate(np.asarray(self.ts).reshape(-1,2)):
            layer.data[i].uv=(u/1024,1-v/1024)
        obj=bpy.data.objects.new(self.name,m)
        bpy.context.collection.objects.link(obj)
        self.pack(m)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(m)
        return dict(triangles=len(self.fs),shells=count,border=len(border),sha256=digest)
    def pack(self,m):
        # Pack Blender's finished corner data directly, preserving even the APP markers of the JPEG.
        table={};indices=[]
        def yup(a):return (a[0],a[2],-a[1])
        for tri in m.loop_triangles:
            for k in tri.loops:
                l=m.loops[k];p=m.vertices[l.vertex_index].co
                u,v=m.uv_layers.active.data[k].uv
                token=yup(p)+yup(tri.normal)+(u,1-v)
                indices.append(table.setdefault(token,len(table)))
        vertices=np.array(list(table),'<f4'); buf=bytearray();views=[];acc=[]
        def data(raw,target=None):
            buf.extend(b'\0'*(-len(buf)%4))
            d=dict(buffer=0,byteOffset=len(buf),byteLength=len(raw))
            if target:d.update(target=target)
            views.append(d);buf.extend(raw)
            return len(views)-1
        def attrs(a,t,comp=5126):
            view=data(a.tobytes(),34962 if t!='SCALAR' else 34963)
            acc.append(dict(bufferView=view,count=len(a),type=t,componentType=comp,min=a.min(0).tolist(),max=a.max(0).tolist()))
            return len(acc)-1
        primitive=dict(attributes=dict(POSITION=attrs(vertices[:,:3],'VEC3'),NORMAL=attrs(vertices[:,3:6],'VEC3'),TEXCOORD_0=attrs(vertices[:,6:],'VEC2')),indices=attrs(np.array(indices,'<u2')[:,None],'SCALAR',5123),material=0)
        j=data(atlas)
        doc=dict(asset=dict(version='2.0',generator='Blender / Chain II'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[primitive])],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(buf))],materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],textures=[dict(source=0)],images=[dict(bufferView=j,mimeType='image/jpeg')])
        meta=json.dumps(doc,separators=(',',':')).encode()
        meta+=b' '*(-len(meta)%4);buf+=b'\0'*(-len(buf)%4)
        out=struct.pack('<4sIII4s',b'glTF',2,len(meta)+len(buf)+28,len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf
        Path('out',self.name+'.glb').write_bytes(out)
