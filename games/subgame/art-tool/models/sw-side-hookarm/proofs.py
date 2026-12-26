import bpy
from rig import *
from studio import Sheet
from strides import pose,clips
from asset import welded
from collections import Counter
from mathutils.bvhtree import BVHTree
class Check:
    def __init__(self,file):
        self.faces=[];self.tags=[];self.weld=[]
        nv=0
        for m in file.meshes:
            ix=welded(m)
            self.weld.extend([set(face+nv) for face in ix])
            self.faces.extend((m.faces+nv).tolist())
            self.tags.extend(np.array(list(bones))[m.weights[m.faces].sum(1).argmax(axis=1)])
            nv+=len(m.V)
    def check(self,p,detail=False):
        tree=BVHTree.FromPolygons(p.tolist(),self.faces,all_triangles=True)
        c=Counter()
        for i,j in tree.overlap(tree):
            if i>=j or self.weld[i]&self.weld[j]:continue
            x,y=p[self.faces[i]],p[self.faces[j]]
            if np.min(np.linalg.norm(x[:,None]-y,axis=2))<.01:continue
            pair=self.tags[i]+'-'+self.tags[j]
            if detail and c[pair]==0:print('contact',pair,i,j,np.round(x.mean(0)),np.round(y.mean(0)))
            c[pair]+=1
        return c
def diagnose(file):
    print('min/max rest',[(m.name,np.round(m.V.min(0)),np.round(m.V.max(0))) for m in file.meshes])
    check=Check(file)
    for name in clips:
        print(name)
        for t in np.arange(0,30,.5):
            p=pose(name,t)
            vtx=np.vstack([p.deform(m) for m in file.meshes])
            c=check.check(vtx)
            errs={k:round(x,3) for k,x in p.errors.items() if x>.0001}
            if c or errs or vtx[:,2].min()<-.5:
                print(t,dict(c),errs,round(vtx[:,2].min(),1))
def hero(q,dist=3650,height=2350):
    # Centre of view is 1 m above the player's target. Use a camera behind
    # the 1.8 m hero at -2.5 m. q already has Blender axes.
    down=np.arctan2(height-1000,dist)
    p=(q-v(0,-dist,height))@nod(np.degrees(down)).T
    return np.column_stack((p[:,0]*dist/p[:,1],p[:,1]-dist,1000+p[:,2]*dist/p[:,1]))
class Plate(Sheet):
    def shot(self,frame,x,base,scale,angle=0,game=False,black=False,center=0):
        for m,o in zip(self.models,self.objects):
            q=frame.deform(m)@yaw(angle).T
            if game:q=hero(q,**(game if isinstance(game,dict) else {}))
            q=(q-v(center,0,0))*scale+v(x,0,-base)
            mesh=o.data.copy()
            mesh.vertices.foreach_set('co',(q*.001).astype('f').ravel())
            mesh.update()
            mesh.materials.append(self.ink((0,0,0)) if black else self.material)
            ob=bpy.data.objects.new('cel',mesh)
            bpy.context.collection.objects.link(ob)
def proof(file,sample,tag):
    sh=Plate(*file.studio(),2520,1450)
    sh.rect(-5,-5,2530,1460,(204,198,184))
    for row,(name,ang,game) in enumerate([(n,ang,game) for n in clips for ang,game in [(0,False),(-90,False),(0,True)]]):
        y=row*242
        sh.rect(0,y,2520,1,(142,137,127),3)
        sh.rect(0,y+223,2520,1,(166,158,141),3)
        for i in range(12):
            sh.shot(sample(name,i*2.5),105+i*210,y+223,.104,ang,game,center=(-165 if ang==0 else 0))
            sh.label(104+i*210,y+232,str(i*2.5),11,50)
    sh.render('tmp/'+tag+'.png',16)

