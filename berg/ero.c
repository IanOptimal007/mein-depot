#include <stdio.h>
#include <stdlib.h>
#include <math.h>
// Tropfen-Erosion auf float-Raster
static unsigned long long s=88172645463325252ULL;static float R(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>40)/16777216.f;}
int main(int c,char**v){int W=atoi(v[1]),H=atoi(v[2]);long N=atol(v[3]);float*h=malloc(4L*W*H);FILE*f=fopen(v[4],"rb");if(fread(h,4,(long)W*H,f)==0)return 1;fclose(f);
 for(long n=0;n<N;n++){float x=R()*(W-3)+1,y=R()*(H-3)+1,dx=0,dy=0,sp=1,wa=1,se=0;
  for(int k=0;k<90;k++){int i=x,j=y;float u=x-i,w=y-j;float*p=h+(long)j*W+i;float a=p[0],b=p[1],d=p[W],e=p[W+1];
   float gx=(b-a)*(1-w)+(e-d)*w,gy=(d-a)*(1-u)+(e-b)*u,hh=a*(1-u)*(1-w)+b*u*(1-w)+d*(1-u)*w+e*u*w;
   dx=dx*.12f-gx*.88f;dy=dy*.12f-gy*.88f;float l=sqrtf(dx*dx+dy*dy);if(l<1e-6f)break;dx/=l;dy/=l;x+=dx;y+=dy;if(x<2||y<2||x>=W-3||y>=H-3)break;
   int i2=x,j2=y;float u2=x-i2,w2=y-j2;float*q=h+(long)j2*W+i2;float h2=q[0]*(1-u2)*(1-w2)+q[1]*u2*(1-w2)+q[W]*(1-u2)*w2+q[W+1]*u2*w2,dh=h2-hh;
   float cap=fmaxf(-dh,.004f)*sp*wa*7.f;
   if(se>cap||dh>0){float dep=dh>0?fminf(dh,se):(se-cap)*.25f;se-=dep;p[0]+=dep*(1-u)*(1-w);p[1]+=dep*u*(1-w);p[W]+=dep*(1-u)*w;p[W+1]+=dep*u*w;}
   else{float er=fminf((cap-se)*.28f,-dh);se+=er;er/=9;int i0=i-1<0?0:i-1,j0=j-1<0?0:j-1;for(int jj=j0;jj<j0+3;jj++)for(int ii=i0;ii<i0+3;ii++)h[(long)jj*W+ii]-=er;}
   sp=sqrtf(fmaxf(0,sp*sp-dh*3.f));if(sp>4)sp=4;wa*=.982f;}}
 f=fopen(v[5],"wb");fwrite(h,4,(long)W*H,f);fclose(f);return 0;}
