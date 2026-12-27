"""Check the rendered view from the game against the design at the same scale."""
from study import *
def compare():
    page=Image.new('RGB',(1470,1080),paper(204))
    design=Image.open('concept.png').convert('RGB').crop((1010,0,1490,1024))
    page.paste(design,(0,0))
    for x,key,ang in [(726,'stand',180),(1210,'ready 2',167)]:
        pose(key)
        if key!='stand':belt(M[list(keys).index(key)])
        im=studio.view(476,1030,ang,11,1.89,aa=2)
        place(page,im,x,0)
    for x,label in [(240,'CONCEPT'),(726,'STAND'),(1210,'READY  /  WITH FLASK')]:
        text(page,label,x,1054)
    page.save('tmp/beside.png')
    page=Image.new('RGB',(1180,320),paper(124))
    page.paste(design.resize((123,263),Image.Resampling.LANCZOS),(11,23))
    for j,(key,angle) in enumerate([('stand',180),('ready 2',180),('run 2',180),('run 4',166),('heavy 4',156),('pole-walk 2',170)]):
        pose(key)
        if key!='stand':belt(M[list(keys).index(key)])
        im=studio.view(190,320,angle,19,5*27/46,(0,.94,0),aa=3,distance=5)
        place(page,im,215+j*172,0)
    page.save('tmp/beside5.png')
if __name__=='__main__':compare()
