import sys
sys.path.insert(0,'refs')
sys.dont_write_bytecode=True
from studio import *
from catalogue import text,place
from pathlib import Path
asset=Path('out/sw-apron.glb')
def quick():
    s=Studio(asset)
    page=Image.new('RGB',(1780,926),(182,178,171))
    for i,a in enumerate([0,60,90,137,180]):
        im=s.view(356,920,a,4,1.93,aa=2)
        place(page,im,178+356*i,0,True)
    page.save('tmp/turn.png')
    page=Image.new('RGB',(1450,465),(180,175,168))
    for i,a in enumerate([0,50,100,180]):
        im=s.view(360,460,a,6,.54,center=(0,1.583,0),aa=2)
        place(page,im,182+362*i,0)
    page.save('tmp/head.png')
if __name__=='__main__' and len(sys.argv)==1:quick()
poses=[('ready',13,30),('run',3,42),('roll',11,48),('heavy',22,305),('drink',12,20),('down',17,100),('sit-down',36,42),('climb',12,321),('great-heavy',36,98),('maul-heavy',17,34),('pole-walk',15,157),('guard',41,204),('die',11,40),('run',12.5,165),('climb-off',7,50),('walk',23,180)]
def tests():
    s=Studio(asset)
    page=Image.new('RGB',(1460,1420),(169,166,160))
    from engine import File; H=File("refs/hero.glb")
    for i,(n,t,a) in enumerate(poses):
        m=next((x for x in H.g['animations'] if x['name']==n),None)
        if m is None:continue
        t=min(t,max(H.fetch(f['input'])[-1,0] for f in m['samplers'])*30)
        mat=sample_clip(H,n,t);s.scene=meshdata([(s.robe,j)for j in range(4)],mat)
        im=s.view(364,326,a,12,aa=2)
        x=i%4*365+182;y=i//4*355
        place(page,im,x,y);text(page,n,x,y+338)
    page.save('tmp/motion.png')
    page=Image.new("RGB",(1460,1420),(176,171,166))
    for i in range(16):
        s.scene=meshdata([(s.robe if i>>j&1 else s.hero,j) for j in range(4)],s.stand)
        im=s.view(364,350,31 if i%3==1 else 165 if i%3==2 else 0,6,aa=2)
        x=i%4*365+182;y=i//4*355;place(page,im,x,y)
    page.save('tmp/swap.png')
