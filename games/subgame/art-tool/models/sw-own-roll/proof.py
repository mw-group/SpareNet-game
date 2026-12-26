from show import *
from roll import output,tools
from sheet import make_sheet
from measurements import report
result=File(output)
for n in names:
    strips=[strip(result,n+'-roll',camera(az,el),tools[n],w=305,h=269,cols=6,ss=2) for az,el in [(90,1),(0,3),(147,13)]]
    stack(strips).save('tmp/'+n+'.png')
    print('review',n)

# Game-distance rear camera, 5 m from the roll at pelvis height plus 0.65 m.
def rear_strip(n):
    im=Image.new('RGB',(1656,150))
    camera_pos=v(0,-5,1.5)
    view=camera(180,8)
    for i,t in enumerate(np.linspace(0,18.6,12)):
        obs=layers(result,result.pose(n+'-roll',t),tools[n])
        row=[]
        for points,F,U,T in obs:
            q=(points-camera_pos)@view.T
            q[:,:2]*=-5/q[:,2,None]
            q[:,1]-=.8
            row.append((q,F,U,T))
        thumb=render(row,I,138,150,zoom=46,base=.80,ss=3)
        im.paste(thumb,(138*i,0))
    return im
stack([rear_strip(n) for n in names]).save('tmp/game.png')
make_sheet(result)
report(result)
