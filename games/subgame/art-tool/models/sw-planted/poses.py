from breeze import *
from draw import *
from pigment import atlas
def proofs(m,mesh):
    def shot(frame,w,h,a,e,clip=False):
        return render((frame.skin(m),*mesh[1:]),w,h,a,e,ss=2,clip=clip)
    im=Image.new('RGB',(1500,1600))
    for j,fr in enumerate([pose('aware',1),pose('aware',50)]):
        im.paste(shot(fr,1500,350,0,12),(0,j*350))
    for j,k in enumerate(sides):
        for i,ang in enumerate([80,-12,-100]):
            im.paste(shot(test(k,ang),500,234,14,40),(i*500,700+234*j))
    im.paste(shot(test(hug=True),500,432,2,24),(0,1168))
    im.paste(shot(test(hug=True),500,432,86,12),(500,1168))
    im.paste(shot(test(sink=True),500,432,12,16,True),(1000,1168))
    im.save('tmp/poses.jpg',quality=94)
if __name__=='__main__':
    m=build()
    proofs(m,(np.array(m.p),np.array(m.f),atlas(m),np.array(Image.open('tmp/sedge.jpg'))))
