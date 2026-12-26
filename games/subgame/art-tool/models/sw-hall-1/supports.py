"""Ruined wall supports. Work in (right, height, projection) as in stone.py.
The wall edge is straight. Only the front returns change their pitch."""
import numpy as np
from stone import Stone, fill, trims, metric
from math import hypot

def support(far,high):
    m=Stone('sw-buttress'+('-high' if high else '')+('-far' if far else ''))
    if high:
        width,head=1.5,1.05
        stations=[(-.3,2.),(1.56,1.993),(3.50,1.974),(4.41,1.474),(6.52,1.45),
                  (7.53,1.026),(9.63,1.015),(11.8,0.)]
        groups=[0,2,4,6,7]
    else:
        width,head=1.30,1.
        stations=[(-.30,1.70),(.66,1.692),(2.55,1.678),(3.36,1.182),(5.46,1.171),(7.6,0.)]
        groups=[0,2,4,5]
    H=stations[-1][0]
    def extent(z):
        return width-(width-head)*max(z,0)/H
    def depth(z):return float(np.interp(z,*zip(*stations)))
    def wall(z,s):return (s*extent(z),z,0.)
    # Left side, left bevel, face, right bevel, right side. At the crest
    # bevels end at a single common edge shared with the wall.
    def section(z,cl=0,cr=0,dl=0,dr=0,heights=(0.,0.),wear=(0.,0.)):
        if z==H:
            a=wall(z,-1);b=wall(z,1)
            return [a,a,b,b]
        l=z+heights[0];r=z+heights[1]
        d=depth(z)
        return [(-extent(l),l,d-dl+wear[0]),(-extent(l)+cl,l,d+wear[0]),
                (extent(r)-cr,r,d+wear[1]),(extent(r),r,d-dr+wear[1])]
    if far:
        rows=[section(z) for z,d in stations]
    elif high:
        rows=[section(-.3,.16,.128,.14,.10),section(1.56,.12,.18,.10,.15,(.029,-.028),(-.036,-.014)),
              section(3.50,.205,.108,.165,.10,(-.035,.028),(-.031,-.017)),
              section(4.41,.12,.13,.10,.142,(.010,.028),(-.012,.003)),
              section(6.52,.105,.183,.086,.15,(.018,-.04),(-.026,-.049)),
              section(7.53,.153,.102,.134,.087,(.04,.018),(-.013,-.022)),
              section(9.63,.11,.142,.097,.119,(-.019,.044),(-.014,-.035)),section(H)]
    else:
        rows=[section(-.3,.183,.125,.14,.109),section(.66,.116,.148,.09,.148,(.012,-.018),(-.01,-.013)),
              section(2.55,.141,.112,.132,.106,(-.016,.007),(-.018,-.018)),
              section(3.36,.167,.788,.134,.663,(.027,.004),(-.016,-.025)),
              section(5.46,.168,.122,.136,.101,(.019,-.026),(-.024,-.03)),section(H)]
    # Broad planes laid out from a common stone course datum, shared by
    # both resolutions. Run-off hangs down the nose of each incline.
    def face(ps,i):
        z,d=stations[i];zz,dd=stations[i+1]
        if i==0:
            m.panel(ps,'masonry',120,xy=lambda x,h,y:(623+x*128,413-(h+.30)*(95 if high else 115)))
        elif i in (1,len(stations)-3):
            k=(93 if high else 95) if i==1 else 87.0
            cx=(205 if high else 183) if i==1 else (230 if high else 210)
            sx=(123 if high else 126) if i==1 else -116.5
            m.panel(ps,'run',110,xy=lambda x,h,y:(cx+sx*x,(835 if i==1 else 835.2)+(zz-h)*k))
        elif high and i==3:
            m.panel(ps,'run',110,xy=lambda x,h,y:(170-x*117,834+(zz-h)*87))
        elif zz==H:
            l=hypot(zz-z,d)
            # The long cover stones span the full incline. One chipped
            # outer edge merges with the wall just below the crest.
            m.panel(ps,'road',119,xy=lambda x,h,y:((161 if high else 245)+(114 if high else 118)*x,
                      (42 if high else 49)+((H-h)*(H-z)+y*d)/l*107))
        elif not high:
            m.panel(ps,'ashlar',114,xy=lambda x,h,y:(642+x*125,588-(h-z)*114))
        else:
            l=hypot(zz-z,d-dd)
            m.panel(ps,'ashlar',135,xy=lambda x,h,y:((641 if i==2 else 803)+(132 if i==2 else -143)*x,
                464+((zz-h)*(zz-z)+(y-dd)*(d-dd))/l*(117 if i==2 else 113)))
    # A struck-out corner. The pale bed, two split planes and the dark
    # underside all replace surface area in the same skin.
    def fracture(low,a,b,top,left):
        j,k=(1,0) if left else (2,3)
        u,v=low[j],low[k]
        t,w=top[j],top[k]
        p,q=a[j],a[k]
        r,s=b[j],b[k]
        A=(-.643,4.651,.835) if left else (.50,2.706,.75)
        B=(-.532,5.36,.94) if left else (.472,3.63,.61)
        if far:
            m.panel([u,q,p],'ashlar',142,.43,.3)
            m.panel([p,q,B,r],'masonry',134,.53,.53)
            m.panel([q,s,B],'ashlar',137,.5,.14)
            m.panel([r,B,s,t],'black',129,.36,.35)
            return
        m.panel([u,v,q,A],'ashlar',149,.28,.04)
        m.panel([u,A,p],'road',152,.36,.53)
        m.panel([p,A,B,r],'ashlar' if left else 'flake',141,.27,.10)
        m.panel([A,q,s,B],'flake' if left else 'ashlar',136,.52,.09)
        m.panel([B,s,w,t],'black',129,.5,.25)
        m.panel([B,t,r],'dim',145,.05,.08)
    # Inset V fracture running up into the missing left quoin. No overlay.
    def split(row,x,span,recede):
        a,b=row[1:3]
        def point(X,dd=0.,dz=0.):
            f=(X-a[0])/(b[0]-a[0])
            return X,a[1]+(b[1]-a[1])*f+dz,a[2]+(b[2]-a[2])*f-dd
        return [point(x-span*.54),point(x-.08*span,recede),point(x+span*.46)]
    def bridge(l,r,i,bevels=(0,2),crack=None):
        for j in bevels:
            # When there is no bevel at either end this panel vanishes.
            if l[j]==l[j+1] and r[j]==r[j+1]:continue
            if i in (2,4,6):
                m.panel([l[j],l[j+1],r[j+1],r[j]],'flake' if j else 'ashlar',
                         137,.64 if i==2 else .33,.11,axis=0,mode='auto')
            elif i in (1,len(stations)-3,3):
                if j: m.panel([l[j],l[j+1],r[j+1],r[j]],'spill',113,.15,.18)
                else:m.panel([l[j],l[j+1],r[j+1],r[j]],'flake',124,.41,.26,axis=1,mode='auto')
            else:
                # Unfold the bevel along the bed instead of projecting it flat.
                x0=(627 if i==3 else 623)
                ux=(-122 if i==3 else 128)
                v0=(140+6.52*106 if i==3 else 413-.30*(95 if high else 115))
                vy=(106 if i==3 else 95 if high else 115)
                m.panel([l[j],l[j+1],r[j+1],r[j]],'masonry',116,
                        xy=lambda x,h,y:(x0+ux*(x+(.42 if j else -.42)*(depth(h)-y)),v0-vy*h))
        if crack is None:
            face([l[1],l[2],r[2],r[1]],i)
        else:
            a,b=crack
            face([l[1],a[0],b[0],r[1]],i)
            face([a[2],l[2],r[2],b[2]],i)
            for j in (0,1):
                m.panel([a[j],a[j+1],b[j+1],b[j]],'black' if j==0 else 'dim',
                         130,.42,.53,axis=1,mode='auto')
    # Each shoulder terminates *inside* the taper. A lost end stone
    # exposes a dark broken bed and the chipped side of its neighbour.
    def coping():
        first=rows[-2]
        height,reach=stations[-2]
        i=len(stations)-2
        s=1 if high else -1
        a,b,c,e=first if high else first[::-1]
        d=wall(H,-s)
        def plane(x,h):return (x,h,(H-h)*reach/(H-height))
        start=H-(.69 if high else .57)
        rim=(s*(extent(start)-.124),start,depth(start)-.015)
        shoulder=(s*extent(start),start-.065,depth(start)-.09)
        step=wall(H-(.50 if high else .36),s)
        point=(s*(.49 if high else .61),H,0.)
        inner=(s*(.58 if high else .665),H-.29,0.)
        chipped=plane(s*(.535 if high else .56),start+.154)
        dark=(s*.742,start+.218,depth(start)-.139)
        m.panel([a,b,d],'flake' if high else 'black',137,.47,.05,axis=1,mode='auto')
        m.panel([c,e,shoulder,rim],'flake' if high else 'ashlar',137,.38,.21,axis=1,mode='auto')
        face([b,c,rim,chipped],i)
        face([b,chipped,point,d],i)
        m.panel([chipped,point,inner,dark],'flake' if high else 'dim',142,.29,.36)
        m.panel([inner,step,dark],'ashlar',147,.53,.08)
        m.panel([rim,chipped,dark],'flake',149,.12,.31)
        m.panel([shoulder,rim,dark,step],'flake',146,.67,.42)
        return s,shoulder,step
    spans=[[a,b] for a,b in zip(rows,rows[1:])]
    if not high:
        lo=rows[2]
        if far:
            a=section(2.744,0,.841,0,.872)
            rows[3][2:]=section(3.652,0,.733,0,.66)[2:]
            hi=section(3.957)
            a[:2]=rows[2][:2];hi[:2]=rows[3][:2]
        else:
            a=section(2.744,.128,.868,.101,.828,(.012,.018),(-.013,-.013))
            rows[3][2:]=section(3.652,.14,.759,.116,.66,(0,.03),(-.012,-.006))[2:]
            hi=section(3.957,.168,.14,.122,.127,(.058,-.009),(-.014,-.035))
        spans[2].insert(1,a);spans[3].insert(1,hi)
        fracture(lo,a,rows[3],hi,False)
    if high and not far:
        lo=section(4.60,.132,.132,.147,.133,(-.023,.02),(-.005,0.))
        a=section(4.735,.867,.155,.746,.127,(.025,-.007),(-.021,-.011))
        b=section(5.36,.761,.104,.592,.11,(.04,-.032),(-.017,-.006))
        hi=section(5.56,.165,.129,.16,.097,(.01,-.012),(-.01,-.021))
        spans[3]=[rows[3],lo,a,b,hi,rows[4]]
        fracture(lo,a,b,hi,True)
        spans[1].insert(1,section(2.47,.153,.164,.117,.12,(.026,-.01),(-.043,-.016)))
        path=[(-.886,.19,.096),(-.582,.156,.105),(-.798,.138,.102),(-.529,.186,.126),(-.638,.164,.111),(-.53,.16,.078)]
        centers=[split(r,*p) for r,p in zip([rows[0],rows[1],spans[1][1],rows[2],rows[3],lo],path)]
        # The last two facets of the fracture converge on the broken corner.
        centers.append([a[1]]*3)
    if not far:
        if not high:
            spans[1][1:1]=[
                section(1.292,.112,.226,.091,.212,(.004,-.035),(-.017,-.05)),
                section(1.431,.185,.132,.169,.116,(.013,-.029),(-.022,-.009))]
            spans[3][-1:-1]=[
                section(4.65,.11,.232,.097,.215,(-.027,.012),(-.035,-.041)),
                section(4.78,.193,.125,.152,.106,(-.031,.024),(-.023,-.024))]
        else:
            spans[5][1:1]=[
                section(8.342,.106,.215,.123,.162,(.038,-.047),(-.036,-.033)),
                section(8.493,.198,.12,.150,.105,(.024,-.049),(-.027,-.017))]
    tick=0
    for i,span in enumerate(spans):
        if i==len(spans)-1 and not far:
            chipped,shoulder,step=coping()
            continue
        for j,(a,b) in enumerate(zip(span,span[1:])):
            omit=(not high and (i==2 or i==3 and j==0))
            torn=high and not far and i==3 and j in (1,2,3)
            crack=None
            if high and not far and tick<6:crack=centers[tick:tick+2]
            bridge(a,b,i,(0,) if omit else (2,) if torn else (0,2),crack)
            tick+=1
    # Side walls retain their vertical sweep behind the cut and all inclines.
    for j,s in ((0,-1),(3,1)):
        for g,(i,k) in enumerate(zip(groups,groups[1:])):
            z,d=stations[i];zz,dd=stations[k]
            profile=[rows[i][j]]
            for seq in spans[i:k]:profile.extend(a[j] for a in seq[1:])
            profile=list(dict.fromkeys(profile))
            end=wall(zz,s)
            if zz==H and not far and s==chipped:
                profile[-1:]=[shoulder,step]
                end=step
            poly=[wall(z,s)]+profile+([] if profile[-1]==end else [end])
            if g==0:
                sy,t=(95 if high else 115),413
                u=623+s*width*128
                inc=s*124
            elif high and g==1:
                sy,t=114,414
                u=627-s*extent(4.41)*122
                inc=-s*126
            else:
                sy,t=113,402 if s==1 else 368
                u=810 if s==1 else 447
                inc=s*135
            if zz==H:
                sy,t=112*hypot(H-z,d)/(H-z),10+112*hypot(H-z,d)
            def side(tri):
                if zz==H and s==1:
                    m.panel(tri,'dim',108,xy=lambda x,h,y:(855+118*y,440.5-(h-z)*94.4))
                else:
                    m.panel(tri,'masonry',115,xy=lambda x,h,y:(
                            u+inc*(y-d),t-(h-z)*sy))
            fill(poly,side,(2,1))
    return m.orient()
