import numpy as np

def drape(b,legs):
    # Set the clearance of the outer face, measured across the side silhouette.
    x,y,z=b.p.T
    c=np.clip((111-abs(x))/56,0,1)
    shiftF=np.interp(z,[410,457,516,778,862,944,1030],[0,4,0,2.2,7,11,5])
    shiftB=np.interp(z,[410,457,516,573,675,778,862,944,1030],[0,1,4,3,5,5,1,2,1])
    shiftB-=np.interp(z,[755,825,870,945],[0,20,9,0])*np.clip((abs(x)-52)/28,0,1)
    turn=np.where(y<0,shiftF,-shiftB)
    b.p[:,1]+=turn*c*np.clip((1093-z)/55,0,1)*np.clip((np.abs(y)-35)/23,0,1)
    b.p[:,1]+=np.clip((-y-120)/6,0,1)*np.interp(z,[813,940,987,1070],[0,5,6,0])
    x,y,z=legs.p.T
    out=np.interp(z,[720,780,814,865,957,979,1056],[0,3,7.7,5.4,5.7,5.7,0])
    legs.p[:,1]+=np.where(y<0,-np.minimum(out,.8),out)*np.clip((abs(y)-24)/30,0,1)
    # Keep the head of the centre fold below the belt during deep sitting.
    for i in np.unique(b.f[np.char.startswith(b.tags,'lapback') | (b.tags=='liningback') | (b.tags=='gussetback')]):
        x,y,z=b.p[i]
        c=np.clip((93-abs(x))/62,0,1)*np.clip(1-abs(z-862)/72,0,1)
        if c>0:
            b.w[i]*=1-.17*c
            b.w[i,1]+=.17*c
