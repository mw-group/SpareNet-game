"""Batch unlit exhibits. Evaluate the published hero clips and attach to the glTF socket."""
from inspect_glb import *
import bpy
from mathutils import Matrix
from math import pi
def plate(assets,unlit,obj,render):
    scene=bpy.data.scenes.new('Exhibits')
    W=1600;H=1240+3*852
    def load(g,name):
        Path('tmp/'+name+'.jpg').write_bytes(g.buf(g.j['images'][0]['bufferView']))
        return unlit(name,bpy.data.images.load(str(Path('tmp/'+name+'.jpg').resolve())))
    def drawg(g,mat,skin=None):
        group=[]
        for m in g.j['meshes']:
            if skin and m['name']=='sword':continue
            p=m['primitives'][0];a=p['attributes'];f=g.a(p['indices']).reshape(-1,3)
            v=g.a(a['POSITION']) if not skin else skin(p)
            uv=g.a(a['TEXCOORD_0'])[f.ravel()].copy();uv[:,1]=1-uv[:,1]
            group.append(obj('ref',v,f,uv,mat))
        return group
    hero=GLB('refs/sw-hero.glb');sword=GLB('refs/sw-sword.glb')
    hm=load(hero,'hero');sm=load(sword,'sword')
    profiles={}
    unit=Matrix.Identity(4)
    def asgroup(m,transform=unit):return [(ob,transform) for ob in m]
    blade=asgroup(drawg(sword,sm))
    def hold(group,clip):
        if clip not in profiles:
            joints,skin=hero_pose(hero,*clip) if isinstance(clip,tuple) else hero_pose(hero,clip)
            local=Matrix(joints['gripR'].tolist())
            basis=Matrix.Rotation(pi/2,4,'X')
            profiles[clip]=asgroup(drawg(hero,hm,skin)),basis@local@basis.inverted()
        figure,socket=profiles[clip]
        return figure+asgroup(group,socket)
    def R(a,axis):return Matrix.Rotation(a*pi/180,4,axis)
    def show(group,X,Y,s,angle=0,tilt=0,roll=0,fit=None,bottom=False):
        mats=[];coords=[]
        for ob,local in group:
            a=R(roll,'Y')@R(tilt,'X')@R(angle,'Z')@local
            mats.append(a)
            v=np.empty(len(ob.data.vertices)*3,np.float32)
            ob.data.vertices.foreach_get('co',v)
            coords.append(v.reshape(-1,3)@np.asarray(a)[:3,:3].T+np.asarray(a)[:3,3])
        pts=np.vstack(coords)
        p=pts.min(0);q=pts.max(0)
        if fit:s=min(fit[0]/(q[0]-p[0]),fit[1]/(q[2]-p[2]))
        middle=(p+q)/2
        dx=middle[0];dz=middle[2] if not bottom else p[2]
        for (ob,_),a in zip(group,mats):
            copy=ob.copy();scene.collection.objects.link(copy)
            copy.matrix_world=Matrix.Translation((X-s*dx,0,H-Y-s*dz))@Matrix.Scale(s,4)@a
        return (q-p)*s
    def bg(top,ht,value):
        mat=bpy.data.materials.new('Stock')
        mat.use_nodes=True
        tree=mat.node_tree;e=tree.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value=tuple(((a/255+.055)/1.055)**2.4 if a>10 else a/3294.6 for a in value)+(1.,)
        tree.links.new(e.outputs[0],tree.nodes['Material Output'].inputs[0])
        mesh=bpy.data.meshes.new('Ground')
        mesh.from_pydata([(-1,1600,H-top),(W+1,1600,H-top),(W+1,1600,H-top-ht),(-1,1600,H-top-ht)],[],[[0,1,2,3]])
        mesh.materials.append(mat);plane=bpy.data.objects.new('Paper',mesh);scene.collection.objects.link(plane)
    bg(-1,1241,(172,168,162))
    m=assets
    # plate 1, menu distances
    show(asgroup(m['ladle']),124,693,452,-9,-3)
    show(asgroup(m['ladle'][:1]),317,693,452,158,5)
    show(asgroup(m['prop']),1348,693,494,5,7)
    show(asgroup(m['prop']),1501,693,494,-160,10)
    show(asgroup(m['spike']),839,225,1530,26,0,89)
    show(asgroup(m['spike']),839,330,1530,-147,5,91)
    show(asgroup(m['iron']),574,581,1140,104,13,89)
    show(asgroup(m['iron']),842,581,1030,148,-24,5)
    show(asgroup(m['iron']),1090,581,1040,16,1,-9)
    show(asgroup(m['scale'][:1]),812,922,544,102,6,90)
    show(asgroup(m['scale'][1:]),829,1159,517,16,3,90)
    for k,color in enumerate([(0,0,0),(124,122,119),(235,232,225)]):
        y=1240+852*k
        bg(y,852,color)
        for i,key in enumerate(['ladle','spike','scale','iron','prop']):
            x=160+320*i
            pair=m[key]
            # fixed metric scale and grip height within each comparison
            a1,a2=[(-7,156),(5,190),(78,172),(98,16),(5,161)][i]
            if k==1:
                a1,a2=[(-48,118),(63,235),(106,215),(-100,48),(40,145)][i]
            elif k==2:
                a1,a2=[(17,184),(36,223),(65,190),(108,-30),(-8,192)][i]
            G1=pair[:1] if i==2 or (i==0 and k==1) else pair
            G2=pair[1:] if i==2 else pair
            s=160
            h=[.55,.11,.45,.05,.55][i]
            yy=y+229
            if i==2:
                show(asgroup(G1),x-92,yy+27,s,a1)
                show(asgroup(G2),x+83,yy-8,s,a2)
                show(blade,x+1,yy+7,s)
            else:
                show(asgroup(G1),x-88,yy,s,a1)
                show(asgroup(G2),x+88,yy,s,a2)
                show(blade,x,yy+s*(h-.4165),s)
            pose,yaw=[[('pole-idle',164),('pole-ready',-51),('pole-idle',-7)],
                       [('ready',-47),(('toss',.20),40),('ready',115)],
                       [('pole-guard',95),(('light1',.30),11),('guard',-58)],
                       [('ready',-42),(('light1',.30),-37),('ready',124)],
                       [('pole-idle',-20),('pole-idle',168),('pole-ready',-46)]][i][k]
            tool=G2 if i==2 and k==1 else G1
            span=show(hold(tool,pose),x,y+827,160,yaw,5,bottom=True)
            print('Hero',k,key,tuple(span.round(1)))
    render(scene,W,H,'tmp/exhibits.png',6,2)
