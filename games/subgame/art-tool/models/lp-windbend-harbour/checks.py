import struct,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
def pack(f,args):return struct.pack('<'+f,*args)
def chunk(data,tag):
    data+= (b' ' if tag==b'JSON' else b'\0')*((-len(data))%4)
    return pack('I',[len(data)])+tag+data

def export(path,objects,jpg):
    """Use Blender loop triangles and split normals. Keep the original JPG stream intact."""
    d={'asset':{'version':'2.0','generator':'Blender 5.1 / Windbend Harbour'},
       'extensionsUsed':['KHR_materials_unlit'],'scene':0,'scenes':[{'nodes':list(range(len(objects)))}],
       'nodes':[],'meshes':[],'materials':[],'images':[{'name':'Tern','mimeType':'image/jpeg','bufferView':0}],
       'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
       'bufferViews':[],'accessors':[]}
    raw=bytearray()
    def block(buf):
        raw.extend(b'\x00'*((-len(raw))%4))
        d['bufferViews'].append({'buffer':0,'byteOffset':len(raw),'byteLength':len(buf)})
        raw.extend(buf)
        return len(d['bufferViews'])-1
    def accessor(ar,kind,typ=5126):
        a=np.asarray(ar,dtype='<f4' if typ==5126 else '<u2')
        k={'bufferView':block(a.tobytes()),'componentType':typ,'count':len(a),'type':kind}
        if kind=='VEC3':
            k.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        d['accessors'].append(k)
        return len(d['accessors'])-1
    def xyz(p):return p.x,p.z,-p.y
    block(jpg)
    for i,ob in enumerate(objects):
        me=ob.data
        me.calc_loop_triangles()
        uv=me.uv_layers.active.data
        vertices={}
        ids=[]
        for tri in me.loop_triangles:
            for k in tri.loops:
                lp=me.loops[k]
                t=uv[k].uv
                key=(*xyz(me.vertices[lp.vertex_index].co),*xyz(me.corner_normals[k].vector),t[0],1-t[1])
                ids.append(vertices.setdefault(key,len(vertices)))
        arr=np.array(list(vertices))
        attrs={'POSITION':accessor(arr[:,:3],'VEC3'),'NORMAL':accessor(arr[:,3:6],'VEC3'),'TEXCOORD_0':accessor(arr[:,6:],'VEC2')}
        idx=accessor(ids,'SCALAR',5123)
        d['nodes'].append({'name':ob.name,'mesh':i})
        d['meshes'].append({'name':me.name,'primitives':[{'attributes':attrs,'indices':idx,'material':i}]})
        d['materials'].append({'name':me.materials[0].name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1},'extensions':{'KHR_materials_unlit':{}}})
    d['buffers']=[{'byteLength':len(raw)}]
    body=chunk(json.dumps(d,separators=(',',':')).encode(),b'JSON')+chunk(bytes(raw),b'BIN\0')
    path.write_bytes(b'glTF'+pack('II',[2,12+len(body)])+body)
def read(path):
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    data=raw[28+n:]
    def buf(ix):
        b=doc['bufferViews'][ix]
        off=b.get('byteOffset',0)
        return data[off:off+b['byteLength']]
    def arr(ix):
        a=doc['accessors'][ix]
        typ={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        ar=np.frombuffer(buf(a['bufferView']),dtype=typ,offset=a.get('byteOffset',0))
        return ar.reshape((a['count'],-1))
    pts=[];inds=[];names=[];bboxes=[]
    for node in doc['nodes']:
        me=doc['meshes'][node['mesh']]
        assert not set(node)&{'rotation','translation','scale','matrix'}
        for p in me['primitives']:
            att=p['attributes']
            names.append((node['name'],me['name'],doc['materials'][p['material']]['name']))
            xyz=arr(att['POSITION'])
            bboxes.append([xyz.min(0),xyz.max(0)])
            ix=arr(p['indices']).reshape((-1,3)).astype('i')
            if doc.get('images'):
                assert set(att)=={'POSITION','TEXCOORD_0','NORMAL'}
                norm=arr(att['NORMAL'])
                assert abs(np.linalg.norm(norm,axis=1)-1).max()<.001
                tex=arr(att['TEXCOORD_0'])
                assert tex.min()>=0 and tex.max()<=1
                assert 'targets' not in p
                a,b,c=tex[ix].transpose(1,0,2)
                u,v=b-a,c-a
                assert np.min(abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]))>1e-9
                a,b,c=xyz[ix].transpose(1,0,2)
                assert np.all((np.cross(b-a,c-a)*norm[ix[:,0]]).sum(axis=1)>0)
            inds.append(ix+sum(len(x) for x in pts))
            pts.append(xyz)
    pts=np.vstack(pts)
    inds=np.vstack(inds)
    jpg=None
    if doc.get('images'):
        assert len(doc['images'])==len(doc['textures'])==1
        jpg=buf(doc['images'][0]['bufferView'])
        assert jpg[:2]==b'\xff\xd8'
    return np.array([pts.min(0),pts.max(0)]),pts,inds,names,jpg,np.array(bboxes)
