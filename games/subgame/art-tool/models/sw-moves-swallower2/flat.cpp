// Two-sided test optional. Orthographic or perspective-correct unlit glTF preview.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
extern "C" void draw(unsigned char *pixels,int w,int h, const double *xyz,const int*indices,int count,const float*uv,const unsigned char*tex,int silhouette){
    vector<float> z(w*h,1e8);
    for(int i=0;i<count*3;i+=3){
        int A=indices[i],B=indices[i+1],C=indices[i+2];
        auto a=xyz+3*A,b=xyz+3*B,c=xyz+3*C;
        double u=b[0]-a[0],v=b[1]-a[1],s=c[0]-a[0],t=c[1]-a[1],det=u*t-v*s;
        if(det>=-1e-8)continue;
        int xmin=max(0,(int)ceil(min({a[0],b[0],c[0]}))),xmax=min(w-1,(int)floor(max({a[0],b[0],c[0]})));
        int ymin=max(0,(int)ceil(min({a[1],b[1],c[1]}))),ymax=min(h-1,(int)floor(max({a[1],b[1],c[1]})));
        for(int y=ymin;y<=ymax;++y)for(int x=xmin;x<=xmax;++x){
            double p=((x-a[0])*t-(y-a[1])*s)/det,q=((y-a[1])*u-(x-a[0])*v)/det,r=1-p-q;
            if(min({p,q,r})< -1e-7)continue;
            p/=b[2];q/=c[2];r/=a[2];
            double depth=1/(p+q+r);
            int ofs=y*w+x;
            if(depth>=z[ofs])continue;
            z[ofs]=depth;
            auto out=pixels+4*ofs;
            out[3]=255;
            if(silhouette){out[0]=out[1]=out[2]=0;continue;}
            auto uvAt=[&](int coord){return ((r*uv[2*A+coord]+p*uv[2*B+coord]+q*uv[2*C+coord])*depth*1024)-.5;};
            double tx=uvAt(0),ty=uvAt(1);
            int ix=floor(tx),iy=floor(ty);
            double fx=tx-ix,fy=ty-iy;
            for(int k=0;k<3;++k){
                auto pix=[&](int x,int y){return tex[(((y&1023)*1024+(x&1023))*3)+k];};
                out[k]=.5+(1-fy)*((1-fx)*pix(ix,iy)+fx*pix(ix+1,iy))+fy*((1-fx)*pix(ix,iy+1)+fx*pix(ix+1,iy+1));
            }
        }
    }
}
