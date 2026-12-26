import motion,form
from proof import *
data=np.load('tmp/body.npz')
tex=np.array(Image.open('tmp/test.jpg'))[::-1]
W,pose=motion.skinning(form.build(),data['ix'])
def pic(settings,w=400,h=600,name='pose',cols=4):
    img=Image.new('RGB',(w*cols,h*((len(settings)+cols-1)//cols)))
    for j,(f,az,el) in enumerate(settings):
        p=pose(data['P'],f)
        img.paste(view(p,data['F'],data['UV'],tex,w,h,az,el,bg=(36,34,33) if j%cols==cols-1 else (185,181,175)),(j%cols*w,j//cols*h))
    img.save('tmp/'+name+'.jpg',quality=96)
if __name__=='__main__':
 for func,duration in [(motion.idle,90),(motion.walk,36)]:
    fs=[func(f) for f in range(duration)]
    print(func.__name__,{k:max((round(f.errors[k],4),i) for i,f in enumerate(fs)) for k in fs[0].errors})
    print('min',min(pose(data['P'],f)[:,2].min() for f in fs))
 pic([(motion.idle(t),a,4) for t,a in [(0,0),(40,-90),(20,180),(48,-36)]]+[(motion.walk(t),-57,5) for t in [0,7,16,25]])
