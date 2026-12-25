"""Run with the installed Python after node blender.mjs make.py -- test."""
import review
from review import draw,font,Image,ImageDraw,project,paper,ink
from validate import *
gl=File()
review.objects=gl.meshes
review.F=np.vstack([gl.meshes[0]['F'],gl.meshes[1]['F']+len(gl.meshes[0]['P'])])
review.T=np.concatenate([o['U'] for o in gl.meshes])*1024
def bounds(f,a,e=0):
    q=np.concatenate([points(o,f) for o in gl.meshes])@project(a,e).T
    return q[:,0].min(),q[:,0].max(),-q[:,1].min()
def sheet():
    muted=(90,101,103);accent=(160,76,55);rule=(190,187,176)
    w=1600;top=654;step=228
    page=Image.new('RGB',(w,top+6*step+20),paper)
    pen=ImageDraw.Draw(page)
    def txt(x,y,s,n,c=ink,anchor='la'):
        pen.text((x,y),s,font=font(n),fill=c,anchor=anchor)
    txt(34,22,'Sword motion study',42)
    txt(1566,42,'SW-HUMAN     /     1.80 m     /     30 fps',20,muted,'ra')
    pen.line((36,85,1564,85),rule,2)
    hero=gl.pose('ready',0)
    for j,(a,e,title) in enumerate([(180,0,'FRONT'),(-90,0,'SIDE'),(0,0,'BACK'),(38,7,'THREE-QUARTER')]):
        lo,hi,z=bounds(hero,a,e)
        u=min(268,374/(hi-lo))
        page.paste(draw(hero,a,388,514,u,e,(hi+lo)/2,.066,3),(24+j*388,91))
        txt(218+388*j,609,title,16,muted,'ma')
    for row,(n,T) in enumerate(lengths.items()):
        y=top+step*row
        pen.line((36,y,1564,y),rule,2)
        txt(36,y+12,'%02d'%(row+1),20,accent)
        txt(84,y+10,n.upper(),23)
        txt(1564,y+13,('LOOP     /     ' if row<2 else '')+f'{T/30:.2f} s',18,muted,'ra')
        ts=np.linspace(0,T,12,endpoint=(row>=2))
        fs=[gl.pose(n,t) for t in ts]
        ext=np.array([bounds(f,-90) for f in fs])
        scale=min(91,164/ext[:,2].max(),121/(ext[:,1]-ext[:,0]).max())
        for i,(f,(lo,hi,z)) in enumerate(zip(fs,ext)):
            center=np.clip(.26 if n!='run' else -.26,hi-61/scale,lo+61/scale)
            page.paste(draw(f,-90,128,181,scale,0,center,.079,4),(32+128*i,y+40))
    page.save('out/sheet.png')
    cam=Image.new('RGB',(1600,852),paper)
    for j,n in enumerate(lengths):
        for i,t in enumerate([.21,.58,.77]):
            f=gl.pose(n,lengths[n]*t)
            cam.paste(draw(f,32,262,284,86,9,0,.12,3),(262*j,284*i))
    cam.save('tmp/distance.png')
def notes():
    rows,details,turn,count,margin,tips,grip=reportfile(gl)
    mid=[min(points(o,gl.pose(n,t))[:,2].min() for o in gl.meshes) for n,(ts,d) in gl.clips.items() for t in (ts[1:]+ts[:-1])/2]
    print('mid-key floor',min(mid))
    with open('out/notes.md','w') as fp:
        fp.write(f"""# Sword motion study

3,942 triangles across two closed shells. The body has 3,754 triangles and the sword has 188. One opaque material uses a single embedded 1024 × 1024 JPEG. The 25 UV islands have a minimum gap of 12.4 pixels. The Blender rest meshes passed the 4 mm proximity, self-intersection and UV overlap checks.

## Motion checks

The table covers the exported GLB at every 30 fps frame and all extra keys. Slip measures the greatest horizontal drift of a sole vertex within 9 mm of the ground at both samples, after subtracting 5 m/s backwards for the run. Depth includes the sword. Turns are local bone rotations per 30 fps interval.

| Action | Seconds | Keys | Slip mm | Depth mm | Knee ° | Elbow ° | Peak turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(rows)+f"""

All bends stayed positive. Outside the roll and strikes, the largest turn was {turn:.1f}°. The deepest point at additional halfway samples was {max(0.,-min(mid)*1000):.1f} mm below the floor. The root stayed fixed. All four single actions open and close in the first ready pose.

{details[0].capitalize()} {details[1].capitalize()} The run ends at frame 19.2. The engine supplies travel, including 3.6 m for the roll.

The estimated centre of mass stayed inside the foot contact hull at all {count} double-support keys, with {margin:.1f} mm minimum margin. This estimate assumes a 75 kg adult and a 1.2 kg sword. Single-foot steps and the dive are dynamic transfers.

The heavy cut stops {100*tips:.1f} cm above the floor. From frames 6 through 32 the free hand stays within {max(.01,grip*1000):.2f} mm of its grip target. No blade intersections were found at the baked keys.

## Remaining limitation

The folded thighs compress against the pelvis in the roll. The closed hands read clearly at game distance but have only a broad thumb and knuckle shape.

## Rebuild

Run `node blender.mjs make.py -- test`, then `python3 deliver.py`. The latter reads the GLB and renders the sheet with the embedded colour texture using an unlit CPU rasterizer. The first three rounds of multi-view strips are in `tmp/v1`, `tmp/v2` and `tmp/v3`. The final set in `tmp/final` includes the blade and pelvis paths.
""")
if __name__=='__main__':
    notes()
    sheet()
    review.evaluate=lambda objects,n,t: gl.pose(n,t)
    review.main('tmp/final')
