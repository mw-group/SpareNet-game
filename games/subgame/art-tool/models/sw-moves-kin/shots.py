"""Film strips and contact sheet from the decoded GLB, using the reference unlit renderer."""
from export_moves import *
import proof,blf,imbuf
from verify import loadmeshes
from math import atan
paper=(227,218,199);buff=(208,196,174);dark=(37,33,33);wine=(125,45,33)
warning=[('6-ring',.718),('6-ringback',.59),('6-close',.467),('6-count2-0',.224),('6-count2-0',2.64),('fling-lead',.682)]
def init(m,t):
    global ms,tex,game,table
    ms=m;tex=t;game=Game()
    table=loadmeshes(*read('refs/sw-table.glb'))
def figure(name,t,head=0,sk=False):
    f=game.at(name,[t])
    return proof.batch(ms,frame(f,0),head,sk)
def place(items,a,R):
    return [(p@R.T+a,uv) for p,uv in items]
def circle(n,act,t):
    a=pi/n;r=.75/sin(a)
    all=place(proof.batch(table),O,rot(Z,a-pi/6))
    for i in range(n):
        role=act+('-'+str(i) if act=='count2' else '')
        R=rot(Z,2*i*a)
        all+=place(figure(str(n)+'-'+role,t,i%3,i%3==1),-r*R[:,1],R)
    return all
def line(t):
    return sum([place(figure('fling-'+role,t,i,i==1),*c.stage(t,i)) for i,role in enumerate(c.roles)],[])
def fitted(items,w,h,bg=paper,az=0,el=0,ss=2,black=False,pad=.93):
    R=rot(Z,rad(az))@rot(X,-rad(el))
    v=np.concatenate([q for q,uv in items]).reshape(-1,3)@R
    ctr=(v.max(0)+v.min(0))*.5
    size=np.ptp(v,axis=0)
    return proof.draw(items,tex*0 if black else tex,w,h,bg,ctr=R@ctr,scale=max(size[2],size[0]*h/w)/pad,az=az,el=el,ss=ss)
def warnings(w=258,h=264,n=6):
    return np.hstack([fitted(figure(str(n)+name[1:] if name[0]=='6' else name,t),w,h,bg=(240,234,218),black=True,pad=.84) for name,t in warning])
def render(take=1):
    proof.save(np.vstack([warnings(n=n) for n in (6,3)]),f'tmp/warning{take}.png')
    cards=[]
    for name,ts,angles,sk in [('3-die',[2.15,2.48,2.9,3.29,3.52,4.],[16,84,36],False),
                               ('3-die',[2.15,2.48,2.9,3.29,3.52,4.],[56],True),
                               ('3-ring',[.69,.93,1.071,1.27,1.65,1.72],[12,65],True)]:
        for az in angles:
            cards.append(np.hstack([fitted(figure(name,t,int(sk),sk),302,243,az=az,el=10) for t in ts]))
    proof.save(np.vstack(cards),f'tmp/crit{take}.png')
    proof.save(np.vstack([np.hstack([fitted(line(t),758,318,az=12,el=15) for t in ts]) for ts in [(.60,.829),(.911,1.03),(1.257,1.575)]]),f'tmp/whip{take}.png')
def triple(name,w=212,h=240,sk=False):
    L=c.clips[name];t=np.linspace(0,L,12)
    things=[figure(name,x,int(sk),sk) for x in t]
    rows=[]
    # Camera at the back of a 1.8 m player's shoulder, with 2.5 m clearance ahead.
    for az,el,d in [(0,0,0),(90,0,0),(-6,24,4.05)]:
        scale,ctr=2.15,V(0,0,.897)
        if name=='fling-lead':scale=2.79;ctr=V(0,0,.91)
        if d:scale*=1.16
        rows.append(np.hstack([proof.draw(it,tex,w,h,paper if az!=90 else buff,ctr=ctr,scale=scale,el=el,az=az,dist=d,ss=1) for it in things]))
    proof.save(np.vstack(rows),'tmp/strip-'+name+'.png')
