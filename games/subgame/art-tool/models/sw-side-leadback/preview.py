"""Unlit Cycles contact prints. Vertex data comes from runtime skinning."""
import bpy
from rig import *
from sheet import Page,link,material
from moves import idle

class Print(Page):
    def __init__(self,asset,W,H):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.w=W;self.h=H;self.asset=asset
        open('tmp/ash.jpg','wb').write(asset.jpg)
        import os
        self.color=material('Ash print',img=bpy.data.images.load(os.path.abspath('tmp/ash.jpg')))
        self.ink=material('Black',(8,11,12))
        self.base=bpy.data.meshes.new('Accepted')
        self.base.from_pydata(asset.P.tolist(),[],asset.F.tolist())
        self.base.update()
        tex=np.vstack([m[3] for m in asset.geom])
        tex[:,1]=1-tex[:,1]
        self.base.uv_layers.new().data.foreach_set('uv',tex[asset.F].astype('f').ravel())
    def place(self,P,x,base,scale,yaw=0,down=0,hero=False,black=False,center=False):
        if hero:
            # Eye above and behind the hero, looking at the middle of the carrier.
            d=3.55;z=2.18
            angle=np.arctan2(z-1.,d)
            Q=(P-v(0,-d,z))@rx(np.degrees(angle)).T
            Q[:,[0,2]]*=np.hypot(d,z-1)/Q[:,1:2]
            Q[:,2]+=cos(angle)
        else:Q=P@(rx(down)@rz(yaw)).T
        if center:Q[:,0]-=(Q[:,0].min()+Q[:,0].max())*.5
        me=self.base.copy()
        me.vertices.foreach_set('co',(Q*scale+v(x,0,-base)).astype('f').ravel())
        me.update();link(me,self.ink if black else self.color)
    def studies(self,seq,path):
        self.rect(0,0,self.w,self.h,(192,187,175))
        for i,(f,a) in enumerate(seq):
            x=220+440*(i%4);y=425+460*(i//4)
            self.place(self.asset.solve(f),x,y,173,a,center=True)
        self.save(path,4)

def inspect(asset):
    p=Print(asset,1760,920)
    p.studies([(idle(0),a) for a in (0,-90,180,37)]+[(Pose(),a) for a in (0,90,180,-37)],'tmp/original.png')

def rushes(asset,tag,poses=None):
    from sidestep import pose,CLIPS,T
    for name,d in CLIPS.items():
        p=Print(asset,2016,1660)
        p.rect(0,0,p.w,p.h,(196,192,181))
        pictures=[asset.solve(pose(d,i*T/12)) for i in range(12)] if poses is None else poses[name]
        for r,(a,hero,sc) in enumerate(((0,False,102),(-90*d,False,103),(0,True,91))):
            for i,P in enumerate(pictures):
                x=168+336*(i%6); y=251+275*(i//6+r*2)
                p.rect(x-159,y,318,1,(133,128,115),850)
                p.place(P,x,y-(31 if hero else 0),sc,a,hero=hero)
                p.label(str(i+1),x-144,y-169,14)
        p.save('tmp/%s-%s.png'%(tag,name),4)

def sheet(asset):
    from carrier import Player
    from sidestep import CLIPS,T,swing
    paper=(236,232,221)
    charcoal=(30,49,49)
    pine=(37,92,86)
    mist=(196,209,197)
    rust=(173,70,35)
    brass=(245,171,110)
    rule=(165,172,158)
    p=Print(asset,1600,1200)
    p.rect(0,0,1600,1200,paper)
    p.rect(0,0,1600,119,charcoal,910)
    p.rect(1372,0,228,119,mist,870)
    p.rect(42,27,5,65,brass,840)
    def label(text,x,y,size,color=charcoal,spacing=1.08,align='LEFT',weight=0):
        cr=bpy.data.curves.new('Captions','FONT')
        cr.body=text;cr.align_x=align;cr.align_y='CENTER';cr.size=size
        cr.space_character=spacing;cr.offset=weight
        ob=link(cr,material('Ink',color));ob.location=(x,400,-y)
        ob.rotation_euler=(pi/2,0,0)
    def arrow(x,y,d):
        me=bpy.data.meshes.new('Arrow')
        coords=[(-29,1.5),(15,1.5),(15,6.5),(30,0),(15,-6.5),(15,-1.5),(-29,-1.5)]
        me.from_pydata([(x+i*d,520,-y+j) for i,j in coords],[],[list(range(len(coords)))])
        link(me,material('Arrow ink',rust))
    label('LEAD CARRIER',64,49,45,paper,1.045,weight=.45)
    label('LATERAL STEPS',66,85,16,brass,1.35)
    for x,title,value in [(632,'DURATION','1.50 s'),(814,'CYCLE','45 frames'),(996,'RATE','30 fps'),(1178,'TRAVEL','0.85 m/s')]:
        p.rect(x-20,34,1,53,(82,105,99),850)
        label(title,x,45,13,mist,1.28)
        label(value,x,76,24,paper)
    clips={k:Player(asset,k) for k in CLIPS}
    def at(name,t):return clips[name].eval(t)[0]
    left='walk-left';right='walk-right'
    p.place(at(right,14),1486,86,34,hero=True)
    label('GAME VIEW',1486,106,12,pine,1.28,'CENTER')
    # Four synchronized views of the carrier drawing his left foot back in.
    key=at(right,31.5)
    for x,yaw,scale,caption in [(224,0,132,'FRONT'),(604,90,142,'SIDE'),(984,180,132,'BACK'),(1369,39,138,'THREE QUARTERS')]:
        p.place(key,x,467,scale,yaw,center=True)
        label(caption,x,496,15,pine,1.19,'CENTER')
    p.rect(40,467,1520,1,rule,830)
    for row,(name,d) in enumerate(CLIPS.items()):
        top=524+210*row
        p.rect(0,top,1600,210,[(217,218,204),(229,226,214)][row],880)
        label(name,42,top+29,29,charcoal,1.05,weight=.32)
        arrow(234,top+29,d)
        label('+X' if d>0 else '-X',282,top+29,18,rust,1.06)
        label(('LEFT' if d>0 else 'RIGHT')+' FOOT LEADS',1558,top+29,14,pine,1.23,'RIGHT')
        step=1460/12
        for i in range(12):
            x=101.5+i*step
            p.place(at(name,i*T/12),x,top+151,38.5)
            p.rect(x-.5,top+151,1,5,rule,790)
        p.rect(38,top+151,1524,1,rule,810)
        # Contact bars use the same time origin as the first figure.
        for k,y,c in [('L',top+171,pine),('R',top+188,rust)]:
            label(k+' down',38,y,13,c,weight=.12)
            a,b=swing(k,d)
            p.rect(101.5,y-1,1460,2,(191,193,180),830)
            for start,end in [(0,a),(b,T)]:
                p.rect(101.5+1460*start/T,y-3,1460*(end-start)/T,6,c,760)
        for i in range(13):
            p.rect(101.5+1460*i/12,top+176,1,7,rule,800)
    p.rect(0,944,1600,256,mist,850)
    label('SILHOUETTES',43,978,18,charcoal,1.22,weight=.18)
    label('Reach, brace and gather',262,978,18,pine,1.03)
    label('NO HELD WARNINGS',1558,978,13,pine,1.23,'RIGHT')
    p.rect(800,1005,1,171,(139,156,144),810)
    for row,name in enumerate(CLIPS):
        x0=row*776+24
        for i,t in enumerate((12.2,22.5,33.5)):
            p.place(at(name,t),x0+129+259*i,1153,67,black=True)
        label(name,x0+388,1176,17,charcoal,1.12,'CENTER')
    p.save('out/sheet.png',18)
