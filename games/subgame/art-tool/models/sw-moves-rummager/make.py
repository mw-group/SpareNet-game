"""node blender.mjs make.py builds the complete delivery.
Optional flags after -- are study, proof, detail, large, check, metrics, verify, warn,
sheet, rear, review, audit, trial, reuse, final. Add clip names to bake only
that diagnostic subset to tmp/trial.glb.
"""
import os,sys,bpy
path=os.path.dirname(os.path.realpath(__file__))
os.chdir(path)
sys.path[:0]=[path,os.path.join(path,'refs')]
sys.dont_write_bytecode=True
from motion import *
from publish import read_glb,write_glb
from verify import Player,B,matrix
from mathutils import Matrix,Quaternion
from types import SimpleNamespace
ref='refs/sw-rummager.glb'
out='out/sw-moves-rummager.glb'
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30

class Film:
    pose=Player.pose
    def __init__(self,file):
        self.g,self.raw=g,b=read_glb(file)
        self.nodes=g['nodes']
        self.ids={n['name']:j for j,n in enumerate(self.nodes)}
        self.skin=g['skins'][0]
        def get(i):
            a=g['accessors'][i];buf=g['bufferViews'][a['bufferView']]
            return np.frombuffer(b,{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],count=buf['byteLength']//{5126:4,5123:2,5121:1}[a['componentType']],offset=buf.get('byteOffset',0)).reshape(a['count'],-1).astype(float)
        self.inv=get(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.anim={}
        for a in g['animations']:
            tracks={}
            for c in a['channels']:
                s=a['samplers'][c['sampler']]
                assert s['interpolation']=='LINEAR'
                tracks[c['target']['node'],c['target']['path']]=get(s['output'])
            self.anim[a['name']]=get(s['input']).ravel()*30,tracks
        self.mesh={}
        for m in g['meshes']:
            p=m['primitives'][0]
            pts,uv,j,w=[get(p['attributes'][k]) for k in ('POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
            f=get(p['indices']).astype(int).reshape(-1,3)
            self.mesh[m['name']]=Shape(m['name'],pts@B,f,(uv[f]*[1,-1]+[0,1])*512,j.astype(int),w,self)
        img=g['bufferViews'][g['images'][0]['bufferView']]
        i=img['byteOffset']
        self.img=b[i:i+img['byteLength']]
    def texture(self):
        with open('tmp/proof.jpg','wb') as f:f.write(self.img)
        return bpy.data.images.load(os.path.abspath('tmp/proof.jpg'))
class Shape:
    def __init__(self,name,p,f,uv,j,w,film):
        self.name=name;self.p=p;self.f=f;self.uv=uv
        self.w=[];self.bind={}
        labels=np.array([film.nodes[i]['name'] for i in film.skin['joints']])
        for label in np.unique(labels[j]):
            weight=((labels[j]==label)*w).sum(1)
            mask=np.flatnonzero(weight>0)
            if len(mask):
                self.bind[label]=mask,weight[mask,None],p[mask]-bones[label][1]
        for jj,ww in zip(j,w):self.w.append({labels[k]:a for k,a in zip(jj,ww) if a>0})
    def skin(self,pose):
        p=np.zeros_like(self.p)
        for k,(ids,w,dp) in self.bind.items():
            p[ids]+=w*(dp@pose.R[k].T+pose.H[k])
        return p
Pose.skin=lambda f,m:m.skin(f)
source=Film(ref)
skins=[source.mesh[k] for k in ('body','bundle','rags','lead')]
home=source.pose('idle',0)
def study():
    import plate
    for k in bones:
        print(k,home.H[k].round(5),np.degrees(Matrix(home.R[k]).to_euler()).round(2))
    print('tie',skins[1].p[(skins[1].p[:,1]>.51)&(skins[1].p[:,2]<.78)].round(3))
    plate.study(skins,source.texture())
if 'study' in sys.argv:study()

import choreo as ch
from choreo import duration
ch.setup(home,skins)
def bake(names):
    g,data=read_glb(ref)
    cut=min(s['input'] for a in g['animations'] for s in a['samplers'])
    n=g['accessors'][cut]['bufferView']
    raw=data[:g['bufferViews'][n]['byteOffset']]
    g['animations']=[];g['bufferViews']=g['bufferViews'][:n];g['accessors']=g['accessors'][:cut]
    def accessor(data,kind):
        a=np.asarray(data,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=a.nbytes))
        raw.extend(a.tobytes())
        info=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':info.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(info)
        return len(g['accessors'])-1
    rest={source.nodes[node]['name']: B.T@inv[:3,:3].T for node,inv in zip(source.skin['joints'],source.inv)}
    for name in names:
        T=duration[name]
        t=np.arange(0,T+.01,.125 if name=='run' else .5)
        extra={'throw':np.r_[np.arange(9,11.6,.05),np.arange(11.6,16.5,.2),np.arange(16.5,24,.05)],'swing':np.arange(15.5,29,.125),'run':[.025,14.975,2.5,6.52,10,14.02],'hurt':np.arange(0,12,.25)}
        t=np.unique(np.r_[t,extra.get(name,[])].round(5))
        poses=[ch.act(name,x) for x in t]
        axis=accessor(t/30,'SCALAR')
        a=dict(name=name,channels=[],samplers=[]);g['animations'].append(a)
        def channel(k,target,values):
            if name=='run' and k!='root':
                values[-1]=values[0]
                d=(values[1]-values[-2])*.5
                values[1]=values[0]+d;values[-2]=values[0]-d
                if target=='rotation':
                    for j in [1,-2]:values[j]/=norm(values[j])
            a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=source.ids[k],path=target)))
            a['samplers'].append(dict(input=axis,output=accessor(values,'VEC4' if target=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for key,(parent,base,tail) in bones.items():
            vals=[];positions=[];idx=source.ids[key]
            for p in poses:
                if p is home or key=='root':q=source.anim['idle'][1][idx,'rotation'][0]
                else:
                    R=rest[parent].T@p.R[parent].T@p.R[key]@rest[key]
                    w,x,y,z=Matrix(R).to_quaternion().normalized()
                    q=v(x,y,z,w)
                if vals and vals[-1]@q<0:q=-q
                vals.append(q)
                if key in ('hips','bundle1'):
                    if p is home:h=source.anim['idle'][1][idx,'translation'][0]
                    else:h=rest[parent].T@p.R[parent].T@(p.H[key]-p.H[parent])
                    positions.append(h)
            channel(key,'rotation',vals)
            if positions:channel(key,'translation',positions)
        print('baked',name,len(t),'frames')
    write_glb(g,raw,out)

def inspect(film):
    for name,(tt,tracks) in film.anim.items():
        log=[];rotlog=[]
        for t in np.arange(0,duration[name]+.001,.5):
            f=film.pose(name,t)
            b=f.skin(skins[0]);pack=f.skin(skins[1])
            zmin=b[:,2].min()
            if zmin<-.002:
                j=b[:,2].argmin()
                log.append((float(t),max(skins[0].w[j],key=skins[0].w[j].get),round(1000*zmin)))
            if pack[:,2].min()<-.002:log.append((float(t),'load',round(pack[:,2].min()*1000)))
            if name=='run' and t%1==0:
                goal=ch.knot(f)
                print(t,'knot',goal.round(2),'contact',round(1000*norm(goal-(f.H['handR']+f.R['handR']@v(.016,-.044,-.18)))))
            if name=='throw' and t>=16 and t<=21:
                print(t,'throw', (f.H['handL']+f.R['handL']@v(-.016,-.044,-.18)).round(3),f.H['head'].round(3))
        for (idx,path),vs in tracks.items():
            if path!='rotation':continue
            speed=np.degrees(np.arccos(np.clip(np.abs((vs[:-1]*vs[1:]).sum(1)),0,1)))*2/np.diff(tt)
            j=speed.argmax()
            rotlog.append((round(speed[j],1).item(),film.nodes[idx]['name'],round(float(tt[j]),2)))
        print(name,'floor',log[:36],len(log),'rotations',sorted(rotlog,reverse=True)[:7])
def proof(film,names,n):
    import plate
    W,H=1896,178*len(names)*3
    board=plate.Board(skins,film.texture(),W,H)
    for i,name in enumerate(names):
        for r,(yaw,pitch) in enumerate([(0,0),(-90,0),(180 if name=="throw" else 0,31)]):
            top=178*(3*i+r)
            board.block(0,top,W,178,[(209,201,189),(175,169,161),(229,225,211)][r])
            for j,t in enumerate(np.linspace(0,duration[name],12,endpoint=name!='run')):
                parts=(0,2) if name=='scatter' and t<78 else (0,1)
                board.figure(j*158+79,top+89,136,yaw,pitch,film.pose(name,t),parts,box=((117,126) if name=="swing" else (135,149)) if r==2 else (153,170),distance=3.96 if r==2 else None)
    board.render('tmp/proof%d.png'%n)
    for ob in list(board.scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
if 'study' not in sys.argv:
    names=[k for k in duration if k in sys.argv] or list(duration)
    subset=len(names)!=len(duration)
    if 'trial' in sys.argv or (subset and 'reuse' not in sys.argv):out='tmp/trial.glb'
    if 'reuse' not in sys.argv:bake(names)
    film=Film(out)
    if "audit" in sys.argv:
        import throw_proof
        print(throw_proof.passage(film))
    if "review" in sys.argv:
        import throw_proof
        throw_proof.review(film,skins)
    final=not subset and ('final' in sys.argv or not any(k in sys.argv for k in ('proof','metrics','detail','warn','check','sheet','large','reuse','verify','trial','review','rear','audit')))
    if 'detail' in sys.argv:inspect(film)
    if final or 'proof' in sys.argv:
        for i in range(0,len(names),2):proof(film,names[i:i+2],i//2)
    if final or 'check' in sys.argv or 'verify' in sys.argv:
        import checks
        results=checks.check(film,'detail' in sys.argv)
    if final or 'metrics' in sys.argv or 'verify' in sys.argv:
        import checks
        metric=checks.tests(film)
    import layout
    if 'rear' in sys.argv:layout.rear_preview(film,skins)
    if final or 'warn' in sys.argv:layout.warn(film,skins)
    if final or 'sheet' in sys.argv:layout.sheet(film,skins)
    if 'large' in sys.argv:layout.detail(film,skins)
    if final or 'verify' in sys.argv:
        immutable=checks.validate(source,film)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(out))
        print('reimport',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
        assert len(bpy.data.actions)==10
        images=[tuple(i.size) for i in bpy.data.images if i.type=='IMAGE']
        print('reimport images',images)
        checks.report(film,results,metric,immutable,images[0])