if 'test' in sys.argv:tests()
def sheet(aa=3):
    from engine import File
    from PIL import ImageFilter
    game=File('refs/hero.glb')
    s=Studio(asset)
    plate=GLB('refs/sw-plate.glb')
    assert plate.joints==s.hero.joints
    s.tex[id(plate.tex)]=(plate.tex.astype('f')/255)**2.2
    black=(25,24,23); light=(239,236,228); ink=(43,41,39)
    canvas=Image.new('RGB',(1600,4030),(198,194,186))
    def bar(top,h,c):canvas.paste(c,(0,top,1600,top+h))
    def caption(t,x,y,c=ink,size=15):
        text(canvas,t,x,y,size,c,2.25)
    def rule(top,L,R):
        bar(top,54,ink)
        text(canvas,L,35,top+27,18,light,3,'left')
        text(canvas,R,1565,top+27,15,light,2.4,'right')
    bar(0,88,black)
    text(canvas,'THE WEIGHER',34,43,38,light,5,'left')
    text(canvas,'WEIGHING HALL     /     OXHIDE     /     11 LB',1564,45,17,light,3,'right')
    for i,(a,n) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-38,'THREE QUARTER')]):
        im=s.view(400,836,a,4,1.945,aa=aa)
        place(canvas,im,200+400*i,91,True);caption(n,200+400*i,935)
    bar(965,440,(148,145,139))
    for i,(a,e) in enumerate([(0,4),(90,5),(180,13)]):
        im=s.view(532,440,a,e,.468,center=(0,1.607,0),aa=aa)
        place(canvas,im,[266,800,1333][i],965)
    rule(1405,'RAGS    /    WEIGHER    /    LEAD PLATES','5 m      ·      20° ABOVE      ·      UNLIT')
    for k,(bg,fg) in enumerate([((131,129,125),ink),((0,0,0),light),(light,ink)]):
        left=round(k*1600/3)
        canvas.paste(bg,(left,1459,round((k+1)*1600/3),1964))
        for j,who in enumerate([s.hero,s.robe,plate]):
            s.scene=meshdata([(who,q) for q in range(4)],s.stand)
            im=s.view(176,334,180,20,5*27/46,(0,.947,0),distance=5,aa=aa)
            x=left+89+178*j
            place(canvas,im,x,1410)
            mask=im.getchannel('A')
            if k==1:
                # make only the diagnostic black mask readable on black
                outline=mask.filter(ImageFilter.MaxFilter(3))
                canvas.paste((156,153,147),(x-88,1652,x+88,1986),outline)
            canvas.paste((0,0,0),(x-88,1652,x+88,1986),mask)
            caption(['RAGS','WEIGHER','PLATES'][j],x,1935,fg,13)
    rule(1964,'IN MOTION','HERO     /     ORIGINAL CLIPS')
    bar(2018,746,(170,167,160))
    action=[('ready',12,-22,8),('run',4.2,134,10),('roll',7.7,53,10),('heavy',22.2,-70,11),
            ('drink',13,34,6),('climb',9,145,10),('maul-heavy',20,-25,12),('guard',36,-142,11)]
    for i,(clip,t,a,e) in enumerate(action):
        mat=sample_clip(game,clip,t);s.scene=meshdata([(s.robe,j) for j in range(4)],mat)
        im=s.view(394,333,a,e,margin=1.12,aa=aa)
        x=i%4*400+200;y=i//4*368+2024
        place(canvas,im,x,y)
        caption(clip.upper().replace('-',' '),x,y+339)
    rule(2764,'INTERCHANGE','ONE PIECE AT A TIME     /     RAGS')
    bar(2818,431,(210,206,198))
    for j,n in enumerate(['CAP','APRON','CUFFS','CLOGS']):
        s.pose(swap=j)
        im=s.view(386,390,[6,157,-18,35][j],4,1.95,aa=aa)
        x=200+400*j
        place(canvas,im,x,2820,True)
        caption('HERO   +   '+n,x,3223)
    bar(3249,391,(88,85,80))
    for j,n in enumerate(['HEAD','BODY','ARMS','LEGS']):
        s.pose(solo=j)
        im=s.view(380,330,[-27,19,42,152][j],7,margin=1.14,aa=aa)
        x=200+400*j
        place(canvas,im,x,3261)
        caption('APRON-'+n,x,3607,light)
    rule(3640,'THE CUT','SEWN LOOPS    /    OVERLAP    /    KNEE FOLD')
    bar(3694,336,(177,173,167))
    s.pose(solo=1)
    # The close side view is of the body alone to show the daylight
    # under the straps. Side poses include all four pieces.
    for j,(a,span,center,label) in enumerate([
            (0,.258,(0,1.279,0),'SEVEN STRAPS'),
            (77,.218,(0,1.26,.095),'PROFILE')]):
        im=s.view(397,282,a,1,span,center=center,aa=aa)
        x=j*400+200;place(canvas,im,x,3694)
        caption(label,x,3997)
    for j,(name,t,a) in enumerate([('run',4,90),('heavy',22,-90)]):
        mat=sample_clip(game,name,t);s.scene=meshdata([(s.robe,k) for k in range(4)],mat)
        im=s.view(394,282,a,2,margin=1.11,aa=aa)
        x=1000+j*400;place(canvas,im,x,3694)
        caption(name.upper(),x,3997)
    canvas.save('out/sheet.png')
    canvas.resize((800,2015),Image.Resampling.LANCZOS).save('tmp/preview.png')
if 'sheet' in sys.argv:sheet(2 if 'fast'in sys.argv else 3)
