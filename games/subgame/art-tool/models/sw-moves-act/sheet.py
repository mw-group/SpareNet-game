"""Flat orthographic contact sheet, using the exported GLB as the only image source."""
from camera import *
from drape import *
import json
S=3
paper=(21,31,41); lighter=(25,37,48); band=(17,26,35)
ink=(246,240,222); sub=(161,184,200)
gold=(236,177,107)
line=(58,77,89)
def panel(h,c):
    return Image.new('RGB',(1600*S,h*S),c)
def label(im,x,y,string,sz,color,b=0,anchor='ls',spacing=0):
    d=ImageDraw.Draw(im)
    font=ImageFont.load_default(size=round(sz*S))
    if spacing:
        for s in string:
            d.text((x*S,y*S),s,color,font=font,stroke_width=b,anchor=anchor)
            x+=d.textlength(s,font=font)/S+spacing
    else:d.text((x*S,y*S),string,color,font=font,stroke_width=b,anchor=anchor)
def bar(im,x1,x2,y,color,h=1):
    ImageDraw.Draw(im).rectangle((round(x1*S),round(y*S),round(x2*S),round((y+h)*S)-1),fill=color)
def header(cam):
    h=238
    im=panel(h,band)
    label(im,44,54,'SW   /   CHARACTER ANIMATION',15,gold,1,spacing=2.35)
    label(im,41,131,'Sword actions',73,ink,3)
    label(im,45,180,'14 motions     /     30 fps     /     12 samples per motion',21,sub)
    p=cam.world(cam.a.pose('roll',0))
    for i,(name,tx,offset) in enumerate([('front','FRONT',0),('side','SIDE',-23),('back','BACK',-2),('rear','REAR  3/4',-13)]):
        cx=912+i*177;floor=183
        bar(im,cx-74,cx+74,floor,line,1)
        cam.draw(im,p,project(*views[name]),((cx+offset)*S,(floor-(5 if name=='rear' else 0))*S),91*S)
        label(im,cx,210,tx,13,sub,1,'ms')
    bar(im,43,1557,h-2,line,1)
    return im
def strip(cam,n,i):
    t=lengths[n]
    poses=[cam.a.pose(n,t0) for t0 in np.linspace(0,t,12)]
    pts=[cam.world(f) for f in poses]
    cap=max(x[:,2].max() for x in pts)
    scale=min(75, (1510-12*11)/sum(np.ptp(x[:,1]) for x in pts))
    H=round(max(135,cap*scale+9))
    h=H+67
    im=panel(h,paper if i%2==0 else lighter)
    y=h-17
    label(im,43,33,'%02d'%(i+1),17,gold,1)
    label(im,91,34,n,25,ink,1)
    label(im,1557,33,'%.2f s'%duration[n],19,ink,1,anchor='rs')
    if n in steps:
        dy,dt=steps[n]
        label(im,1440,32,'%.1f m %s'%(abs(dy),'back' if dy<0 else 'forward'),17,sub,anchor='rs')
    bar(im,43,1557,y,line,1)
    # Keep a constant projection scale across a row. Redistribute whitespace
    # only when the weapon silhouette needs extra room.
    M=project(*views['side'])
    lo=np.array([p[:,1].min() for p in pts])*scale
    hi=np.array([p[:,1].max() for p in pts])*scale
    dx=np.arange(12)*126+103
    centered=dx-(hi+lo)/2
    origins=mix(dx-20,centered,.58)
    for k in range(20):
        origins[0]=max(origins[0],47-lo[0])
        for j in range(1,12):
            origins[j]=max(origins[j],origins[j-1]+hi[j-1]-lo[j]+11)
        origins[-1]=min(origins[-1],1553-hi[-1])
        for j in reversed(range(11)):
            origins[j]=min(origins[j],origins[j+1]+lo[j+1]-hi[j]-11)
    for j,(p,f) in enumerate(zip(pts,poses)):
        x=origins[j]
        # Small contact shadow communicates clearance without shading the model.
        d=ImageDraw.Draw(im)
        foot=p[:len(cam.a.meshes[0]['P'])]
        fw=foot[foot[:,2]<.031]
        if len(fw):
            for seg in np.split(np.sort(fw[:,1]),np.where(np.diff(np.sort(fw[:,1]))>.14)[0]+1):
                d.ellipse(((x+seg.min()*scale-5)*S,(y-1.7)*S,(x+seg.max()*scale+5)*S,(y+2.7)*S),fill=(10,18,25))
        cam.draw(im,p,M,(x*S,y*S),scale*S)
    return im
def render():
    add_cloth();a=Asset('out/sw-moves-act.glb')
    cam=Camera(a)
    rows=[]
    def add(img):
        rows.append(img.resize((1600,img.height//S),Image.Resampling.LANCZOS))
    add(header(cam))
    for i,name in enumerate(duration):add(strip(cam,name,i))
    atlas=Image.new('RGB',(1600,sum(row.height for row in rows)))
    y=0
    for im in rows:
        atlas.paste(im,(0,y));y+=im.height
    atlas.save('out/sheet.png')
    print('Sheet dimensions',atlas.size)
if __name__=='__main__':
    render()
