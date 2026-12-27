// The south approach. A shallow surface runoff approximation, in metres.
// Same exported relief drives mud, worn paving, tyre cuts and pooled rain.
// The effective rainfall and compacted earth are reconstruction choices.
#include <stdint.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
constexpr int W=427,H=1601,N=W*H;
constexpr float step=.1f,left=-21.3f,bottom=-419.f;
using uint=uint32_t;
static float ground[N],water[N],flux[N],loss[N],compression[N],flag[N],saturation[N];
float sq(float x){return x*x;}
float sat(float x){return x<0.f?0.f:x>1.f?1.f:x;}
float f(float x){return x*x*(3-2*x);}
float ramp(float a,float b,float x){return f(sat((x-a)/(b-a)));}
float hash(int i,int j,int k){
 uint a=(uint)i*40503u+(uint)j*4131779u+(uint)k*1639363u;
 a^=a>>16;a*=0x7feb352du;a^=a>>15;a*=0x846ca68bu;a^=a>>16;
 return (a>>8)/16777216.f;
}
float lerp(float a,float b,float t){return a+t*(b-a);}
float n(float x,float y,int s){
 int i=(int)floorf(x),j=(int)floorf(y);
 float a=f(x-i),b=f(y-j);
 return lerp(lerp(hash(i,j,s),hash(i+1,j,s),a),lerp(hash(i,j+1,s),hash(i+1,j+1,s),a),b)-.5f;
}
float ribbon(float x,float w){float v=x/w;return 1.f/(1+v*v*(2+v*v));}
void terrain(int i,int j){
 int p=i+j*W;
 float x=left+i*step,y=bottom+j*step,q=fabsf(x);
 float side=x>0?1:-1;
 float creep=.38f*sinf(.1028f*y+.57f*side)+.51f*n(.043f*y+.47f*side,.127f*y,1)+.048f*sinf(1.221f*y);
 float rail=0,walk=0;
 for(int j=0;j<3;j++){
  float meander=n(.0371f*y,side*2.03f,15+j);
  float c=(j==0?9.91f:j==1?13.47f:16.34f)+creep+1.86f*meander+.248f*n(.131f*y,.56f*side,59+8*j);
  c+=.207f*sinf(y*.184f+j*3.11f+side*1.71f)+.068f*n(2.14f*x,.81f*y,85+j);
  // Long freight paths are discontinuous in the rutted soil. A
  // narrow one-wheeled cart does not cut a second parallel channel.
  float wheel=j==1?q-c:fabsf(q-c)-(.663f+.071f*side+.023f*j);
  wheel+=.078f*n(1.36f*x,.483f*y,90+j);
  float w=.119f+.11f*n(.334f*y,x*.89f,23+j);
  float reach=ramp(-.276f,.193f,n(.118f*y,.213f*side,157+31*j)+.324f*n(.394f*y,x*.147f,44+j));
  float pressure=(.53f+.845f*n(.46f*x,.28f*y,88+j))*(j==2?.26f:1.f)*(.063f+.937f*reach);
  rail+=pressure*(.78f*ribbon(wheel,w)+.39f*ribbon(wheel,w*2.60f));
  walk+=pressure*ribbon(q-c,.431f);
 }
 // Cross streets meet wheel ruts at the four gaps between rows of stalls.
 for(int k=0;k<4;k++){
  float yy=y+290.38f+k*34.14f+.22f*sinf(.434f*x+k*1.24f);
  float lane=ramp(4,12,q);
  yy+=.365f*n(.31f*q,k+.69f*side,6112);
  rail+=(.192f+.217f*n(.53f*q,.285f*y,91))*lane*ribbon(fabsf(yy)-.671f,.168f);
  walk+=.43f*lane*ribbon(yy,1.52f);
 }
 float grit=n(3.66f*x,3.14f*y,27);
 float patch=n(.683f*x,.591f*y,28);
 float spread=n(.16f*x,.123f*y,29);
 float stones=ramp(7.83f,6.01f,q+.716f*patch+.58f*spread)*ramp(-414.f,-409.16f,y);
 flag[p]=stones;
 float gutter=.0067f*ribbon(q-18.74f+.19f*patch,.362f);
 float mud=.0135f-.00088f*(q-7.f)+.0243f*spread+.016f*patch+.00716f*n(1.327f*x,1.883f*y,26)+.0048f*grit;
 mud-=.0187f*rail+.0029f*walk+gutter;
 float worn=ramp(-.08f,.255f,n(.47f*x,.22f*y,277));
 mud+=.0058f*n(2.28f*x,2.90f*y,916)+.0057f*worn*n(1.522f*x,.46f*y,963);
 float high=.0182f-.00069f*q+.0081f*spread+.004f*patch+.0019f*grit+.0024f*n(1.72f*x,.349f*y,64);
 high-=.00237f*walk+.00261f*ribbon(q-4.72f+.18f*creep,.37f);
 // Smooth out the vertical joint where the historic bridge aprons begin.
 float stoneEnd=ramp(-293.f,-288.91f,y);
 high=lerp(high,.0184f+.0023f*sinf(.83f*x+.55f*y),stoneEnd);
 float apron=7.1f+12.f*ramp(-287.f,-258.f,y)+.32f*patch;
 float covered=ramp(-289.03f,-288.76f,y)*ramp(apron+1.f,apron-1.f,q);
 float z=lerp(mud,high,stones);
 if((q<8.41f || y>-290.f) && !covered)z=fmaxf(.0051f,z);
 z=lerp(z,.0052f,covered);
 z-=.041f*ramp(20.47f,21.31f,q)+.044f*ramp(-416.89f,-419.f,y);
 ground[p]=z;
 compression[p]=sat(.091f+.927f*rail+.33f*walk);
 float shelter=ramp(16.21f,19.28f,q)*ramp(-.224f,.267f,n(1.3f, .194f*y,74));
 float rain=.00211f+.000989f*spread+.000792f*patch;
 rain*=1-.66f*shelter;
 rain+=.0034f*ribbon(q-16.94f,.244f)*shelter;
 rain*=1-.89f*covered;
 water[p]=rain;
 loss[p]=(1.55e-6f+3.5e-6f*(.53f+patch)+1.6e-6f*hash(i,j,526))*(1-.67f*compression[p])*(1-.51f*stones);
}
inline void exchange(int a,int b){
 float dh=(ground[b]+water[b])-(ground[a]+water[a]);
 float stepFlux=dh>0?fminf(dh*.217f,water[b]*.246f):fmaxf(dh*.217f,-water[a]*.246f);
 flux[a]+=stepFlux;flux[b]-=stepFlux;
}
int main(int argc,char**argv){
 if(argc!=2)return 2;
 double rain=0,drain=0,soak=0,total=0;
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){terrain(i,j);rain+=water[i+W*j];}
 for(int t=0;t<247;t++){
  memset(flux,0,sizeof flux);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   int k=i+j*W;
   if(i+1<W)exchange(k,k+1);
   if(j+1<H)exchange(k,k+W);
  }
  for(int k=0;k<N;k++){
   float h=water[k]+flux[k];
   if(h<-1.e-7f||!isfinite(h))return 6;
   float a=fminf(loss[k],h);
   h-=a;soak+=a;
   saturation[k]=fmaxf(saturation[k],h);
   if(k%W==0||k%W==W-1||k<W||k>=N-W){drain+=h;h=0;}
   water[k]=h;
  }
 }
 FILE* stream=fopen(argv[1],"wb");if(!stream)return 3;
 int pooled=0,road=0;float maximum=0;
 for(int k=0;k<N;k++){
  float h=water[k];total+=h;
  if(h>maximum)maximum=h;
  if(flag[k]<.5f){road++;if(h>.002f)pooled++;}
  const float data[]={ground[k],h,compression[k],saturation[k],flag[k]};
  if(fwrite(data,sizeof(float),5,stream)!=5)return 4;
 }
 if(fclose(stream)!=0)return 5;
 double err=fabs(total+soak+drain-rain)/rain;
 printf("{\"shape\":[%d,%d,5],\"origin\":[-21.3,-419],\"pitch_m\":0.1,\"steps\":247,\"rain_m3\":%.8f,\"infiltration_m3\":%.8f,\"drain_m3\":%.8f,\"retained_m3\":%.8f,\"errorRatio\":%.10g,\"peak_mm\":%.5f,\"mudAbove2mm\":%.6f}\n",H,W,rain*.01,soak*.01,drain*.01,total*.01,err,maximum*1000,pooled/(double)road);
 return err<.00001&&maximum<.066?0:7;
}
