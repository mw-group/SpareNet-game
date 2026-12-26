"""Rebuild with node blender.mjs make.py . Pass 'quick' for just a GLB or 'test' to check collisions too."""
import sys,os,subprocess
sys.path.insert(0,os.path.abspath('.'))
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from dance import *
from copy import deepcopy
from collections import defaultdict
mode=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'proof' in mode:
    from proof import proof
    proof()
    sys.exit(0)
final=not ('quick' in mode or 'test' in mode)
def helper(*args):
    subprocess.run(['/opt/homebrew/bin/python3',*args],check=True)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
if final or not os.path.isfile('tmp/atlas.jpg'):helper('atlas.py')
from model import build,mesh
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
# Use the accepted triangulation, UVs and weights after checking the source topology.
m=mesh(build(),'body')
assert len(m.data.vertices)*2-4==len(ref.mesh[0]['F'])
bpy.data.objects.remove(m,do_unlink=True)
import types
sys.modules['sample']=sys.modules['dance']
sys.modules['inspectglb']=types.ModuleType('inspectglb')
sys.modules['inspectglb'].read=read
from publish import pack
for n,p,a,b in [('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),('skirtF','hips',(0,.11,.98),(0,.13,.55)),('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
    bone(n,p,v(*a),v(*b))
out='out/sw-moves-pendulum.glb'
g=deepcopy(ref.g);buf=bytearray()
g.update(animations=[],bufferViews=[],accessors=[],extensionsUsed=['KHR_materials_unlit'])
g['materials'][0]['extensions']={'KHR_materials_unlit':{}}
def view(data):
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
    buf.extend(data)
    return len(g['bufferViews'])-1
def access(a,kind=None,bounds=False):
    a=np.ascontiguousarray(a)
    if kind==None:kind='VEC'+str(a.shape[1])
    b=dict(bufferView=view(a.tobytes()),type=kind,count=len(a),componentType={'f':5126,'H':5123,'B':5121}[a.dtype.char])
    if bounds:
        b.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
    g['accessors'].append(b)
    return len(g['accessors'])-1
assert view(open('tmp/atlas.jpg','rb').read())==0
for i in range(7):
    a=ref.g['accessors'][i]
    assert access(ref.arr(i),a['type'],'min' in a)==i
bodyfile=Asset('refs/sw-body.glb')
for attr in bodyfile.mesh[0]:
    if attr not in ('W','JOINTS_0'):assert np.array_equal(ref.mesh[0][attr],bodyfile.mesh[0][attr])
pend=Asset('refs/sw-pendulum.glb')
w=pend.mesh[0]
M=np.linalg.inv(ref.bind['gripR'])
P=w['POSITION']@M[:3,:3].T+M[:3,3]
N=w['NORMAL']@M[:3,:3].T
J=np.zeros((len(P),4),'B');J[:,0]=ref.names.index('gripR')
W=np.zeros((len(P),4),'f');W[:,0]=1.
for arr,kind in [(P.astype('f'),None),(N.astype('f'),None),(np.load('tmp/weapon_uv.npy').astype('f'),None),(J,None),(W,None),(w['F'].ravel().astype('H'),'SCALAR')]:
    access(arr,kind,arr is not J and len(g['accessors'])==7)
g['meshes'][1]['name']=g['nodes'][29]['name']='sw-pendulum'
g['nodes'][29].pop('extras',None)
g['asset']['generator']='Blender 5.1 / Pendulum'
def Q(R):return Matrix(R).to_quaternion().normalized()
def R(q):return np.array(q.to_matrix())
def smoothrot(a,b,k):return R(Q(a).slerp(Q(b),k))
def cloth(f,n,t):
    # Lag is different at each link. Use delayed translation, twist and velocity
    # with a gravity bias, then add clearance for the leading thigh.
    for k,delay in [('cape1',.073),('cape2',.127),('skirtF',.081),('skirtB',.094)]:
        now=curve(t,bodykeys(n))
        past=curve(t-delay,bodykeys(n))
        prior=curve(t-delay-.077,bodykeys(n))
        cape=k.startswith('cape'); front=k=='skirtF'
        i=6 if cape else 3
        turn=mix(now[i],past[i],.48 if k!='cape2' else .77)
        ang=(past[i]-prior[i])
        speed=past[1]-prior[1]+travel(n,t-delay)-travel(n,t-delay-.077)
        drag=np.clip(speed,-.18,.23)*52
        bank=-(past[0]-prior[0])*95+ang*.22
        if cape:
            flop=21+.84*now[7]+.12*past[7]+.15*abs(now[8])+drag
            if k=='cape2':flop=24+.46*past[7]+drag*1.15+.24*abs(ang)
            b=bank+now[8]*.65
        elif front:
            a=max(f.rot('hips')[:,1]@(f.pos('shin'+s)-f.pos('leg'+s)) for s in sides)
            flop=-max(31+max(0,-drag),30+151*max(a,0)+.24*abs(ang))
            b=bank*.19-3
        else:
            flop=23+drag+.24*abs(ang)+.42*now[4]
            b=bank*.52
        f.attached(k,yaw(turn)@pitch(min(81,flop))@lean(b))
def sample(n,t):
    f=controls(n,t)
    cloth(f,n,t)
    T=clips[n]
    if n in ('light1','heavy'):blend=1-ease(t,0,.075)
    else:blend=0
    blend=max(blend,ease(t,T-.078,T))
    if blend:
        for k in bones:
            f.d[k]=mix(f.pos(k),stand.pos(k),blend),smoothrot(f.rot(k),stand.rot(k),blend)
    return f
def times(n):
    T=clips[n]
    ts=np.r_[np.arange(0,T,1/60),[0,T],windows[n],steps.get(n,[])[:2],[k[0] for k in bodykeys(n)]]
    if n in steps:
        a,b,_=steps[n]
        ts=np.r_[ts,np.arange(a,b+1e-8,1/120)]
    if n.startswith('light'):ts=np.r_[ts,.195,.2,.24,.28,.374,.448,.54,.667,.95,.98,1.01]
    if n=='heavy':ts=np.r_[ts,.34,.379,.5,.552,.668,.75,.874,1.01,1.261,np.arange(.5,.81,1/120)]
    if n=='run-hit':ts=np.r_[ts,.052,.133,.35,.429,.51,.828]
    if n=='roll-hit':ts=np.r_[ts,.045,.201,.33,.4,.546,.86]
    if n=='fall-hit':ts=np.r_[ts,.05,.70,.774,.992,np.arange(0,.17,1/120)]
    return np.unique(np.round(ts,7))
def bake():
    std=ref.local('maul-ready',0)
    last={}
    for n in clips:
        ts=times(n)
        anim=dict(name='pendulum-'+n,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(ts.astype('f'),'SCALAR',True)
        def channel(i,path,arr):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
            anim['samplers'].append(dict(input=source,output=access(arr.astype('f')),interpolation='LINEAR'))
        frames=[sample(n,t) for t in ts]
        for k in ref.names:
            i=ref.ids[k];p=bones[k][0]
            nd=ref.nodes[i];base=nd.get('rotation',[0,0,0,1])
            rots=[];locs=[]
            static=k.startswith(('grip','fingers','belt','back','root'))
            for t,f in zip(ts,frames):
                ready=t==clips[n] or t==0 and n in ('light1','heavy')
                if ready or static:q=np.array(std.get((i,'rotation'),base))
                else:
                    qloc=Q(ref.R[k].T@C@f.rot(p).T@f.rot(k)@C@ref.R[k])
                    q=(Quaternion([base[3],*base[:3]])@qloc).normalized()
                    q=np.array([q.x,q.y,q.z,q.w])
                if rots and q@rots[-1]<0:q=-q
                rots.append(q)
                if k=='hips':locs.append(std[i,'translation'] if ready else ref.R['root'].T@C@f.pos('hips'))
            for path,vals in [('rotation',rots),('translation',locs)]:
                if not vals:continue
                a=np.array(vals)
                if n in ('light2','light3'):
                    val=last[i,path]
                    if path=='rotation' and val@a[0]<0:a=-a
                    a[0]=val
                if n.startswith('light'):last[i,path]=a[np.where(ts==.98)[0][0]].copy()
                channel(i,path,a)
        print(anim['name'],len(ts),'samples')
    pack(g,buf,out)
bake()
if 'quick' not in mode:
    import audit
    audit.run(Asset(out),final)
if final:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=48
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(out),bone_heuristic='BLENDER')
    arm=next(ob for ob in bpy.context.scene.objects if ob.type=='ARMATURE')
    assert len(bpy.data.actions)==7 and len(arm.data.bones)==32
    print('Read back',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/pendulum.blend'))
    helper('sheet.py')
