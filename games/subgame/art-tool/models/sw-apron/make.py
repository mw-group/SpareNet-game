"""python3 make.py builds the atlas, calls the Blender queue, renders and verifies.
The turnaround PNG is a source material. No downloaded or external resources.
"""
import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
try:
    import bpy
except ImportError:
    import subprocess
    from paint import bake
    from verify import verify
    bake()
    Path('tmp/moves.npz').unlink(missing_ok=True)
    subprocess.run(['node','blender.mjs','make.py','--','fit','test','proof'],check=True)
    subprocess.run([sys.executable,'show.py','test','sheet'],check=True)
    for view in ['side','compare']:
        subprocess.run([sys.executable,'look.py',view],check=True)
    verify()
    sys.exit()
from atlas import *
from skin import *
from copy import deepcopy
def save(M,jpeg):
    index={i:j for j,i in enumerate(i for i,n in enumerate(hero.nodes)if 'mesh' not in n)}
    nodes=[deepcopy(hero.nodes[i])for i in index]
    for n in nodes:
        if 'children' in n:n['children']=[index[i] for i in n['children'] if i in index]
    root=next(i for i,n in enumerate(nodes)if n['name']=='sw-human')
    skin=deepcopy(hero.skin)
    skin['joints']=[index[i] for i in skin['joints']]
    g=dict(asset=dict(generator='Blender 5.1 / Weighing Hall',version='2.0'),scene=0,scenes=[dict(nodes=[root])],nodes=nodes,skins=[skin],accessors=[],bufferViews=[],meshes=[],textures=[dict(source=0)],materials=deepcopy(hero.g['materials']),extensionsUsed=['KHR_materials_unlit'])
    g['materials'][0]['name']='Oxhide'
    buf=bytearray()
    def add(data):
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data);buf.extend(bytes((-len(data))%4))
        return len(g['bufferViews'])-1
    def attr(a,k=None,bounds=False):
        a=np.ascontiguousarray(a)
        d=dict(bufferView=add(a.tobytes()),componentType={'f':5126,'H':5123,'B':5121}[a.dtype.char],count=len(a),type=k or 'VEC'+str(a.shape[1]))
        if bounds:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(d);return len(g['accessors'])-1
    skin['inverseBindMatrices']=attr(hero.fetch(hero.skin['inverseBindMatrices']),'MAT4')
    g['images']=[dict(mimeType='image/jpeg',bufferView=add(jpeg),name='Gall ink')]
    for m in M:
        nodes[root]['children'].append(len(nodes));nodes.append(dict(name=m.name,mesh=len(g['meshes']),skin=0))
        me=m.obj.data
        verts=np.array([v.co[:]for v in me.vertices]);N=np.array([v.normal[:]for v in me.vertices])
        F=np.array([p.vertices[:]for p in me.polygons]);uv=np.array([v.uv[:]for v in me.uv_layers[0].data])
        uv[:,1]=1-uv[:,1]
        uniq,idx=np.unique(np.column_stack([F.ravel(),uv]),axis=0,return_inverse=True)
        i=uniq[:,0].astype(int)
        w=m.w[i];joints=np.argsort(-w,axis=1)[:,:4]
        W=np.take_along_axis(w,joints,axis=1)
        assert np.allclose(W.sum(1),1.) and np.allclose(np.linalg.norm(N,axis=1),1.,atol=.00001)
        a=dict(POSITION=attr((verts[i]@G.T).astype('f'),bounds=True),NORMAL=attr((N[i]@G.T).astype('f')),TEXCOORD_0=attr(uniq[:,1:].astype('f')),JOINTS_0=attr(joints.astype('B')),WEIGHTS_0=attr(W.astype('f')))
        g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=a,indices=attr(idx.ravel().astype('H'),'SCALAR'),material=0)]))
    g['buffers']=[dict(byteLength=len(buf))]
    J=json.dumps(g,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
    Path('out/sw-apron.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,len(J)+len(buf)+28,len(J),0x4e4f534a)+J+struct.pack('<II',len(buf),0x004e4942)+buf)
    r=File('out/sw-apron.glb')
    assert np.array_equal(r.ibm,hero.ibm)and r.joints==allbones
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M=build();pack(M)
    names,t,D=motions()
    P=[None]*4;R=[None]*4
    original=M[1].w.copy()
    for j,m in enumerate(M):
        if j==3 and 'draft' not in sys.argv:continue
        if j==1 and 'refit' in sys.argv:continue
        P[j],R[j]=constrain(m,D)
    if 'draft' not in sys.argv:
        b=M[1];pattern=b.p.copy()
        if 'refit' in sys.argv:
            opt=np.load('tmp/optimized.npz')
            assert np.allclose(opt['base'],M[1].p)
            M[1].p[:]=opt['p'];M[1].w[:]=opt['w']
        else:
            from tailor_fit import refine
            refine(M,P,D,names)
        # Fit the split boards separately from the upper shirt. Maintain
        # the original width and armhole while easing out the crease.
        from ease import drape
        low=b.p[:,2]<1056
        b.w[low]=original[low]
        drape(b,M[3])
        P[3],R[3]=constrain(M[3],D)
        constrain(b,D)
        # Keep the inside of the sleeve true to the old forearm opening.
        # Ease the last two rings back out over the turned-under welt.
        for i in np.unique(b.f[np.char.startswith(b.tags.astype('U'),'sleeve')]):
            p=pattern[i]
            s=1 if p[0]>0 else -1
            x,y,z=p-home['arm'+('L' if s>0 else 'R')]
            d=s*x*.766044-z*.642788
            u=s*x*.642788+z*.766044
            alpha=.22*np.clip((d-158)/36,0,1)+.78*np.clip((d-220)/18,0,1)
            b.p[i]+=alpha*np.clip((8-u)/32,0,1)*(p-b.p[i])
        b.p[(abs(pattern[:,0])<.5)&(pattern[:,2]>1510)&(pattern[:,1]>0),1]+=1.75

        from adjust import shoulders
        shoulders(b)
        constrain(b,D)
        from adjust import finish
        finish(b)
        P[1],R[1]=constrain(b,D)
        # Taper the inside of the cuff between the wrist and the knuckles.
        a=M[2]
        for i in np.unique(a.f[np.char.startswith(a.tags.astype('U'),'cuff')]):
            p=a.p[i];s=1 if p[0]>0 else -1
            x,y,z=p-home['arm'+('L' if s>0 else 'R')]
            d=s*x*.766044-z*.642788
            u=s*x*.642788+z*.766044
            bias=np.clip((d-452)/104,0,1)*np.clip((8-u)/51,0,1)
            p+=bias*np.array([s*5.4,-.1*y,6.44])
        # Cut away the left palm where it sweeps over the flask. Leave
        # the outside, hand socket, fingers and weapon grip unchanged.
        rings=np.unique(a.f[a.tags=='cuffL']).reshape(-1,12)[-5:]
        a.p[rings]+=np.outer([.10,.27,.48,.85,1],[1,.33,0,0,0,0,0,0,0,0,.33,1])[:,:,None]*np.array([13,-4.3,14])
        P[2],R[2]=constrain(a,D)
    for m in M:
        me=bpy.data.meshes.new(m.name)
        me.from_pydata((m.p*.001).tolist(),[],m.f.tolist())
        me.update();assert not me.validate(verbose=True)
        layer=me.uv_layers.new(name='Hide')
        for v,(u,y) in zip(layer.data,m.tex.reshape(-1,2)/768):v.uv=(u,1-y)
        ob=bpy.data.objects.new(m.name,me);m.obj=ob
        bpy.context.collection.objects.link(ob)
        for j,b in enumerate(allbones):
            group=ob.vertex_groups.new(name=b)
            for i in np.flatnonzero(m.w[:,j]):group.add([int(i)],float(m.w[i,j]),'REPLACE')
        for p in me.polygons:p.use_smooth=True
    if 'draft' not in sys.argv:
        from audit import test
        test(M,P,R,names,t,D)
    if Path('tmp/ink.jpg').exists():
        save(M,Path('tmp/ink.jpg').read_bytes())
        if 'proof' in sys.argv:
            from proof import reimport
            reimport()
    else:raise FileNotFoundError('Bake the atlas first with python3 paint.py')
if 'proofonly' in sys.argv:
    from proof import reimport
    reimport()
elif __name__=='__main__':main()
