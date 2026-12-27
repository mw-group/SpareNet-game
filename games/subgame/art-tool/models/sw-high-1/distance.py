"""Compares both LODs at equal pixel density for a 1600 px, 64 degree camera."""
from plates import *
read()
w,h=1520,480
doc=Image.new('RGB',(w,h),(233,229,224))
doc.paste(reference(w,222))
for i,name in enumerate(names):
    for j in range(2):
        r=Render(180,122,4,(233,229,224))
        k=name+('-far' if j else '')
        low=models[name][0].min(0);high=models[name][0].max(0)
        middle=(low+high)*.5
        r.camera(middle+unit(np.array([.43,-.95,.25]))*45,middle,64)
        r.scale*=1600/180
        r.draw(k)
        doc.paste(r.image(),(i*190,224+j*125))
doc.save('tmp/distance.png')
