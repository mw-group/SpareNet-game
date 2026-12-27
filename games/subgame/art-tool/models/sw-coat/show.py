import sys
sys.path.insert(1,'refs')
from catalogue import *
from studio import GLB,meshdata
from rig import File
from test import loadposes
target='out/sw-coat.glb'
studio=Studio(target)
plate=GLB('refs/sw-plate.glb')
studio.tex[id(plate.tex)]=(plate.tex.astype('f')/255)**2.2
keys,M=loadposes();M[:,:,:3,3]*=.001
import io
from rig import flask
def belt(mats):
    f=File('refs/flask.glb')
    im=np.array(Image.open(io.BytesIO(f.block(f.g['images'][0]['bufferView']))).convert('RGB'))
    studio.tex[id(im)]=(im.astype('f')/255)**2.2
    pts,faces,uv,tiles,tileof=studio.scene
    for i,(p,tri) in zip([0,2],flask()):
        faces=np.vstack((faces,tri+len(pts)))
        pts=np.vstack((pts,p@(.001*mats[31,:3,:3].T)+mats[31,:3,3]))
        uv=np.vstack((uv,f.mesh(i)['TEXCOORD_0']*im.shape[0]-.5))
        tileof=np.r_[tileof,np.full(len(tri),len(tiles))]
        tiles.append(im)
    studio.scene=pts,faces,uv,tiles,tileof

def pose(key='stand',mask=15,mode=None,only=None):
 mats=studio.stand if key=='stand' else M[list(keys).index(key)]
 ob=[(mode or (studio.robe if mask&(1<<i) else studio.hero),i) for i in range(4) if only==None or i==only]
 studio.scene=meshdata(ob,mats)
clips=[('ready',3,154),('run',2,143),('roll',3,-65),('heavy',4,-47),('drink',4,37),('down',6,26),('sit-down',7,38),('climb',2,164),('great-heavy',3,151),('maul-heavy',4,48),('pole-walk',2,160),('guard',3,-48),('die',4,-15),('wash',5,68),('glide',3,-35),('run',4,35)]
def contact():
 page=Image.new('RGB',(1440,1540),paper(178))
 for j,(name,t,a) in enumerate(clips):
    pose(name+' '+str(t));x=180+(j%4)*360;y=j//4*385
    place(page,studio.view(360,350,a,9,margin=1.07,aa=2),x,y)
    text(page,name.upper(),x,y+362)
 page.save('tmp/poses.png')
def mix():
 page=Image.new('RGB',(1280,1680),paper(190))
 for j in range(16):
    pose(mask=j);x=160+(j%4)*320;y=j//4*420
    place(page,studio.view(320,420,(-17 if j<8 else 164),3,span=1.96,aa=2),x,y)
 page.save('tmp/mix.png')
if 'check' in sys.argv:contact();mix()
def proof(aa=3):
 page=Image.new('RGB',(1600,3540),paper(202))
 def ground(x,y,w,h,color):
    page.paste(color,(x,y,x+w,y+h))
 def bar(y,title,note,height=51):
    ground(0,y,1600,height,DARK)
    text(page,title,30,y+height//2+1,25 if height>60 else 17,WHITE,3.3,'left')
    text(page,note,1570,y+height//2+1,15,WHITE,2.2,'right')
 bar(0,'THE TRAVELLER','SW   /   COAT         •         LIGHT     6 LB',68)
 pose()
 for j,(ang,label) in enumerate([(0,'FRONT'),(-90,'PROFILE'),(180,'BACK'),(38,'THREE QUARTER')]):
    x=200+400*j
    im=studio.view(400,852,ang,8 if ang==180 else 3,1.95,aa=aa)
    place(page,im,x,71,True)
    text(page,label,x,930,15,INK,2.3)
 for j,(a,e) in enumerate([(0,1),(90,3),(176,10)]):
    x=round(j*1600/3);w=round((j+1)*1600/3)-x
    ground(x,958,w,410,paper([153,139,115][j]))
    im=studio.view(w,410,a,e,.443,(0,1.637,0),aa=aa)
    place(page,im,x+w//2,958)
 bar(1368,'BACK VIEW    /    5 M','HERO       •       TRAVELLER       •       LEAD PLATES')
 for j,(bg,fg) in enumerate([((127,126,123),WHITE),((0,0,0),WHITE),(paper(238),INK)]):
    x=round(j*1600/3);w=round((j+1)*1600/3)-x
    ground(x,1419,w,541,bg)
    if j==1:ground(x,1688,w,272,(35,34,32))
    for i,model in enumerate((studio.hero,studio.robe,plate)):
        pose(mode=model)
        im=studio.view(176,331,180,20,5*27/46,(0,.94,0),aa=aa,distance=5)
        xp=x+round(w*(i+.5)/3)
        place(page,im,xp,1388)
        silhouette=Image.new('RGBA',im.size,(0,0,0,255))
        silhouette.putalpha(im.getchannel('A'))
        place(page,silhouette,xp,1662)
 bar(1959,'IN MOTION','SW-HUMAN      /      GAME CLIPS')
 ground(0,2010,1600,734,paper(178))
 for j,(name,t,a,e) in enumerate([('ready',2,167,14),('run',6,-68,9),('roll',2,127,10),('heavy',4,-31,12),('drink',4,-27,6),('climb',2,158,10),('great-heavy',5,-30,11),('guard',2,25,12)]):
    pose(name+' '+str(t));x=200+(j%4)*400;y=2010+(j//4)*367
    if name in ('ready','climb'):
        belt(M[list(keys).index(name+' '+str(t))])
        name+='   /   flask'
    place(page,studio.view(390,321,a,e,margin=1.1,aa=aa),x,y+3)
    text(page,name.upper().replace('-',' '),x,y+339,14,INK,2.2)
 bar(2744,'ON THE HERO','ONE PIECE AT A TIME')
 for j,(name,a) in enumerate(zip(['HEAD','BODY','ARMS','LEGS'],(16,165,-15,37))):
    x=200+j*400
    pose(mask=1<<j);place(page,studio.view(396,343,a,3,1.97,aa=aa),x,2798,True)
    text(page,name,x,3152,14,INK,2.2)
 ground(0,3176,1600,364,paper(105))
 for j,(name,a) in enumerate(zip(['HEAD','BODY','ARMS','LEGS'],(-27,-24,64,143))):
    x=200+j*400;pose(only=j)
    place(page,studio.view(380,308,a,6,margin=1.17,aa=aa),x,3185)
    text(page,'COAT-'+name,x,3510,15,WHITE,2.25)
 page.save('out/sheet.png')
if __name__=='__main__' and 'check' not in sys.argv:proof(2 if 'quick' in sys.argv else 3)
