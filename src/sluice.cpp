// Accumulation map for the lower surfaces of beams, walls and timber.
// One tile represents a heterogeneous vertical section. Cylindrical seams wrap.
// Runoff follows shallow capillary channels, loses moisture, picks up fines and
// deposits part of its load. This is a visual erosion model in arbitrary units.
// Compile with a C++20 compiler. No external libraries or window required.
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
namespace {
constexpr int N=2048, M=N-1;
static_assert((N & M)==0);
static float channel[N*N], grain[N*N], scoured[N*N], settled[N*N];
static uint32_t state=1600419;
unsigned step(){state^=state<<13;state^=state>>17;state^=state<<5;return state;}
float rand01(){return (step()&0xffffff)*5.9604644775390625e-8f;}
float sat(float f){return f<0?0:(f>1?1:f);}
float ease(float f){return f*f*(3.f-2.f*f);}
float lerp(float a,float b,float u){return a+(b-a)*u;}
unsigned cellIndex(int x,int y){return unsigned(x&M)+(y&M)*N;}
float coord(int x,int y,int seed){
 unsigned a=uint32_t(x)*0x3a9cb8a5u+uint32_t(y)*0xe105fbbdu+seed;
 a=(a^(a>>16))*0x7feb352dU;a=(a^(a>>15))*0x846ca68bU;
 return ((a^(a>>16))&0xffff)/65535.f;
}
float fb(float x,float y,int w,int h,int seed){
 int i=int(floorf(x/w)),j=int(floorf(y/h));float a=ease(x/w-i),b=ease(y/h-j);
 int mask=N/w-1,vertical=N/h-1;
 return lerp(lerp(coord(i&mask,j&vertical,seed),coord((i+1)&mask,j&vertical,seed),a),
  lerp(coord(i&mask,(j+1)&vertical,seed),coord((i+1)&mask,(j+1)&vertical,seed),a),b);
}
void pattern(){
 for(int y=0;y<N;y++)for(int x=0;x<N;x++){
  int n=cellIndex(x,y);
  float w=x+(fb(x,y,64,128,33)-.5f)*13.f+(fb(x,y,256,256,64)-.5f)*38.f;
  float a=fb(w,y,4,32,42)*.26f+fb(w,y,16,128,19)*.37f+fb(w,y,64,256,64)*.17f+fb(w,y,2,8,71)*.2f;
  float b=fb(w,y,256,128,6341)*.21f+fb(w,y,32,32,64)*.35f+fb(w,y,8,8,108)*.21f+fb(w,y,4,4,3)*.14f+rand01()*.09f;
  channel[n]=a*.69f+b*.31f;grain[n]=b;
 }
}
void storm(){
 // Each stroke is one run of water. The next drops favour cracks left by past flows.
 for(int j=0;j<99042;j++){
  int x=step()&M, y=step()&M;
  float p=channel[cellIndex(x,y)];
  if(p<.369f&&rand01()<.7f)continue;
  int units=1+int(13.f*rand01()*rand01()*p+.45f);
  for(int k=0;k<units;k++){
   float fx=x+(rand01()-.5f)*(3.f+units*1.42f);
   int iy=y+int(rand01()*16.f);
   float mass=.16f+1.35f*rand01()*rand01(), silt=.035f, speed=0.f;
   float evap=.0029f+rand01()*.0097f;
   for(int u=0;u<760&&mass>.006f;u++,iy++){
    int a=int(floorf(fx));int n=cellIndex(a,iy);
    auto low=[&](int shift){
      int ip=cellIndex(a+shift,iy+2);
      return channel[ip]+sat(scoured[ip]*.032f)*.229f+.02f*rand01();
    };
    float d=low(1)-low(-1);
    float absorb=(.49f+.76f*grain[n])*(.58f+rand01());
    speed=speed*.538f+1.51f*d+(rand01()-.5f)*.527f;
    float wear=mass*absorb*.053f;
    float drying=(evap+.0024f*fabsf(1.f-mass))*absorb;
    float deposit=silt*sat(.019f+drying/(mass+.008f)+.036f*(1.f-p));
    silt=(silt+wear*.058f)-deposit;
    float rad=1.f+.46f*mass+.56f*(1.f-grain[n]);
    for(int dx=-3;dx<=3;dx++){
     float t=(a+dx-fx)/rad;
     float weight=sat(1.f-.356f*t*t);
     int id=cellIndex(a+dx,iy);
     scoured[id]+=wear*weight*weight;
     settled[id]+=deposit*weight*(.28f+fabsf(t));
    }
    mass-=drying;fx+=speed;
   }
  }
 }
}
uint8_t byte(float f){return uint8_t(sat(f)*255+.5f);}
}
int main(int argc,char**argv){
 if(argc!=2)return 2;
 pattern();storm();
 FILE*fp=fopen(argv[1],"wb");if(!fp)return 3;
 uint8_t head[18]={};head[2]=2;head[13]=head[15]=N>>8;head[16]=24;head[17]=0x20;
 if(fwrite(head,1,18,fp)!=18)return 4;
 uint8_t row[N*3];
 double sr=0,sg=0,sb=0;
 for(int y=0;y<N;y++){
  for(int x=0;x<N;x++){
   int n=cellIndex(x,y);
   float flow=1.f-expf(-scoured[n]*1.35f),grime=1.f-expf(-settled[n]*10.2f);
   float cut=sat((grain[n]*.68f+channel[n]*.32f+.127f*flow-.523f)*6.74f);
   row[3*x+2]=byte(flow);row[3*x+1]=byte(grime);row[3*x]=byte(cut);
   sr+=flow;sg+=grime;sb+=cut;
  }
  if(fwrite(row,1,sizeof(row),fp)!=sizeof(row))return 5;
 }
 if(fclose(fp))return 6;
 printf("Vertical runoff %dx%d seed 1600419 mean flow %.6f sediment %.6f exposed %.6f\n",N,N,sr/(N*N),sg/(N*N),sb/(N*N));
 return 0;
}
