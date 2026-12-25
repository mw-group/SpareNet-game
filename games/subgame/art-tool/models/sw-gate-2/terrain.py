"""Hand-placed fracture lines. All modules reuse the edge sampling grid."""
from form import *
sx=[-2,-1.57,-.855,-.474,.39,1.126,1.54,2]
sz=[0,.79,1.83,2.065,3.21,4]
def cliff():
    # z offsets put the shelf higher on the right. The raised lips borrow the stone trim.
    depths=[[0]*8,[0,-.16,.13,.035,-.065,-.205,.09,0],
        [0,-.39,-.20,.266,.02,-.28,.26,0],
        [0,-.50,-.38,.40,.215,-.44,.155,0],
        [0,-.155,.08,.033,.165,-.185,-.02,0],[0]*8]
    zrows=[sz[0:1]*8,[.79,.48,.955,1.207,.67,1.11,1.326,.79],
           [1.83,1.57,1.717,2.04,2.35,2.26,2.14,1.83],
           [2.065,1.68,1.794,2.38,2.642,2.363,2.211,2.065],
           [3.21,2.73,2.96,3.46,3.291,3.138,3.48,3.21],[4]*8]
    for j,(zs,ys) in enumerate(zip(zrows,depths)):
        row=[]
        for i,(x,y,z) in enumerate(zip(sx,ys,zs)):
            if i not in (0,7) and j not in (0,5):
                x+=(-.155+.078*z+.067*sin(i*16+int(z*1.5)))
            row.append(V(x,y,z))
        if j:
            for i in range(7):
                poly=[last[i],last[i+1],row[i+1],row[i]]
                face(poly,'rock',[((x+2)/4,1-z/4) for x,y,z in poly])
        last=row

def top():
    # An oblique break under the crest becomes a chalky, eroded cap.
    heights=[2.74,2.69,2.938,2.826,3.14,2.77,2.494,2.74]
    rings=[]
    for j in range(6):
        row=[]
        for i,(x,h) in enumerate(zip(sx,heights)):
            k=i%7
            d= [0,-.328,-.07,.258,-.194,-.374,.106][k]
            edge=k==0
            dx=0 if edge else .094*cos(k*15+j*.4)
            if j==0:v=V(x,0,0)
            if j==1:v=V(x-dx,d,1.29+.37*sin(k*7))
            if j==2:v=V(x+dx,d*.64,h-.214-.079*cos(k*27))
            if j==3:v=V(x+dx*1.3,d*.62-.052,h-.077+.036*sin(13*k))
            if j==4:v=V(x+dx*.87,d*.4+.153,h)
            if j==5:v=V(x,2,2.82+.103*sin(k*18))
            row.append(v)
        if j:
            for i in range(7):
                poly=[last[i],last[i+1],row[i+1],row[i]]
                if j<=2:face(poly,'rock',[((x+2)/4,z/4) for x,y,z in poly])
                if j==3:face(poly,strip('stone',.115*i,.18,.03,.27))
                if j==4:face(poly,strip('cut',.083*i,.43,0,.19))
                if j==5:face(poly,strip('cut',.091*i,.39),rectangle())
        last=row
    for x,y,h,d in [(-1.48,.085,2.70,-1),(.85,.052,2.90,1)]:
        for i in range(5):
            o=V(x+.075*i,y+.05*cos(i*10),h+.023*i*d*-1)-Z*.069
            a=o+V(.083,.041*sin(i*2),0)
            point=o+V(.13*d+.034*i,.096*sin(i*4),.16+.15*sin(i*1.8+1)**2)
            face([o,a,point],strip('cut',.2+i*.065,.1,.02,.6),[(0,1),(1,1),(.21,0)])

def corner():
    # Tangent to both neighbouring faces. The two open horizontal boundaries also coincide.
    plan=[(-1,0),(-.566,.018),(-.368,.101),(-.184,.19),(-.089,.356),(-.014,.561),(0,1)]
    for j,z in enumerate(sz):
        row=[]
        for i,(x,y) in enumerate(plan):
            t=i/6
            if i not in (0,6) and j not in (0,5):
                k=int(j)
                shift=[0,.036,-.026,.105,.049,0][j]+.047*sin(i*9+k)
                x+=shift*sin(t*pi/2)
                y-=shift*cos(t*pi/2)
                v=z+.186*sin(i*5+j//2)+.06*cos(i*2)
            else:v=z
            row.append(V(x,y,v))
        if j:
            for i in range(6):
                q=[last[i],last[i+1],row[i+1],row[i]]
                face(q,'rock',[(.34+(x+1+y)*.23,1-v*.25) for x,y,v in q])
        last=row
