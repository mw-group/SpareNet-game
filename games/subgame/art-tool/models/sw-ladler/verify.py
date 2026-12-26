"""Read final GLB with no Blender dependencies. Check skin and subframe motion
using the actual accessor data, including inverse binds, not the authoring rig."""
import struct,json,io
from pathlib import Path
from acting import *
from proof import Image,hits,turn

def matrix(xyzw,t,s):
    x,y,z,w=unit(np.array(xyzw,float))
    M=np.eye(4)
    M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                       [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                       [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*s
    M[:3,3]=t
    return M
class Read:
 def __init__(self,path):
    data=Path(path).read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    g=self.g=json.loads(data[20:20+n])
    self.raw=data[28+n:]
    self.parents={j:i for i,node in enumerate(g['nodes']) for j in node.get('children',[])}
    self.joints=g['skins'][0]['joints'];self.names=[g['nodes'][j]['name'] for j in self.joints]
    self.bind=self.access(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    self.anim={}
    for a in g['animations']:
        chan={}
        for ch in a['channels']:
            desc=a['samplers'][ch['sampler']]
            assert desc['interpolation']=='LINEAR'
            target=ch['target']
            chan[target['node'],target['path']]=self.access(desc['output'])
        assert all((i,'rotation') in chan for i in self.joints)
        self.anim[a['name']]=self.access(desc['input']).ravel()*30,chan
    self.meshes=[]
    for mesh in g['meshes']:
        prim,=mesh['primitives']
        attr=prim['attributes']
        assert len(attr)==5 and 'NORMAL' in attr
        p,j,w,uv,n=[self.access(attr[k]) for k in ['POSITION','JOINTS_0','WEIGHTS_0','TEXCOORD_0','NORMAL']]
        t=self.access(prim['indices']).reshape(-1,3)
        assert np.max(abs(w.sum(1)-1))<1.e-6
        assert abs(np.linalg.norm(n,axis=1)-1).max()<.001
        self.meshes.append((p,t,j,w,uv))
        print(mesh['name'],len(t),'triangles',len(p),'GPU vertices',np.count_nonzero(w,axis=1).max(),'max weights')
    image,=g['images']
    tex=Image.open(io.BytesIO(self.view(image['bufferView'])))
    val=np.array(tex.convert('RGB'))
    assert tex.size==(1024,1024) and tex.format=='JPEG'
    print('image',tex.size,tex.format,'chroma',np.ptp(val,axis=2).max())
    self.tex=val[:,:,0].astype(float)
 def view(self,i):
    b=self.g['bufferViews'][i];a=b.get('byteOffset',0)
    return self.raw[a:a+b['byteLength']]
 def access(self,i):
    a=self.g['accessors'][i];d={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
    r=np.frombuffer(self.view(a['bufferView']),d,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    return r.astype(float if d=='<f4' else int)
 def pose(self,name='',frame=0.):
    local={}
    if name:
        times,ch=self.anim[name]
        i=max(0,min(len(times)-2,times.searchsorted(frame)-1))
        a=sat((frame-times[i])/(times[i+1]-times[i]))
        for k,seq in ch.items():
            l,r=seq[i:i+2]
            if k[1]=='rotation':
                t=np.clip(l@r,-1.,1.)
                assert t>=-.0001
                if t<.99999:
                    phi=np.arccos(t)
                    local[k]=(sin((1-a)*phi)*l+sin(a*phi)*r)/sin(phi)
                    continue
            local[k]=mix(l,r,a)
    world={}
    def eval_node(i):
        if i not in world:
            node=self.g['nodes'][i]
            m=matrix(*(local.get((i,k),node.get(k,default)) for k,default in [('rotation',[0,0,0,1]),('translation',[0]*3),('scale',[1]*3)]))
            world[i]=eval_node(self.parents[i])@m if i in self.parents else m
        return world[i]
    return np.stack([eval_node(i) for i in self.joints])@self.bind
 def deform(self,pose,i):
    p,t,j,w,uv=self.meshes[i]
    return np.einsum('nij,nj->ni',np.einsum('nk,nkij->nij',w,pose[j]),np.column_stack([p,np.ones(len(p))]))[:,[0,2,1]]
def verify():
    gl=Read('out/sw-ladler.glb')
    g=gl.g
    print('skin',g['skins'][0]['name'],gl.names)
    assert len(g['meshes'])==2 and len(g['skins'])==1 and not g.get('cameras') and not g.get('lights')
    assert set(gl.names)==set(bones) and set(gl.anim)==set(clips)
    print('rest error',np.max(abs(gl.pose()-np.eye(4))))
    assert np.max(abs(gl.pose()-np.eye(4)))<.00005
    p,t,j,w,uv=gl.meshes[0]
    m=body()
    # Map the exporter's UV-split vertices back to the original indexed mesh.
    remap=np.linalg.norm(p[:,None,[0,2,1]]-m.P[None,:,:],axis=2).argmin(0)
    assert np.max(np.abs(p[remap][:,[0,2,1]]-m.P))<1.e-6
    cups=gl.meshes[1][0]
    centre=cups[:,1].min()
    disc=np.where(cups[:,1]<centre+.002)[0]
    for name,(ts,ch) in gl.anim.items():
        assert abs(ts[-1]-clips[name])<1e-5
        cycles=max(np.max(abs(a[0]-a[-1])) for a in ch.values())
        assert cycles<1e-5
        maxerr=slip=angle=liquid=root=0.
        mins=99;collisions=[]
        for f in np.arange(0,clips[name]+.01,.25):
            pose=gl.pose(name,f)
            P=gl.deform(pose,0)[remap];Q=gl.deform(pose,1)
            target=load_pose(name,f)
            root=max(root,np.max(abs(pose[gl.names.index('root')]-np.eye(4))))
            mins=min(mins,P[:,2].min())
            if f%1==0:
                err=np.max(np.linalg.norm(P-posed(m,target),axis=-1))
                maxerr=max(maxerr,err)
            if f%1==.25 or f%1==.75:
                i,j=hits(m,P)
                if len(i):collisions.append((f,len(i)))
            if target.fill:
                liquid=max(liquid,np.ptp(Q[disc,2]))
            else:assert np.ptp(Q,axis=0).max()<.0001
            for k in sides:
                if target.plant[k]:
                    ids=m.loops['leg'+k][11]
                    slip=max(slip,np.linalg.norm(P[ids]-(m.P[ids]+target.p('foot'+k)-joint(k,'foot')),axis=-1).max())
        print(name,ts[-1],'frames','root delta',root,'cycle delta',cycles,'IK deviation mm',round(maxerr*1000,4),'contact slip mm',round(slip*1000,4),'disc height spread mm',round(liquid*1000,4),'low point mm',round(mins*1000,4),'crossings',collisions[:10])
        assert root<.0001 and slip<.015 and maxerr<.0005 and liquid<.0005
    pose=gl.pose('hollow',15)
    turn(gl.deform(pose,0),t[:,::-1],uv[t[:,::-1]]*1024,gl.tex,'tmp/exported.png')


def final_checks():
    from pigment import mapping
    gl=Read('out/sw-ladler.glb')
    models=[body(),milk()]
    charts={}
    for m in models:
        uv=mapping(m)
        for key in set(m.labels):
            coords=uv[m.labels==key]
            e=coords[:,:2];edges=np.concatenate([np.roll(coords,n,axis=1)[:,:2] for n in range(3)])
            charts[key]=edges
    # Closest separation uses vertex to closed segments between different charts
    margin=999
    for i,(name,e) in enumerate(charts.items()):
        vertices=np.unique(e[:,0],axis=0)
        for key,edges in charts.items():
            if name==key:continue
            start=edges[:,0]
            u=edges[:,1]-start
            x=vertices[:,None]-start[None,:]
            d=np.linalg.norm(x-u[None,:]*np.clip((x*u).sum(2)/(u*u).sum(1),0,1)[:,:,None],axis=2)
            if d.min()<margin:margin=d.min();pair=(name,key)
    print('smallest UV margin',pair,margin)
    for i,model in enumerate(models):
        p,t,j,w,uv=gl.meshes[i]
        _,remap=np.unique(p,axis=0,return_inverse=True)
        faces=remap[t];edges=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,np.roll(f,1)))
        print('edge usage',Counter(edges.values()))
        a,b,c=p[t].transpose(1,0,2)
        print('volume',np.sum(np.cross(b-a,c-a)*a)/6)
        assert max(edges.values())<=2
        assert i or min(edges.values())==2
    # verify actual disc clearance and contact slip at 240 Hz
    m=models[0];cup=gl.meshes[0];disc=gl.meshes[1]
    ix=np.where((cup[0][cup[1]][:,:,2].min(1)>1.85))[0]
    mask=gl.meshes[1][0][:,1]<.521
    slip={};tilt=[]
    for name in clips:
        worst=clear=lo=0
        for t in np.arange(0,clips[name]+.0001,.125):
            M=gl.pose(name,t);f=load_pose(name,t)
            for k in sides:
                if f.plant[k]:
                    foot='foot'+k
                    pts=m.P[m.loops['leg'+k][11]]
                    ma=M[gl.names.index(foot)]
                    result=(pts[:,[0,2,1]]@ma[:3,:3].T+ma[:3,3])[:,[0,2,1]]
                    worst=max(worst,np.linalg.norm(result-pts-(f.p(foot)-origin(foot)),axis=1).max())
                    lo=min(lo,result[:,2].min())
            if f.fill:
                Q=gl.deform(M,1)
                clear=max(clear,np.ptp(Q[mask,2]))
                rim=gl.deform(M,0)[cup[1][ix]]
                p=np.concatenate([rim.reshape(-1,3),Q])
                class Obj:pass
                tmp=Obj()
                tmp.T=np.vstack([np.arange(3*len(rim)).reshape(-1,3),len(rim)*3+disc[1]])
                tmp.labels=np.array(['wall']*len(rim)+['liquid']*len(disc[1]))
                i,j=hits(tmp,p)
                assert (tmp.labels[i]==tmp.labels[j]).all(),(name,t)
        slip[name]=worst*1000;tilt.append(clear*1000)
        print(name,'maximum planted deviation and floor intrusion (mm)',worst*1000,lo*1000,'max lead height delta (mm)',clear*1000)
    assert margin>=8 and max(slip.values())<15
    Path('out/notes.md').write_text(f'''# The Ladler

2,800 triangles in two separate shells. The closed body includes the handle and bowl (2,760). The removable lead disc has 40. One 1024 × 1024 grayscale JPEG covers both, with 88.4% UV coverage and a minimum gap of {margin:.1f} px.

Four linear loops at 30 fps. Sampling the exported skin at 240 Hz gave maximum planted-foot errors of {slip["shuffle"]:.2f} mm in `shuffle` and {slip["hurries"]:.2f} mm in `hurries`. The flat part of the lead varied by up to {max(tilt):.3f} mm in height across the bowl.

The distance comparisons use orthographic views scaled in the ratio 10 to 3. In close profile the frozen drips look angular, and the fork bends sharply when the empty bowl goes over the shoulder.
''')

if __name__=='__main__':
    verify()
    final_checks()
