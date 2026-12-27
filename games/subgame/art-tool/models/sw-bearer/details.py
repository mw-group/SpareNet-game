from proof import *
from io import BytesIO
def bottle():
    ref=File('refs/flask.glb')
    ref.tex=np.array(Image.open(BytesIO(ref.jpg)).convert('RGB'))
    studio.tex[id(ref.tex)]=(ref.tex.astype('f')/255)**2.2
    m=ref.models[2]
    points,_=flask(2)
    m['POSITION']=points/1000
    m['JOINTS_0']=np.repeat([[rig.index('skirtB')]],len(points),0)
    m['WEIGHTS_0']=np.ones_like(m['JOINTS_0'])
    studio.scene=st.meshdata([(g,i) for i in range(4)]+[(ref,2)],studio.stand)
def draw_details(page,y=0,aa=3):
    for i,(angle,elev,span,center,txt) in enumerate([(167,21,.702,(0,1.386,-.02),'LOAD PADS'),(49,8,.40,(.305,.906,.03),'WORN MITT'),(176,3,.374,(0,.32,-.04),'CALF BINDING'),(164,10,.383,(.102,.969,-.09),'FLASK FIT')]):
        scene()
        if i==3:bottle()
        page.paste(paper(136 if i%2 else 146),(400*i,y,400*i+400,y+344))
        im=studio.view(400,302,angle,elev,span,center,aa=aa)
        place(page,im,200+400*i,y)
        text(page,txt,200+400*i,y+322,13,(32,30,28))
if __name__=='__main__':
    pg=Image.new('RGB',(1600,344));draw_details(pg,0,2);pg.save('tmp/details.png')
