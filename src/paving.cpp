/* A street-scale microtopography and shallow water model for the south bank.
   Output contains the stone datum z, settled rain surface z+h, x and y metres.
   The solver is in metres, calibrated to visible wear, not to an archaeological survey.
   Public domain project code. C++20, standard C runtime only. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
constexpr int W=1537,H=361,N=W*H;
constexpr float dx=1.f/48;
using u32=uint32_t;
inline float sat(float v){return v<0?0:v>1?1:v;}
inline float soft(float v){return v*v*(3-2*v);}
inline float ramp(float a,float b,float v){return soft(sat((v-a)/(b-a)));}
inline float sq(float x){return x*x;}
float rng(u32 i){i^=i>>16;i*=0x7feb352du;i^=i>>15;i*=0x846ca68bu;i^=i>>16;return (i>>8)/16777216.f;}
float at(int i,int j,int seed){return rng(750133U*i+17737963U*j+seed*357811U);}
float lerp(float a,float b,float t){return a+(b-a)*t;}
float field(float x,float y,int seed){
 int i=(int)floorf(x),j=(int)floorf(y);float fx=soft(x-i),fy=soft(y-j);
 return lerp(lerp(at(i,j,seed),at(i+1,j,seed),fx),lerp(at(i,j+1,seed),at(i+1,j+1,seed),fx),fy);
}
float base[N],water[N],change[N],infiltration[N],velocity[N];
int main(){
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int p=j*W+i;
  float x=i*dx,y=j*dx, dxl=.118f*sinf(.657f*x+.016f*x*x)+.18f*cosf(1.13f*x);
  float line=y-3.94f-dxl+.19f*(field(x*.61f,y*.452f,10)-.5f);
  float depress=fmaxf(expf(-sq((line-.593f)/.169f)),expf(-sq((line+.593f)/.188f)));
  float fracture=field(x*.494f,y*.81f,13);
  float erosion=.083f*field(.193f*x,1.55f*y,5)+field(x*1.87f,2.2f*y,1)*.162f+.757f*field(x*.62f,y*.81f,2);
  float fall=.0046f*fabsf(y-3.94f);
  float runoff=expf(-sq((y-6.91f)/.206f));
  base[p]=.0483f-fall+.029f*(erosion-.5f)-depress*(.001f+.005f*fracture)*ramp(.20f,.69f,field(x*.45f,y*.656f,66))-.007f*runoff;
  base[p]+=.0031f*(field(3.54f*x,7.52f*y,19)-.5f)+.0027f*(field(13.12f*x,9.12f*y,12)-.5f);
  float shelter=ramp(.6f,2.73f,y);
  water[p]=(.00078f+.00239f*field(x*.66f,y*.334f,53))*shelter+.0011f*runoff;
  infiltration[p]=.0000031f+.0000035f*at(i,j,22)+.0000091f*(1-shelter);
 }
 // Conservative face exchange, allowing small sinks where the flags are cracked.
 for(int it=0;it<169;it++){
  memset(change,0,sizeof(change));
  for(int p=0;p<N;p++){
   float z=base[p]+water[p];
   for(int axis=0;axis<2;axis++){
    if((axis==0 && p%W==W-1)||(axis==1 && p>=N-W))continue;
    int q=p+(axis==0?1:W);
    float dif=z-(base[q]+water[q]);
    float flow=.235f*(dif>0?fminf(dif,water[p]):-fminf(-dif,water[q]));
    change[p]-=flow;change[q]+=flow;velocity[p]+=fabsf(flow);
   }
  }
  for(int p=0;p<N;p++)water[p]=fmaxf(0,water[p]+change[p]-infiltration[p]);
 }
 FILE*out=fopen("records/bed.f32","wb");
 if(!out)return 2;
 int count=0;float maxdepth=0,run=0;
 for(int i=0;i<N;i++){
  const float row[3]={base[i],base[i]+water[i],velocity[i]};
  if(fwrite(row,sizeof(float),3,out)!=3)return 3;
  if(water[i]>.00215f)count++;
  run+=water[i];maxdepth=fmaxf(maxdepth,water[i]);
 }
 fclose(out);
 printf("Street: %d x %d at 1/48 m. depth > 2.15mm: %.3f%%, peak %.2fmm, mean %.3fmm\n",W,H,count*100.f/N,maxdepth*1000.f,run*1000/N);
 return 0;
}
