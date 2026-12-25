"""Independent GLB inspection, coverage and delivery notes."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,struct,io
from check import intersect
import numpy as np
from form import cycle,Counter,V,around,cos,sin
names=['sw-gallery','sw-hoist','sw-scale','sw-scale-small','sw-crates']
budgets=[(420,44),(400,60),(640,70),(260,24),(240,30)]
def read(file,lod):
    b=Path('out/'+file+'.glb').read_bytes()
    magic,version,size,jlen,t=struct.unpack('<4sIII4s',b[:20]);assert magic==b'glTF' and version==2 and size==len(b) and t==b'JSON'
    js=json.loads(b[20:20+jlen]);blob=b[jlen+28:]
    assert len(js['meshes'])==len(js['materials'])==len(js['textures'])==len(js['images'])==len(js['nodes'])==1
    assert js['meshes'][0]['name']=='hard' and js['materials'][0]['name']=='set' and 'KHR_materials_unlit' in js['materials'][0]['extensions']
    assert js['nodes']==[dict(name='hard',mesh=0)] and 'animations' not in js
    prim,=js['meshes'][0]['primitives']
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    def raw(i):
        bv=js['bufferViews'][i]
        return blob[bv['byteOffset']:bv['byteOffset']+bv['byteLength']]
    def channel(n):
        a=js['accessors'][prim['attributes'][n] if n else prim['indices']]
        return np.frombuffer(raw(a['bufferView']),'<f4' if n else '<u2').reshape((-1,2 if n=='TEXCOORD_0' else 3))
    jpeg=raw(js['images'][0]['bufferView']);assert jpeg==Path('tmp/set.jpg').read_bytes()
    im=Image.open(io.BytesIO(jpeg));assert im.size==(1024,1024) and im.format=='JPEG'
    v=channel('POSITION')[:,[0,2,1]]*V(1,-1,1)
    uv=channel('TEXCOORD_0');norm=channel('NORMAL')
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.001)
    assert uv.min()>0 and uv.max()<1
    if lod:assert uv.min(0)[0]>.55 and uv.min(0)[1]>.785
    i=channel(None)
    p,s,inv=np.unique(v,axis=0,return_index=True,return_inverse=True)
    f=inv[i]
    area=lambda a:np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)/2
    sa=area(v[i]);ta=area(np.pad(1024*uv[i],((0,0),(0,0),(0,1))))
    assert np.min(sa)>1e-7 and np.min(ta)>0
    if not lod:assert np.min(ta/sa)>10000
    edges=Counter((a,b) for loop in f for a,b in cycle(loop))
    assert max(edges.values())==1
    groups=[]
    for a,b in edges:
        g={a,b}
        for h in groups[:]:
            if g & h:g|=h;groups.remove(h)
        groups.append(g)
    if lod:
        assert len(groups)==1 and not intersect(p,f)
        assert all((b,a) in edges for a,b in edges)
    result=json.load(open('tmp/'+file+'.json'))
    assert result['triangles']==len(f) and result['shells']==len(groups)
    print(file,len(f),len(groups),'median px/m',int(np.median(np.sqrt(ta/sa))),'area over 100',round(sa[ta>=sa*10000].sum()/sa.sum(),3))
    return p,f,result
def footprint(mesh,angle):
    v,t,_=mesh
    xy=v@V([[cos(angle),0],[sin(angle),0],[0,-1]])
    coords=np.rint(xy*60+265).astype(int).tolist()
    mask=Image.new('1',(530,530));draw=ImageDraw.Draw(mask)
    for i in t:draw.polygon([tuple(coords[j]) for j in i],1)
    return np.asarray(mask)
def run():
    notes=['# Weighing Gate · II','', 'Each file embeds the same 1024 × 1024 JPEG. Shells are counted after welding coincident positions across UV and normal splits.','',
           '| Model | Near triangles | Shells | Far triangles | Shells | Overlap |','| --- | ---: | ---: | ---: | ---: | ---: |']
    for name,limits in zip(names,budgets):
        near,far=[read(name+('-far' if j else ''),j) for j in [0,1]]
        (v,t,r),(u,q,s)=near,far
        assert len(t)<=limits[0] and len(q)<=limits[1]
        notes+=['| %s | %d | %d | %d | %d |'%(name,len(t),r['shells'],len(q),s['shells'])]
        test=[]
        for a in around(16)[:8]:
            n,f=footprint(near,a),footprint(far,a)
            test.append(round(100*(n&f).sum()/(n|f).sum()))
        notes[-1]+=' %d–%d%% |' % (min(test),max(test))
        print('8-view projected IoU %',test)
    notes+=['','Overlap measures silhouette intersection over union at eight horizontal angles, including the buried roots. Only the freight clears 90% throughout. The hanging ropes merge at distance, the hoist loses its knee brace, and the gallery rail fills in. The small balance loses its pans and papers.','',
    'The two scale bases extend 30 cm below grade. Gallery ends stay open for adjoining bays. Some separate timbers and cords extend into their seats at the joints. The wall, mist and ground shadows appear only on the sheet.','',
    'Rebuild with `node blender.mjs make.py -- all`.']
    Path('out/notes.md').write_text('\n'.join(notes)+'\n')
if __name__=='__main__':run()
