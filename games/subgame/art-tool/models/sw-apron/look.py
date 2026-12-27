from show import *
from engine import File
def studio(draft=False):
 s=Studio(asset)
 if draft:
    s.robe.tex[:]=np.asarray(Image.open('tmp/ink.jpg'))
    s.tex[id(s.robe.tex)]=(s.robe.tex.astype('f')/255)**2.2
 return s
def shots(s,frames,nx,width,height,save,els=3,aa=2):
 H=File("refs/hero.glb")
 page=Image.new('RGB',(nx*width,(height+26)*((len(frames)+nx-1)//nx)),(192,187,179))
 for i,(name,t,a) in enumerate(frames):
    mat=s.stand if name=='rest' else sample_clip(H,name,t)
    s.scene=meshdata([(s.robe,j)for j in range(4)],mat)
    im=s.view(width,height,a,els,margin=1.08,aa=aa)
    x=i%nx*width+width//2;y=i//nx*(height+26)
    place(page,im,x,y)
    text(page,name+'   '+str(t)+'    /    '+str(a),x,y+height+8)
 page.save('tmp/'+save+'.png')
if __name__=='__main__':
 s=studio('paint' in sys.argv)
 if 'side' in sys.argv:
    shots(s,[('rest',0,90),('run',4,90),('run',11,-90),('heavy',22,-90),('ready',0,90),('roll',8,-90),('heavy',17,90),('run',4,174)],4,400,490,'side')
 elif 'chest' in sys.argv:
    page=Image.new('RGB',(1575,730),(192,187,179))
    for i,a in enumerate([0,70,180]):
        im=s.view(525,730,a,2,.67,center=(0,1.34,0),aa=2)
        place(page,im,262+525*i,0)
    page.save('tmp/chest.png')
 else:shots(s,[('rest',0,i) for i in [0,-90,180,40,125]],5,345,800,'stand')
if __name__=='__main__' and 'compare' in sys.argv:
    s=studio()
    page=Image.new('RGB',(1640,1100),(202,197,188))
    for j,file in enumerate(['concept.png','concept-revised.png']):
        ref=Image.open(file).convert("RGB")
        ref.thumbnail((820,550),Image.Resampling.LANCZOS)
        page.paste(ref,(0,j*550))
        for i,ang in enumerate([0,90,180]):
            im=s.view(272,550,ang,4,1.936,aa=2)
            place(page,im,956+272*i,550*j,True)
    page.save("tmp/comparison.png")