def geometry(pts,inds,verbose=False):
    xyz,idx=np.unique(pts,axis=0,return_inverse=True)
    tri=idx.flatten()[inds]
    edges={}
    graph={}
    for i,j,k in tri:
        for a,b in [(i,j),(j,k),(k,i)]:
            assert (a,b) not in edges,(a,b)
            edges[a,b]=1
            graph.setdefault(a,set()).add(b)
    assert all((b,a) in edges for a,b in edges)
    comps=[]
    while graph:
        part=set()
        q=[next(iter(graph))]
        while q:
            a=q.pop()
            if a not in part:
                part.add(a)
                q.extend(graph.pop(a))
        comps.append(part)
    for part in comps:
        ts=xyz[[t for t in tri if t[0] in part]].astype('d')
        vol=np.sum(np.einsum('ij,ij->i',np.cross(ts[:,0],ts[:,1]),ts[:,2]))/6
        if verbose:print('volume',vol)
        assert vol>0
    tree=BVHTree.FromPolygons(xyz.tolist(),tri.tolist(),all_triangles=True)
    overlaps=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(tri[a])&set(tri[b])]
    if overlaps:
        print('OVERLAP',len(overlaps))
        for a,b in overlaps[:5]:print(a,b,xyz[tri[a]],xyz[tri[b]])
    # Altitude of the narrowest triangle
    t=xyz[tri]
    lengths=np.linalg.norm(t-np.roll(t,1,axis=1),axis=2)
    h=np.linalg.norm(np.cross(t[:,0]-t[:,1],t[:,2]-t[:,1]),axis=1)/lengths.max(1)
    if h.min()<.01:print('narrow triangle',h.min(),t[h.argmin()])
    assert h.min()>=.01 and not overlaps
    return len(comps),len(overlaps)
def check(root,files,verbose=True):
    rows=[]
    shared=set()
    for f in files:
        path=f+'.glb'
        old,_,_,before,_,oldbb=read(root/'refs'/path)
        new,pts,tris,names,jpg,newbb=read(root/'out'/path)
        shared.add(hashlib.sha256(jpg).hexdigest())
        cap={'crane':530,'ship':860,'boat':100}.get(f,650 if f.endswith('2') else 330)
        err=abs(100*(np.ptp(new,axis=0)/np.ptp(old,axis=0)-1)).max()
        delta=abs(new-old).max()
        print(f,len(tris),round(float(err),4),round(float(delta),5),names)
        assert len(tris)<=cap and err<2 and before==names
        if len(names)>1:assert np.max(abs(oldbb[1]-newbb[1]))<.001
        # Verify the dimensions on the embedded stream, independently of Blender.
        sof=jpg.find(b'\xff\xc0')
        if sof<0:sof=jpg.find(b'\xff\xc2')
        assert sof>0 and struct.unpack_from('>HH',jpg,sof+5)==(1024,1024)
        assert abs(new-old).max()<.001
        n,over=geometry(pts,tris,verbose)
        if verbose and len(names)>1:print('luminous',oldbb[1],newbb[1])
        rows.append((f,len(tris),cap,old,new,err,n,names,over))
    assert len(shared)==1
    return rows,shared.pop()
def notes(root,rows,shared):
    def xyz(a):
        return ' × '.join(f'{v:.4f}' for v in a)
    def bbox(a):
        return ' to '.join('(' + ', '.join(f'{v:.4f}' for v in p) + ')' for p in a)
    lines=['# Windbend Harbour','',
        'All 11 exports use the same embedded 1024 × 1024 JPEG at quality 98. The painted regions have 5 px of edge bleed on each side, giving 10 px between neighbouring regions. The materials use a single unlit base colour map.',
        '',f'JPEG SHA-256 `{shared}`','',
        '## File checks','',
        'The rebuild reads the exported GLBs and compares their mesh, node and material names, transformations and position bounds with the matching files in `refs/`. An origin match means both files use identity transforms at (0, 0, 0). Dimensions are glTF X × Y × Z in metres, with +Y up. The error is the largest relative difference on any axis.',
        '',
        '| File | Triangles / limit | Loose shells | Reference size | Export size | Max error | Names | Origin |',
        '|---|---:|---:|---|---|---:|---|---|']
    for f,t,cap,old,new,err,n,names,over in rows:
        assert not over
        lines.append(f'| {f}.glb | {t} / {cap} | {n} | {xyz(np.ptp(old,axis=0))} | {xyz(np.ptp(new,axis=0))} | {err:.4f}% | Match | Match |')
    lines+=['','Every file has mesh and node `hard` with material `solid`. The ship and crane also keep `hard-light` with `lit_shine`. The four forward window strips and the mast beacon match their reference light bounds to within 1 mm. The crane reaches towards Blender −Y. Both vessels keep their reference bows towards +X.',
        '',
        'Shells count connected surfaces after joining equal positions across UV, normal and material seams. Counting each object separately gives one body and four light strips for the ship, and one body and one beacon for the crane. The sailboat has a continuous hull and mast plus two sails. Each stacked pair has two separate containers.',
        '','## Position bounds','',
        'These minimum and maximum coordinates include the below-water keels and the crane feet. Values are in metres from the file origin.',
        '',
        '| File | Reference | Export |','|---|---|---|']
    for f,t,cap,old,new,err,n,names,over in rows:
        lines.append(f'| {f}.glb | {bbox(old)} | {bbox(new)} |')
    lines+=['','## Art review','',
        'The door latches soften at close range. The white tern repeats across the ship’s cargo, and the sails look quite thin when seen straight down the mast line.',
        '','## Rebuild','',
        'Run `node blender.mjs make.py` from the project directory. Use `node blender.mjs make.py -- refs` for the originals and `node blender.mjs make.py -- proof near` for the extra inspection views. The concept was drawn with the built-in image tool. The prompt is saved in `concept.txt`.','']
    (root/'out'/'notes.md').write_text('\n'.join(lines),encoding='utf8')