# Stack 8-bit strips incrementally. Composite text in Blender's image buffer.
import zlib,struct
def savePNG(path,rows):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    height=sum(r.shape[0] for r in rows)
    with open(path,'wb') as out:
        out.write(b'\x89PNG\r\n\x1a\n')
        out.write(chunk(b'IHDR',struct.pack('>2I5B',rows[0].shape[1],height,8,2,0,0,0)))
        out.write(chunk(b'sRGB',b'\0'))
        compressor=zlib.compressobj(5)
        for r in rows:
            scan=np.zeros((len(r),1+r.shape[1]*3),dtype='u1')
            b=r.reshape(len(r),-1)
            scan[:,0]=1;scan[:,1:]=b
            scan[:,4:]-=b[:,:-3]
            data=compressor.compress(scan.tobytes())
            if data:out.write(chunk(b'IDAT',data))
        out.write(chunk(b'IDAT',compressor.flush()))
        out.write(chunk(b'IEND',b''))
def typeblock(pix,labels):
    path=os.path.abspath('tmp/letter.png')
    savePNG(path,[pix])
    ib=imbuf.load(path)
    with blf.bind_imbuf(0,ib):
        for string,x,y,sz,col,align in labels:
            blf.size(0,sz)
            blf.color(0,*[float(j)/255 for j in col],1.)
            xpos=x-blf.dimensions(0,string)[0]*align
            blf.position(0,xpos,ib.size[1]-y,0)
            blf.draw_buffer(0,string)
    imbuf.write(ib,filepath=path)
    im=bpy.data.images.load(path,check_existing=False)
    w,h=im.size;buf=np.empty(w*h*4,'f')
    im.pixels.foreach_get(buf);bpy.data.images.remove(im)
    return np.ascontiguousarray((buf.reshape(h,w,4)[::-1,:,:3]*255+.5).astype('u1'))
cream=(240,234,218)
cinnabar=(172,66,44)
brass=(218,167,111)
graphite=(54,49,46)
def field(height,color=paper,width=1600):
    a=np.empty((height,width,3),'u1');a[:]=color;return a
def opener():
    labels=[]
    def add(*txt):labels.append(txt)
    block=field(1196,dark)
    add("THE HOUSEHOLD",29,67,48,cream,0)
    add("SECOND SHAPE    /    THE RING",517,64,19,brass,0)
    add("SW    /    KIN",1568,39,17,cream,1)
    add("62   ACTIONS       ·       19   BONES       ·       30   FPS",1568,68,16,cream,1)
    block[92:96]=cinnabar
    x=0
    for i,(a,w,col) in enumerate([(0,431,cream),(90,275,paper),(180,431,cream),(-38,463,paper)]):
        h=449
        fig=figure('6-close',0,0,False)
        block[96:96+h,x:x+w]=proof.draw(fig,tex,w,h,col,az=a,el=1,scale=1.996,ctr=(0 if i in (0,2) else .08 if i==1 else .12,0,.835),ss=3)
        add(['FRONT','PROFILE','BACK','THREE QUARTERS'][i],x+w/2,533,14,dark,.5)
        x+=w
    # One long composition and two small windows, from the periphery of the circle.
    block[545:880,:801]=fitted(line(.975),801,335,bg=(181,158,132),az=31,el=21,ss=3,pad=.928)
    block[545:880,801:1135]=fitted(figure('3-die',3.99,2),334,335,bg=(128,117,103),az=53,el=14,pad=.865,ss=3)
    # 1.8 m traveller 2.5 m in front. Camera 1.12 m behind, 0.73 m above the head.
    ctr=(0,-.51,.8);depth=1.5+2.5+1.12+ctr[1]
    el=np.degrees(atan((2.53-ctr[2])/depth))
    block[545:880,1135:]=proof.draw(circle(6,'relink',.389),tex,465,335,bg=paper,ctr=ctr,scale=3.73,az=-6,el=el,dist=np.hypot(depth,2.53-ctr[2]),ss=2)
    for x,s in [(23,'01     /     FLING     ·     0.975 s'),(822,'02     /     SLEEP'),(1155,'03     /     PLAYER VIEW     ·     2.5 m')]:
        add(s,x,909,15,cream,0)
    block[925:]=cream
    block[925:1159,26:1574]=warnings(h=234)
    for i,text in enumerate(['RING','RINGBACK','CLOSE','COUNT   /   STAMP','COUNT   /   SILENCE','FLING']):
        add(text,155+i*258,1177,15,wine,.5)
    return typeblock(block,labels)
