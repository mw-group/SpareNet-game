"""Offline control rig. A shared target frame drives each pair of joined hands,
then analytic two-link IK solves the elbows with the retainers fixed to the ankles."""
from figure import *
bones={}
def joint(name,parent,start,end):
    bones[name]=(parent,start,end)
def handaxis(s):
    return orient(-s*9,s*12,10 if s<0 else 4)
def setup():
    joint('root',None,O,-Y*.18);joint('swing','root',O,H*.27)
    for i,a in enumerate('abcd'):
        P=hips[i];C=chests[i];W=body(i,.41)[0];T=body(i,.76)[0];S=neck(i)
        parent='abc'[i-1]+'hands' if i else 'swing'
        joint(a+'legs',parent,anchor[i],P)
        joint(a+'hips',a+'legs',P,W)
        joint(a+'spine',a+'hips',W,T)
        joint(a+'chest',a+'spine',T,S)
        joint(a+'head',a+'chest',S,S+skull(i)[1]@H*.25)
        for k,s in sides():
            A=shoulder(i,s);E=elbow(i,s);B=hold(i+1,s)
            joint(a+'arm'+k,a+'chest',A,E);joint(a+'fore'+k,a+'arm'+k,E,B)
            if i==3:
                tip=handaxis(s)@H
                joint('hand'+k,'dfore'+k,B,B+tip*.15)
                joint('fingers'+k,'hand'+k,B+tip*.15,B+tip*.286)
        if i<3:joint(a+'hands',a+'foreR',anchor[i+1],anchor[i+1]+H*.126)
setup()
norm=np.linalg.norm
def aim(old,new,ref):
    return basis(new,ref)@basis(old,X).T
def oscillate(t):
    # Fundamental and quiet follow-through. Uneven extremes, one reversal per side.
    q=t*2*pi/150
    return sin(q+.045*sin(q)-.024*sin(2*q))
def sink(t):
    t=t%60
    # A single slow concession under load. Holds before and after.
    x=min(1,max(0,min((t-3)/24,(55-t)/28)))
    return x*x*x*(10+x*(-15+6*x))
def solve(A,B,A0,E0,B0,R,tension,pole=None):
    a,b=norm(E0-A0),norm(B0-E0)
    D=B-A;d=norm(D)
    axis=D/d
    # The elbow's signed distance from the line of pull is the bend control.
    rest=unit(B0-A0)
    offset=(E0-A0)-(E0-A0)@rest*rest
    k=norm(offset)
    hint=R@offset if pole is None else pole
    hint=unit(hint-axis*(hint@axis))
    defl=k*tension if pole is None else sqrt(max(.008,((a+b)*.5)**2-(d*.5)**2))
    q=(d*d+(a*a-b*b))/(2*d)
    E=A+axis*q+hint*defl
    return E,aim(E0-A0,E-A,R@X),aim(B0-E0,B-E,R@X)
# Fold coordinates for the stress test. Each entry gives the pelvis and
# ribcage controls and the outgoing double grip in the plane of the bend.
accordion=[
 ((.021,-.161,.387),(-.046,-.124,.872),(-.08,-.84,.66),0,0,5,105),
 ((-.145,-1.24,.535),(.077,-1.638,.813),(.19,-1.623,1.595),102,81,46,-30),
 ((.239,-1.254,1.883),(.081,-.798,1.812),(-.054,-.15,1.579),-52,-70,-103,-132),
 ((-.109,.315,1.263),(.005,.56,.896),(.004,.69,.119),-133,-148,-160,-176)]
