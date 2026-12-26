from studio import *
def study(p='tmp/study.png'):
    S=Studio()
    page=Image.new('RGB',(1500,1500),(173,171,166))
    for j,ang in enumerate([0,180,130]):
        im=S.view(500,854,ang,10 if ang else 2,1.9,aa=2)
        page.paste(im,(j*500,0),im)
    for j,col in enumerate([(0,0,0),(128,127,126),(242,239,232)]):
        x=j*500
        page.paste(col,(x,854,x+500,1500))
        for i,a in enumerate((180,135)):
            im=S.view(220,350,a,20,2.94,center=(0,.94,0),distance=5,aa=3)
            page.paste(im,(x+30+i*220,842),im)
        im=S.view(500,320,[180,10,-122][j],8,.455,(0,1.577,0),aa=2)
        page.paste(im,(x,1180),im)
    page.save(p)
if __name__=='__main__': study()
