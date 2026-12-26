from teststrip import *
def review(gl,index):
    setup(gl)
    for k,names in enumerate([blows[:3],blows[3:6],blows[6:]+['toss'],loops[:5],loops[5:]]):
        view(names,'r%d-%d'%(index,k),w=213,h=268,gl=gl)
        a=Image.open('tmp/r%d-%d.png'%(index,k))
        a.thumbnail((1332,1960))
        a.save('tmp/r%d-%d-small.png'%(index,k))
    names=blows+['jog']
    im=Image.new('RGB',(125*12,135*len(names)))
    for i,n in enumerate(names):
        for j,t in enumerate(np.linspace(0,duration[n],12)):
            im.paste(frame(gl,gl.pose('axe-'+n,t),125,135,59,0,5,weapon=False,black=True),(j*125,i*135))
        ImageDraw.Draw(im).text((4,i*135+3),n,fill='#8b3831')
    im.save('tmp/sil%d.png'%index)
if __name__=='__main__':review(Glb('out/sw-moves-axe.glb'),int(sys.argv[1]))
