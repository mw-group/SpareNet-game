# Shoulder openings above a continuous belted bodice
patch('coat',6,312,568,610)
rib=[];prev=neck;cur=0
# z, pattern y, x radius, front and back depths
ribs=[(1400,59,239,117,131),(1357,142,226,153,145),(1303,231,203,164,145),
      (1230,349,175,150,132),(1171,434,170,140,124),(1066,591,161,124,118),
      (1049,612,168,129,124),(1008,671,173,130,126),(984,707,175,133,128),(874,869,209,150,151)]
for r,(z,line,rad,front,back) in enumerate(ribs):
    row=[]
    for j in range(-12,12):
        q=abs(j)
        if r==1 and 4<q<8:row.append(None);continue
        a=j*pi/12;sn=sin(a);cs=cos(a)
        x=rad*sn
        d=(front if cs>0 else back)*cs
        zz=z
        side='R' if j>=0 else 'L'
        if r<3 and 4<=q<=8:
            x1,d,zz=[[(176,80,1414),(211,58,1419),(239 if j>=0 else 232,0,1423),(211,-56,1419),(174,-81,1414)],
                     [(186,94,1368),None,None,None,(186,-94,1368)],
                     [(167,89,1310),(175,53,1307),(177,0,1305),(175,-53,1307),(167,-85,1311)]][r][q-4]
            if j<0 and r==0:x1=177.56+(x1-176)*(231.63-177.56)/56
            x=x1*(1 if j>0 else -1)
        elif r<2:
            zz+=(2-r)*3*cos(j*1.25)
        # Raised streams in the cut of the cloth
        if q>=9 and r<=1:
            d+=12*(2-r)
        if r<=4 and q<=3:
            stream=clip((4.5-r)/1.5)
            d+=stream*(11*cos(2.08*j+.23*r)+5)
            if j==0:x-=12;d+=8
        if r<=5 and q>=9:d-=(8+8*cos(2.08*j))*clip((5.3-r)/1.5)
        if r==9:
            if q in (0,12):zz=837
            if q==1:x*=.68;d+=7
            if q==11:x*=.48;d-=6
            d+=5*sin(j*2.6)
        if r in (5,6,7,8):
            zz+=9*sn**2-5*cs
        w=grad(zz,(967,'hips'),(1078,'spine'),(1220,'chest'),(1400,'chest'))
        if r<3:
            w={'chest':1}
            topweight=.25 if j>=0 else .283
            if q in range(3,10):
                w=blend(w,'arm'+side,([.025,topweight,topweight,topweight] if r==0 else [.015,.105,.16,.215] if r==1 else [.005,.055,.08,.12])[min(q-3,9-q)])
            if r==0 and (q<4 or q>8):w=blend(w,'neck',.13)
        row.append(v(x,d,zz,w))
    t=(line+21)/890
    strip(prev,row,cur,t,skip=[k for k in range(24) if 4<=k<8 or 16<=k<20] if r in (1,2) else [])
    prev=row;cur=t;rib.append(row)
hiprow=prev
