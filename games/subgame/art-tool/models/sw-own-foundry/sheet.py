from strips import *
from choreography import steps,dist
from functools import lru_cache
from pathlib import Path
@lru_cache(None)
def face(size):return ImageFont.load_default(size=size)
ink=(23,34,42);paper=(243,239,222);jade=(144,220,207);amber=(255,183,102);silver=(184,198,203)
field=(57,72,84)
def txt(draw,xy,st,size,fill=paper,anchor='lm',strong=False):
    draw.text(xy,st,font=face(size),fill=fill,anchor=anchor,stroke_width=int(strong),stroke_fill=fill)
def sheet(gl):
    canvas=Image.new('RGB',(1600,2460),ink);draw=ImageDraw.Draw(canvas)
    txt(draw,(32,51),'Foundry',59,paper,strong=True)
    txt(draw,(315,55),'HEAVY ATTACKS',22,jade,strong=True)
    txt(draw,(580,55),'04   /   30 fps',19,silver)
    txt(draw,(1196,55),'IRON LADLE',16,amber,'rm')
    lad=[(m,m['P']@shaftForHeader().T) for m in weps[0].meshes]
    canvas.paste(strip([lad],90,29,346,87,ink,aa=4),(1222,8))
    first=gl.pose(names[0],0.)
    for j,(angle_,elev,label) in enumerate([(0,3,'FRONT'),(90,3,'SIDE'),(180,3,'BACK'),(133,9,'THREE QUARTERS')]):
        x=400*j
        block=strip([frame(first,0,0)],angle_,elev,400,308,tuple(c+4*(j%2) for c in field),aa=4)
        canvas.paste(block,(x,103))
        txt(draw,(x+200,432),label,16,silver,'mm')
    # Two matched camera strips per clip. All frames use their original skin and atlas.
    for i,name in enumerate(names):
        y=456+403*i
        draw.line((24,y,1576,y),fill=(64,79,89),width=1)
        txt(draw,(29,y+32),f'0{i+1}',21,amber,strong=True)
        txt(draw,(89,y+31),name,27,paper,strong=True)
        txt(draw,(409,y+32),f'{ends[i]:.2f} s',20,silver)
        movement='In place' if i<2 else f'+{steps[i][2]:.2f} m'
        txt(draw,(531,y+32),movement,18,silver)
        cue=['Hold  0.36 - 0.50','Hold  0.46 - 0.60','Hold  0.44 - 0.60','Hold  0.22 - 0.34     Stick  0.60 - 0.76'][i]
        txt(draw,(1198,y+32),cue,18,jade,'rm')
        cue2=['Hit  0.62 - 0.78','Plant  0.72 - 0.84','Hit  0.92 - 1.04','Hit  0.50 - 0.60   /   0.78 - 0.84'][i]
        txt(draw,(1568,y+32),cue2,18,amber,'rm')
        ts=np.linspace(0,ends[i],12)
        fs=[frame(gl.pose(name,t),i,t) for t in ts]
        for j,(ca,el,label) in enumerate([(90,3,'SIDE'),(151,13,'REAR')]):
            h=147 if j==0 else 159
            py=y+63+148*j
            row=strip(fs,ca,el,126,h,tuple(c-4*j for c in field),aa=4,fit=True,grid=j==0)
            canvas.paste(row,(72,py))
            txt(draw,(35,py+h//2),label,14,silver,'mm')
        for j,t in enumerate(ts):
            cx=135+j*126
            txt(draw,(cx,y+385),f'{t:.2f}',14,silver,'mm')
        # Event lengths share the time scale of the columns above.
        start=135;end=1521
        draw.line((start,y+370,end,y+370),fill=(71,88,99),width=2)
        for a,b,colour in [(*stops[i],jade),(*hits[i],amber)]+([(.60,.76,jade),(.78,.84,amber)] if i==3 else []):
            draw.line((start+(end-start)*a/ends[i],y+370,start+(end-start)*b/ends[i],y+370),fill=colour,width=4)
    y=2069
    draw.line((24,y,1576,y),fill=(64,79,89),width=1)
    for i,(t,ca,el,word) in enumerate([(.69,124,14,'POUR'),(.72,115,5,'PLANT'),(.96,156,9,'CUT'),(.8,77,8,'SECOND HIT')]):
        x=i*400
        txt(draw,(x+23,y+32),word,18,amber,strong=True)
        txt(draw,(x+371,y+32),f'{t:.2f} s',18,silver,'rm')
        block=strip([frame(gl.pose(names[i],t),i,t)],ca,el,400,306,tuple(c+4*(i%2) for c in field),aa=4)
        canvas.paste(block,(x,y+61))
    canvas.save('out/sheet.png',optimize=True)
    canvas.resize((960,1476),Image.Resampling.LANCZOS).save('tmp/page.jpg',quality=94)
def shaftForHeader():return pitch(-6)
if __name__=='__main__':
    gl=File('out/sw-own-foundry.glb')
    review(gl,sys.argv[1] if len(sys.argv)>1 else 'proof')
    sheet(gl)
def paths(gl):
    # Side and overhead tool paths in root space, colored by hit window.
    canvas=Image.new('RGB',(1600,736),ink);draw=ImageDraw.Draw(canvas)
    for i,n in enumerate(names):
        ts=np.linspace(0,.72 if i==1 else ends[i],245)
        pp=[]
        for t in ts:
            f=gl.pose(n,t)
            pp.append(f.pos('gripR')+mount(f)@[(0,1.3,0),(0,-.45,0),(0,1.45,.11),(0,.4,.13)][i])
        pp=np.array(pp)
        txt(draw,(400*i+14,30),n,22,strong=True)
        for j,(u,w) in enumerate([(1,2),(0,1)]):
            ps=pp[:,[u,w]]*[1,-1]
            center=(ps.max(0)+ps.min(0))*.5
            zoom=min(348/max(.1,np.ptp(ps[:,0])),275/max(.1,np.ptp(ps[:,1])))
            ps=(ps-center)*zoom+[400*i+200,j*345+215]
            txt(draw,(400*i+14,69+j*346),['SIDE','PLAN'][j],14,silver)
            for a,b,t in zip(ps,ps[1:],ts[1:]):
                flash=(hits[i][0]<=t<=hits[i][1]) or (i==3 and .78<=t<=.84) or (i==1 and t>.69)
                draw.line([tuple(a),tuple(b)],fill=amber if flash else (118,151,166),width=4 if flash else 2)
            for x,y in ps[::6]:
                draw.ellipse((x-2,y-2,x+2,y+2),fill=paper)
    canvas.save('tmp/paths.png')
if __name__=='__main__':paths(gl)
