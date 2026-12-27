"""Contact details, exactly as shaded by the file."""
from proof import *
def study():
    r=Renderer(File('out/sw-unsettled.glb'))
    P=r.file.pose()[0]
    for name,width,height,scale,focus,angles in [
        ('face',500,430,1150,v(-.01,-.095,1.585),[0,-45,-90,75,162,36]),
        ('plate',496,485,788,v(0,0,1.234),[0,54,149,180,243,315]),
        ('knees',466,516,627,v(0,0,.462),[0,37,83,142,190,240])]:
        out=Image.new("RGB",(width*3,height*2),(147,144,136))
        for j,ang in enumerate(angles):
            pic=r.show(P,(width,height),ang,5,scale,focus,aa=3)
            out.paste(pic,(j%3*width,j//3*height),pic)
        out.save('tmp/'+name+'.jpg',quality=95)
if __name__=='__main__':study()
