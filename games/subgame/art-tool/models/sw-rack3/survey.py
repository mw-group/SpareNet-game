from PIL import Image, ImageDraw
import numpy as np
import timber,math
def silhouette(m,az,el,res):
    a,b=np.radians([az,el])
    cross=np.array([[math.cos(a),math.sin(a),0],[-math.sin(a)*math.sin(b),math.cos(a)*math.sin(b),math.cos(b)]])
    points=((m.points-[0,0,2.45])@cross.T*res+[res*5,res*5]).round().astype(int)
    img=Image.new('1',(10*res,10*res),0)
    draw=ImageDraw.Draw(img)
    for t in points[m.faces]:
        draw.polygon(t.ravel().tolist(),fill=1)
    return np.array(img)
def scan(near,far,res=90):
    angles=[-75,-55,-35,-15,0,15,35,55,75,90]
    print('   ','  '.join('%3d'%v for v in angles))
    for el in (-90,-45,-20,-12,-6,-3,0,3,6,12,20,45,90):
        line=[]
        for az in angles:
            a,b=[silhouette(m,az,el,res) for m in (near,far)]
            hit=(a&b).sum()/(a|b).sum()
            line.append(round(hit*100,1))
        print('%3d'%el,' '.join('%4.1f'%v for v in line))
if __name__=='__main__': scan(timber.near(),timber.far())
