"""Proof sheet. Sample the two real glTF files using the game's unlit colours."""
from core import *
sys.path.insert(0,'refs')
from studio import Studio,meshdata
from catalogue import place,text,paper,INK,DARK,WHITE
from PIL import Image
def show(aa=3):
    s=Studio('out/sw-plate.glb')
    def load(T=None,swap=15,solo=None):
        trans=(stand(-2) if T is None else T).copy()
        trans[:,:3,3]*=.001
        s.scene=meshdata([(s.robe if (swap>>i)&1 else s.hero,i) for i in range(4) if solo is None or i==solo],trans)
    def view(*a,**kw):return s.view(*a,aa=aa,**kw)
    page=Image.new('RGB',(1600,4200),paper(196))
    def band(y,y1,c,x=0,x1=1600):page.paste(c,(x,y,x1,y1))
    def heading(y,h,left,right):
        band(y,y+h,DARK)
        text(page,left,40,y+h/2,17,WHITE,3,'left')
        text(page,right,1560,y+h/2,15,WHITE,2,'right')
    band(0,73,DARK)
    text(page,'TWENTY-FOUR POUNDS',42,37,31,WHITE,4,'left')
    text(page,'ROOF LEAD    /    SW   PLATE',1558,38,17,WHITE,3,'right')
    load()
    for j,(angle,name) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-34,'THREE QUARTER')]):
        x=200+400*j
        im=view(400,780,angle,3,1.927)
        place(page,im,x,79,True)
        text(page,name,x,873,15)
    # Three angles on the cap, including the player's view down onto the crown.
    for x,w,shade,yaw,el,sp,cen in [(0,548,158,0,1,.39,(0,1.633,0)),
                              (548,508,124,143,29,.47,(0,1.603,-.024)),
                              (1056,544,157,180,4,.39,(0,1.632,-.01))]:
        band(900,1410,paper(shade),x,x+w)
        place(page,view(w,510,yaw,el,sp,cen),x+w//2,900)
    heading(1410,52,'LEAD CAP','SIX SHEETS    /    CHEEK TABS    /    NAPE')
    top=1462
    for j,(bg,fg,name) in enumerate([((5,5,5),WHITE,'INK'),(paper(126),WHITE,'GREY'),(paper(233),INK,'PAPER'),(paper(126),WHITE,'GREY'),(paper(233),INK,'PAPER')]):
        left=j*320
        band(top,top+354,bg,left,left+320)
        for k,mask in enumerate([0,15]):
            load(swap=mask)
            im=view(158,310,180,21,5*27/50,(0,.94,0),distance=5)
            if j>=3:
                ink=Image.new('RGBA',im.size,(5,5,5,0));ink.putalpha(im.getchannel('A'));im=ink
            place(page,im,left+79+159*k,top)
        text(page,'5 m   /   '+name+('    •    SILHOUETTE' if j>=3 else ''),left+160,top+325,13,fg,1.55)
    top+=354
    band(top,top+686,paper(178))
    poses=[('ready',18,-36,6),('run',15,62,10),('roll',8,61,11),('heavy',21,-52,4),
           ('climb',10,153,8),('great-heavy',25,15,6),('hurt-big',duration('hurt-big')*4/7,14,7),('shears-heavy',duration('shears-heavy')/7,-15,6)]
    for j,(clip,frame,angle,elev) in enumerate(poses):
        load(pose(clip,frame))
        x=200+j%4*400;y=top+j//4*343
        im=view(390,302,angle,elev,margin=1.12)
        place(page,im,x,y+4)
        text(page,clip.upper().replace('-',' ')+'   /   '+(str(frame).zfill(2) if isinstance(frame,int) else f'{frame:.1f}'),x,y+315,14)
    top+=686
    heading(top,52,'EQUIPMENT FIT','EACH PAIR SHOWS THE PIECES NAMED BELOW ON THE ORIGINAL HERO')
    top+=52
    # First two rows have the original head, second two the cap.
    for k in range(16):
        j=k%4;r=k//4
        mask=(k%8)*2+(k//8)
        load(swap=mask)
        x=400*j;y=top+316*r
        band(y,y+316,paper(197+9*((j+r)%2)),x,x+400)
        for c,a in enumerate([10,166]):
            im=s.view(190,280,a,4,1.935,aa=max(2,aa-1))
            place(page,im,x+100+200*c,y+4,True)
        label='   +   '.join(k for i,k in enumerate(['CAP','COAT','ARMS','LEGS']) if mask>>i&1) or 'ORIGINAL HERO'
        text(page,label,x+200,y+294,13,INK,1.52)
    page.crop((0,top,1600,top+1264)).save('tmp/mixtures.png')
    top+=1264
    band(top,page.height,paper(98))
    for j,(name,angle) in enumerate(zip(['HEAD','BODY','ARMS','LEGS'],[-28,160,24,-19])):
        x=200+j*400
        load(solo=j)
        place(page,view(382,312,angle,7,margin=1.115),x,top+16)
        text(page,'PLATE-'+name,x,top+351,15,WHITE)
    page.save('out/sheet.png')
    page.resize((848,2226),Image.Resampling.LANCZOS).save('tmp/page.png')
if __name__=='__main__':show(int(sys.argv[1]) if len(sys.argv)>1 else 3)
