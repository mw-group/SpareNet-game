from proof import *
def study(f):
 m=np.load('tmp/body.npz')
 t=np.array(Image.open(f))[::-1]
 img=Image.new('RGB',(1800,1000))
 for x,y,w,h,az,el,scale,focus in [(0,0,420,500,0,0,1450,(0,0,1.66)),(420,0,420,500,46,10,1300,(0,0,1.66)),(840,0,440,500,-90,2,1300,(0,0,1.66)),(1280,0,520,1000,98,7,None,None),(0,500,800,500,137,14,770,(0,0,1.46)),(800,500,480,500,-30,22,1030,(-.43,-.02,.82))]:
    img.paste(view(m['P'],m['F'],m['UV'],t,w,h,az,el,scale,focus=focus),(x,y))
 img.save('tmp/study.jpg',quality=96)
study('tmp/test.jpg')
