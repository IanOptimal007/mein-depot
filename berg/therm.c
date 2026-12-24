#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c,char**v){int W=atoi(v[1]),H=atoi(v[2]),N=atoi(v[3]);float T0=atof(v[4]);long n=(long)W*H;float*h=malloc(4*n),*d=malloc(4*n);FILE*f=fopen(v[5],"rb");if(!fread(h,4,n,f))return 1;fclose(f);
for(int k=0;k<N;k++){for(long i=0;i<n;i++)d[i]=0;for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){long i=(long)y*W+x;int o[4]={1,-1,W,-W};float T=T0*(1.f+.35f*sinf(x*.013f)*sinf(y*.017f));if(h[i]>85)T*=1.f+(h[i]-85)*.006f;for(int q=0;q<4;q++){float e=h[i]-h[i+o[q]]-T;if(e>0){d[i]-=e*.2f;d[i+o[q]]+=e*.2f;}}}for(long i=0;i<n;i++)h[i]+=d[i];}
f=fopen(v[5],"wb");fwrite(h,4,n,f);fclose(f);return 0;}
