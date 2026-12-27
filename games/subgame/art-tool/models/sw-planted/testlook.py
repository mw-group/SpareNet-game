from pigment import *
def inspect(mesh):
    from draw import render
    im=Image.new('RGB',(1500,1430),(101,98,93))
    for i,ang in enumerate([0,180]):
        im.paste(render(mesh,1500,357,ang,11,back=(3,3,3)),(0,i*357))
    for i,ang in enumerate([0,180]):
        im.paste(render(mesh,720,600,ang,12,scale=430,at=[0,0,.60],back=(226,222,211)),(i*720,714))
    im.paste(render(mesh,580,360,21,32,scale=601,at=[-2.346,-.763,.154]),(0,1070))
    im.paste(render(mesh,580,360,16,23,scale=601,at=[2.502,-.162,.154]),(920,1070))
    im.save('tmp/inspect.jpg',quality=95)
if __name__=='__main__':
    m=build()
    inspect((np.array(m.p),np.array(m.f),atlas(m),np.array(Image.open('tmp/sedge.jpg'))))
