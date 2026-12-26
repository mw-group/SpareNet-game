from form import *
def hanging(m):
    def ribbon(key,profile,width,wt,wrap=False):
        rings=[]
        for i,(x,y,z,h,off) in enumerate(profile):
            a=[]
            for j in range(5):
                t=(j-2)/2
                p=vec(x+h*t,y+off*t+6*cos(2*pi*t+.3*i),z+5*sin(5*t+i*.73))
                if i==len(profile)-1:p[2]+=12*t+8*cos(t*4)
                if wrap:p=vec(x+off*t+4*cos(2*pi*t+.3*i),y+h*t,z+13*t)
                a.append(m.vert(p,wt))
            rings.append(a)
        m.chart[key]=width
        for i,(a,b) in enumerate(zip(rings,rings[1:])):
            for j in range(4):
                h=i/(len(profile)-1);k=(i+1)/(len(profile)-1)
                m.face(key,[a[j],a[j+1],b[j+1],b[j]],[(j/4,h),((j+1)/4,h),((j+1)/4,k),(j/4,k)])
    ribbon('train',( (38,81,579,22,-13),(32,116,554,48,-14),(20,154,480,67,-17),(6,166,405,92,-7),(-10,211,343,104,-12),(-18,220,272,97,-18),(4,215,212,82,-12),(43,219,104,75,-17) ),(108,158),'skirtB')
    ribbon('tie',[(22,91,622,17,-6),(-4,112,598,25,-9),(-46,141,559,33,-3),(-78,155,476,43,-11)],(57,72),'hips')
    for s,k in [(1,'L'),(-1,'R')]:
        e=joint('fore'+k);a=joint('arm'+k);p=a*.305+e*.695
        ribbon('strings'+k,[(p[0]+s*52,p[1],p[2]+10,17,-3),(p[0]+s*94,p[1]-7,p[2]-9,21,1),(p[0]+s*137,p[1]-15,p[2]-58,20,-8),(p[0]+s*151,p[1]-32,p[2]-121,24,9)],(30,65),'arm'+k,True)
