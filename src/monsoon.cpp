/* JinCheng / moisture and deposition for a covered Ming walkway.
   C++20, standard C library only. Build with zig c++ -O3 -std=c++20 -fno-exceptions
   -fno-rtti -nostdlib++ src/monsoon.cpp -o work/monsoon.exe
   Run from project root. TGA files are packed DATA attributes.
   Independent implementation. Study #503 prompted the same-coordinate separation
   of damp rough grit, pooled water and reflected moving objects. Cycles traces the
   objects and their reflections in one world, at the same shutter times.
*/
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
using u32=uint32_t;
static constexpr int W=1536;
static constexpr int N=W*W;
inline float clip(float t){return t>1?1:(t<0?0:t);}
inline float fade(float t){return t*t*(3.f-2.f*t);}
inline float s(float a,float b,float t){return fade(clip((t-a)/(b-a)));}
inline float lerp(float a,float b,float p){return a+p*(b-a);}
inline u32 scram(u32 x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;return x^(x>>16);}
inline float rng(u32 x){return (scram(x)>>8)*(1.f/16777216.f);}
inline int wrap(int v,int n){int a=v%n;return a<0?a+n:a;}
inline int index2(int x,int y){return wrap(x,W)+wrap(y,W)*W;}
float lattice(int x,int y,int a,int b,u32 z){
 return rng(wrap(x,a)*768593U+wrap(y,b)*81737U+z*2202349U);
}
float noise(float u,float v,int a,int b,u32 key){
 float x=u*a,y=v*b;
 int i=(int)floorf(x),j=(int)floorf(y);float f=fade(x-i),g=fade(y-j);
 float q=lerp(lattice(i,j,a,b,key),lattice(i+1,j,a,b,key),f);
 float p=lerp(lattice(i,j+1,a,b,key),lattice(i+1,j+1,a,b,key),f);
 return lerp(q,p,g);
}
float oct(float u,float v,int x,int y,int n,int key,float amp=.556f){
 float sum=0,g=1,h=0;
 for(int i=0;i<n;i++){sum+=noise(u,v,x,y,key+i)*g;h+=g;g*=amp;x*=2;y*=2;}
 return sum/h;
}
struct Data{
 float a[N],b[N],c[N];
 void write(const char*name){
  FILE*f=fopen(name,"wb");if(!f){perror(name);exit(2);}
  uint8_t h[18]={};h[2]=2;h[12]=h[14]=W%256;h[13]=h[15]=W/256;h[16]=24;
  fwrite(h,1,18,f);uint8_t row[3*W];
  for(int j=0;j<W;j++){
   for(int i=0;i<W;i++){
    int p=i+W*j;
    row[3*i]=(uint8_t)(clip(c[p])*255+.5f);row[3*i+1]=(uint8_t)(clip(b[p])*255+.5f);row[3*i+2]=(uint8_t)(clip(a[p])*255+.5f);
   }
   fwrite(row,1,3*W,f);
  }
  fclose(f);
 }
};
static Data paving,wall,roof;
static float relief[N],depth[N],delta[N],dust[N],runoff[N];
void generate(){
 for(int j=0;j<W;j++)for(int i=0;i<W;i++){
  float u=i/float(W),v=j/float(W);u32 p=j*W+i;
  float mineral=oct(u,v,107,149,4,38,.68f),seed=rng(p+379143);
  float deflect=.013f*(oct(u,v,13,12,5,787)-.5f)+.00082f*(seed-.5f);
  float surface=oct(u+deflect,v,5,6,8,84,.62f);
  // Millimetre-scale height perturbations for cutting and pooling, over 8 m.
  relief[p]=.019f*surface+.0035f*mineral+.0019f*noise(u,v,61,73,29)+.0005f*seed;
  depth[p]=.00034f+.00195f*s(.54f,.33f,surface);
  paving.c[p]=.4f*mineral+.35f*surface+.25f*seed;
  float stain=oct(u+deflect*.7f,v,89,5,5,119,.65f);
  float spall=oct(u,v,10,11,7,389,.69f)+.104f*(mineral-.5f);
  float chalk=oct(u+deflect*1.1f,v,41,32,6,930,.69f);
  wall.a[p]=s(.43f,.743f,stain+.113f*(chalk-.5f));
  wall.b[p]=s(.561f,.712f,spall+.126f*(chalk-.5f));
  wall.c[p]=s(.367f,.755f,clip(chalk*.72f+spall*.28f));
  dust[p]=s(.29,.75,oct(u,v,4,5,7,893,.59f)+.09f*(mineral-.5f));
  roof.a[p]=noise(u,v,25,17,1091)*.77f+.23f*mineral;
  roof.b[p]=s(.52,.71,oct(u,v,10,8,7,271,.66f)+.27f*(chalk-.5f)+.34f*(stain-.5f));
  roof.c[p]=s(.43,.82,stain*.43f+spall*.57f);
 }
}
void shallow(){
 // Conservative nearest-neighbour runoff with open pores and evaporation.
 for(int t=0;t<105;t++){
  memset(delta,0,sizeof(delta));
  for(int j=0;j<W;j++)for(int i=0;i<W;i++){
   int p=i+j*W;
   for(int d=0;d<2;d++){
    int q=d?index2(i+1,j):index2(i,j+1);
    float flux=.176f*(relief[p]-relief[q]+depth[p]-depth[q]);
    flux=fminf(.242f*depth[p],fmaxf(-.242f*depth[q],flux));
    delta[p]-=flux;delta[q]+=flux;
    runoff[p]+=fabsf(flux);
   }
  }
  for(int p=0;p<N;p++)depth[p]=fmaxf(0,depth[p]+delta[p]-.000005f);
 }
 double mean=0;
 for(int p=0;p<N;p++){
  paving.a[p]=s(.00039f,.00196f,depth[p]);
  paving.b[p]=clip(.64f*s(.00015f,.00244f,runoff[p])+.36f*dust[p]);
  mean+=paving.a[p];
 }
 printf("fractional pool coverage = %.5f\n",mean/N);
}
int main(){
 generate();shallow();
 paving.write("assets/wetstone.tga");wall.write("assets/chalk.tga");roof.write("assets/firing.tga");
 // Reproducible millimetric drop population, with nonlinear terminal speeds.
 FILE*f=fopen("records/shower.csv","w");if(!f)return 2;
 fprintf(f,"x,y,z,diameter,speed,drift_x,drift_y\n");
 for(u32 j=0;j<1800;j++){
  u32 k=61*j+119;
  float d=.43f+1.8f*powf(rng(k),2.37f);
  float velocity=9.65f-10.30f*expf(-.6f*d);
  fprintf(f,"%.5f,%.5f,%.5f,%.6f,%.5f,%.5f,%.5f\n",rng(k+1),rng(k+2),rng(k+3),.001f*d,velocity,-.69f+.21f*rng(k+4),.29f+.16f*rng(k+5));
 }
 fclose(f);return 0;
}
