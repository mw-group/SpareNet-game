from proof import *
def turn(path='tmp/new.png'):
    canvas=Image.new('RGB',(1760,905),(185,181,175))
    for i,(a,e) in enumerate([(0,4),(90,4),(180,5),(-140,16)]):
        scene()
        img=studio.view(440,905,a,e,1.94,aa=2)
        canvas.paste(img,(440*i,0),img)
    canvas.save(path)
def shoulders():
    scene()
    page=Image.new('RGB',(1600,1140),(155,152,147))
    for j,(a,e) in enumerate([(180,24),(0,16),(125,5),(90,28)]):
        im=studio.view(800,570,a,e,.644,(0,1.493,0),aa=2)
        place(page,im,400+j%2*800,j//2*570)
    page.save('tmp/top.png')
if __name__=='__main__':
    turn();shoulders()
    views('tmp/fitting.png',[(str(names[i]),i%8,a) for i,a in [(114,126),(1429,54),(1057,25),(1201,140),(872,-140),(1413,12),(820,-10),(162,137),(234,-150),(1138,120),(17,-30),(1456,50)]],4,375,375)

def compare():
    scene()
    pg=Image.new('RGB',(1360,790),(199,195,187))
    # Compare elevation, distance, neutral and black. Same 5 m perspective
    # as the value strip on the final board.
    for i,(ang,el) in enumerate([(180,4),(180,20)]):
        im=studio.view(380,790,ang,el,2.035,distance=5 if i else None,aa=2)
        place(pg,im,190+382*i,0)
    study=Image.open('concept.png').convert('RGB').crop((1085,0,1640,887)).resize((494,790),Image.Resampling.LANCZOS)
    pg.paste(study,(794,0))
    pg.save('tmp/drawing.png')
    pg=Image.new('RGB',(1572,325),(131,129,128))
    for i,bg in enumerate([(131,129,128),(0,0,0),(243,239,232)]):
        pg.paste(bg,(524*i,0,524*(i+1),325))
        for j,(k,n,b) in enumerate([(None,0,180),('run',4,169),('ready',1,158)]):
            scene(k,n);im=studio.view(174,309,b,20,2.5,(0,.924,0),distance=5,aa=3)
            place(pg,im,524*i+87+j*174,10)
    pg.save('tmp/play.png')