def chapter(left,right):
    b=field(56,dark)
    b[:,0:8]=cinnabar
    return typeblock(b,[(left,24,36,21,cream,0),(right,1577,35,16,brass,1)])
def actioncard(name,idx,n):
    role=name.split('-')[1]
    L=c.clips[name]
    head={'6':0,'5':1,'4':2,'3':0}.get(name[0],c.roles.index(role) if role in c.roles else 0)
    if role=='count2':head=int(name[-1])%3
    if role=='die':head=2
    width=120;height=150
    col=[(227,218,201),(240,234,220)][idx%2]
    bg=[(71,63,58),(61,55,51)][idx%2]
    b=field(height,bg);labels=[]
    labels.append((name,16,51,19,cream,0))
    labels.append((f'{L:.2f} s     /     {round(L*30)} f',16,79,14,brass,0))
    az={'lead':78,'link':9,'hold':-11,'ring':-13,'ringback':13,'die':32,'open':26,
        'killed':42,'rise':-33,'close':35,'relink':(-16 if name.endswith('L') else 16),
        'hurt':-7,'count2':-8}[role]
    el=6 if role not in ('open','die') else 12
    scale={'lead':3.01,'open':1.813 if n!='6' else 1.946,'killed':2.04,'relink':2.18,
           'close':2.136,'hold':2.172,'link':2.39}.get(role,2.106)
    ctr=V(0,0,.69 if role in ('open','killed') else .936 if role=='relink' else .862)
    ts=np.linspace(0,L,12)
    all=[figure(name,t,head,head==1) for t in ts]
    R=rot(Z,rad(az))@rot(X,-rad(el))
    pts=np.concatenate([q for it in all for q,uv in it]).reshape(-1,3)@R
    lower=pts.min(0);upper=pts.max(0)
    # Lock the floor and the projection over the entire take.
    center=ctr@R
    center[0]=(lower[0]+upper[0])*.5
    scale=max(scale,(upper[0]-lower[0])*height/width*1.059,(upper[2]-lower[2])*1.112)
    center[2]=np.clip(center[2],upper[2]-.445*scale,lower[2]+.445*scale)
    hit={'ring':(.95,1.6),'ringback':(.8,1.35),'close':(1.15,1.30),'count2':(3.,3.16),
           'lead':(.80,1.02),'link':(.80,1.02),'hold':(.80,1.02),'killed':(.60,1.05)}.get(role)
    if hit:
        labels.append((f'{hit[0]:.2f} – {hit[1]:.2f}',16,116,14,cream,0))
        b[96:99,16:41]=(220,107,78)
    else:
        labels.append(('A B C'.split()[head]+'    /    '+('SKIRT' if head==1 else 'COAT'),16,116,13,buff,0))
    for i,it in enumerate(all):
        x=160+width*i
        b[:,x:x+width]=proof.draw(it,tex,width,height,col,ctr=R@center,scale=scale,az=az,el=el,ss=2)
        b[height-7:height,x+59:x+61]=(167,157,143)
    if hit:
        a,z=[round(220+1320*t/L) for t in hit]
        b[-6:,a:z]=cinnabar
    if role=='count2':
        x=round(220+1320*.35*(1+int(name[-1]))/L)
        b[-10:,x-4:x+4]=graphite
    return typeblock(b,labels)
def atlas(sample=False):
    rows=[opener()]
    groups=[('6','SIX'),('5','FIVE'),('4','FOUR'),('3','THREE'),('f','THE OPEN CHAIN'),('d','THE LAST THREE')]
    for n,title in groups:
        names=[name for name in c.clips if (name.startswith(n) and name!='3-die') or (n=='d' and name=='3-die')]
        rows.append(chapter(title,'12 EVEN SAMPLES     /     RED   HIT     ·     BLACK   STAMP' if n=='6' else f'{len(names):02d}   ACTION'+('S' if len(names)>1 else '')))
        for i,name in enumerate(names):
            rows.append(actioncard(name,i,n))
            if sample and i==2:break
        if sample:break
        print('sheet',title,flush=True)
    rows.append(chapter('THE HOUSEHOLD','SW-MOVES-KIN     /     UNLIT'))
    savePNG('tmp/proof.png' if sample else 'out/sheet.png',rows)