def sheet(file,sample):
    """The two rows share an origin and scale. Only time advances between cells."""
    sh=Plate(*file.studio(),1600,2200)
    ink=(39,37,34)
    paper=(224,219,206)
    ivory=(241,235,220)
    rust=(143,61,35)
    apricot=(239,158,104)
    mid=(187,181,168)
    grey=(95,91,83)
    sh.rect(-2,-2,1604,2204,ink,5)
    sh.rect(37,27,5,45,apricot)
    sh.label(62,50,'HOOK ARM',53,ivory,'LEFT',1.12)
    sh.label(415,52,'LATERAL FOOTWORK',22,apricot,'LEFT',1.34)
    sh.label(1560,51,'30 FPS     /     1.00 S     /     1.80 M/S',21,ivory,'RIGHT',1.16)
    sh.rect(-2,99,1604,615,(208,203,191))
    sh.rect(1344,99,257,615,mid,3)
    def fit(f,x,base,h,w,a=0,game=False):
        q=np.vstack([f.deform(m) for m in file.meshes])@yaw(a).T
        if game:q=hero(q,**game)
        low=q.min(0)
        high=q.max(0)
        size=min(h/(high[2]-low[2]),w/(high[0]-low[0]))
        sh.shot(f,x,base+low[2]*size,size,a,game,False,(low[0]+high[0])/2)
    neutral=sample('walk-left',0)
    sh.rect(24,652,1298,1,mid,3)
    for x,angle,text in [(178,0,'FRONT'),(505,90,'PROFILE'),(832,180,'BACK'),(1165,-34,'THREE QUARTER')]:
        fit(neutral,x,652,513,312,angle)
        sh.label(x,683,text,17,ink,track=1.32)
    sh.label(1472,143,'GAME VIEW',17,ink,track=1.26)
    for dist,y in [(3000,449),(8000,647)]:
        sh.shot(sample('walk-left',7.5),1475,y,420/dist,0,dict(dist=dist),False,-155)
        sh.label(1472,y+20,str(dist//1000)+' M',16,ink)
    sh.rect(-2,714,1604,627,paper)
    sh.rect(799,736,1,578,mid,3)
    for j,(name,t,angle) in enumerate([('walk-left',9.75,12),('walk-right',6.0,-19)]):
        x=j*800
        sh.label(x+39,763,'0'+str(j+1),27,rust,'LEFT')
        sh.label(x+103,762,name,33,ink,'LEFT',1.09)
        sh.label(x+760,764,('WEIGHT TRANSFER' if j==0 else 'LEADING REACH'),17,grey,'RIGHT',1.22)
        fit(sample(name,t),x+398,1295,486,654,angle,dict(dist=3650,height=2350))
    sh.rect(-2,1341,1604,2,ink)
    for j,(name,d) in enumerate(clips.items()):
        y=1343+298*j
        sh.label(39,y+31,name,29,ivory,'LEFT',1.11)
        sh.label(800,y+31,'FRONT     /     2.5 FRAME INTERVAL',17,ivory,track=1.20)
        sh.label(1560,y+31,('+X' if d>0 else '-X')+'     /     1.80 M',20,apricot,'RIGHT',1.23)
        sh.rect(-2,y+61,1604,237,paper)
        sh.rect(22,y+245,1556,1,mid,3)
        for i in range(12):
            x=24+(i+.5)*1552/12
            t=i*2.5
            sh.shot(sample(name,t),x,y+245,.071,0,False,False,-210)
            sh.rect(x-1,y+245,2,6,rust,2)
            sh.label(x,y+274,f'{t:04.1f}',16,ink,track=1.1)
    sh.rect(-2,1939,1604,261,ivory,3)
    sh.rect(-1,1939,1602,2,ink,2)
    sh.label(36,1975,'SILHOUETTES',19,rust,'LEFT',1.24)
    sh.label(1562,1975,'GAIT ONLY    /    NO HELD WARNINGS',16,ink,'RIGHT',1.21)
    sh.rect(799,2006,1,164,mid,2)
    for j,name in enumerate(clips):
        for i,t in enumerate([0,4,8,12,16,23]):
            sh.shot(sample(name,t),104+j*800+i*124,2157,.073,0,False,True,-207)
        sh.label(j*800+400,2179,name,17,ink,track=1.17)
    sh.render('out/sheet.png',48)
