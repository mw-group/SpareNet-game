from moves import *
from verify import Glb,Image
from PIL import ImageDraw,ImageFont
import verify
book=Glb('refs/sw-miscast.glb')
data=book.data
def author(n,t):
    return action(n,t)
def sample(n,t):return skin(data,author(n,t))
def group(n):
    for a in ['tip','fore','arm','shin','leg']:
        if n.startswith(a):return ('wing' if a in ['tip','fore','arm'] else 'foot')+n[-1]
    return n
tags=np.array([group(list(bind)[j]) for j in np.argmax(data[1],axis=1)])
def review(names,fn,angles=[(0,6),(89,5),(0,32)],sz=176):
    sheet=[]
    for n in names:
        poses=[sample(n,t) for t in np.linspace(0,TIMES[n],12)]
        print(n)
        for a,e in angles:
            Q=eyes(a,e)
            lo,hi=np.array([op(np.vstack(poses)@Q.T,axis=0) for op in (np.min,np.max)])
            ctr=Q.T@((hi+lo)*.5);ppm=min((sz-10)/(hi[0]-lo[0]),(sz-14)/(hi[1]-lo[1]))
            sheet.append(np.hstack([flat(P,*data[2:],book.tex,(sz,sz),a,e,ctr,ppm,bg=193 if len(sheet)%2 else 209,aa=2) for P in poses]))
    Image.fromarray(np.vstack(sheet)).save('tmp/'+fn+'.png')
def black(fn,names=WINDOWS):
    frames=[]
    for n in names:
        P=sample(n,WINDOWS[n][0])
        print(n,np.round([P.min(0),P.max(0)],3))
        frames.append(np.vstack([flat(P,*data[2:],np.zeros_like(book.tex),(248,258),a,e,bg=237,aa=3) for a,e in [(0,16),(90,4),(25,28)]]))
    Image.fromarray(np.hstack(frames)).save('tmp/'+fn+'.png')
def tests(names,sampling=30):
    for n in names:
        heat={};last=None;angles={};jumps={};speeds={}
        for t in np.linspace(0,TIMES[n],round(TIMES[n]*sampling)+1):
            f=author(n,t);P=skin(data,f)
            for g in np.unique(tags[P[:,2]<-.009]):
                z=P[tags==g,2].min()
                if g not in heat or z<heat[g][0]:heat[g]=(round(float(z),3),round(float(t),3))
            for k in SIDES:
                for a,b in [('arm','fore'),('fore','tip'),('leg','shin')]:
                    z=np.degrees(np.arccos(np.clip(unit(f[a+k][1][:,1])@unit(f[b+k][1][:,1]),-1,1)))
                    if a not in angles or z>angles[a][0]:angles[a]=(round(float(z),1),round(float(t),3),k)
                for part in ['tip','shin']:
                    if last:
                        speed=np.linalg.norm(tail(f,part+k)-tail(last,part+k)-Y*(travel(n,t)-travel(n,lt)))/(t-lt)
                        p=part+k
                        if p not in speeds or speed>speeds[p][0]:speeds[p]=(round(float(speed),2),round(float((t+lt)*.5),3))
            if last:
                for b,(p,R) in f.items():
                    B=last[b][1]
                    z=np.degrees(np.arccos(np.clip(((R/np.linalg.norm(R,axis=0)*B/np.linalg.norm(B,axis=0)).sum()-1)/2,-1,1)))
                    if z>60 and (b not in jumps or z>jumps[b][0]):jumps[b]=(round(float(z),1),round(float(t),3))
            last=f;lt=t
        print(n,'floor',heat,'bend',angles,'\nfast',speeds,'\nrot jumps',jumps)
if __name__=='__main__':
    names=sys.argv[2:] or list(TIMES)
    if sys.argv[1]=='test':tests(names)
    elif sys.argv[1]=='black':black('ink',[n for n in names if n in WINDOWS])
    else:review(names,sys.argv[1])