def pose(kind='rest',t=0):
    out={'root':(O,I)}
    pin=O
    stretch=kind in ('reaches','full')
    wave=kind=='hangs'
    fold=kind=='gather'
    loose=kind=='release'
    fwd=kind=='forward'
    Q=rot(0,9.226 if fwd else 0)
    out['swing']=(O,Q@rot(1,1.925*oscillate(t) if wave else 0))
    for i,a in enumerate('abcd'):
        t0=t-3*i
        x=1.975*oscillate(t0) if wave else 0.
        sinkage=(.10+.01004*sink(t-1.5*i)) if kind=='reaches' else .175 if kind=='full' else 0.
        L=Q@rot(1,x)
        P=L;C=L;G=L
        if fold:
            pc,cc,gc,l,r,b,g=accordion[i]
            p=V(*pc);c=V(*cc);end=V(*gc)
            L,P,C,G=[rot(0,j) for j in (l,r,b,g)]
        else:
            p=pin+L@(hips[i]-anchor[i]+.205*H*sinkage)
            c=pin+L@(chests[i]-anchor[i]+.425*H*sinkage)
            end=pin+L@(anchor[i+1]-anchor[i]+H*sinkage)
            if wave:
                C=Q@rot(1,1.975*oscillate(t0-1.5))
                G=Q@rot(1,1.975*oscillate(t0-3))
                if i==0:L=I
            if loose:
                end=end+V(.07,-.24,-.068);G=orient(-13,8,11)
        out[a+'legs']=pin,L
        out[a+'hips']=p,P
        out[a+'chest']=c+C@(bones[a+'chest'][1]-chests[i]),C
        off=bones[a+'spine'][1]-(.59*hips[i]+.41*chests[i])
        mid=basis(P@H+C@H,P@X+C@X)
        out[a+'spine']=mix(p,c,.41)+mid@off,mid
        out[a+'head']=c+C@(neck(i)-chests[i]),C
        if i<3:out[a+'hands']=end,G
        for k,s in sides():
            A0,E0,B0=shoulder(i,s),elbow(i,s),hold(i+1,s)
            A=c+C@(A0-chests[i]);B=end+G@(B0-anchor[i+1])
            pole=None
            if fold:
                pole=V(s,[-.04,-.17,.04,.21][i],[.41,.17,.24,.1][i])
                if i==3:B=end+V(s*.211,0,0)
            if loose:B=end+G@(V(s*.218,s*.062,0))
            E,R,S=solve(A,B,A0,E0,B0,C,.41 if stretch else 1.,pole)
            out[a+'arm'+k]=A,R;out[a+'fore'+k]=E,S
            if i==3:
                curl=0.
                if wave:curl=.5+.5*oscillate(t0-5-2*s-31)
                hand=G@rot(0,19*curl)
                dig=hand@rot(0,65*curl)
                if fold:
                    hand=rot(0,-173)@rot(2,-s*83)@rot(1,-s*12)
                    dig=hand@rot(0,17)
                out['hand'+k]=B,hand
                out['fingers'+k]=B+hand@(bones['fingers'+k][1]-B0),dig
        pin=end
        if loose:break
    return out
def deform(m,pose):
    w=np.zeros_like(m.v)
    for j,wt in enumerate(m.w):
        for a,f in wt.items():
            P,M=pose[a];w[j]+=f*(P+M@(m.v[j]-bones[a][1]))
    return w
def trial():
    import check,atlas,ink
    from PIL import Image
    from proof import render
    ms=atlas.unwrap(build())
    img=ink.bake(ms,[np.array(Image.open(s).convert('L'),float) for s in ('concept.png','portrait.png')])
    out=Image.new('RGB',(1600,1530),'#888681')
    for j,(name,t) in enumerate([('hangs',38),('hangs',118),('reaches',28),('full',0),('forward',0),('release',0),('gather',0)]):
        print(name,t)
        R=pose(name,t)
        M=ms if name!='release' else ms[:1]
        v=np.vstack([deform(m,R) for m in M])
        f=np.vstack([m.F+(len(ms[0].v) if j else 0) for j,m in enumerate(M)])
        uv=np.vstack([m.uv for m in M])
        print('extrema',v.min(0),v.max(0),'tips',v[v[:,2].argmax()])
        check.cross(v,f,np.concatenate([m.T for m in M]),1)
        if j<5:
            im=render(v,f,uv,img,angle=90 if j==4 else 0,size=(260,1140),center=V(0,-.52 if j==4 else 0,4.1),ppm=132)
            out.paste(im,(j*260,0),im)
        if name=='release':
            im=render(v,f,uv,img,angle=0,size=(300,630),center=V(0,0,1),ppm=251)
            out.paste(im,(1300,0),im)
        if name=='gather':
            for i,ang in enumerate([0,45,90,150]):
                im=render(v,f,uv,img,angle=ang,size=(400,390),center=V(0,-.47,.94),ppm=126)
                out.paste(im,(400*i,1140),im)
    out.save('tmp/poses.png')
if __name__=='__main__':trial()
