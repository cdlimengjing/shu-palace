/* Output-referred finish for JinCheng. Run only after AgX and downsampling.
   No geometric changes or temporal sampling. Use the real camera haze and
   apply the same exposure curve to each frame, even across large moving objects.
   Build as a local shared library; see grade.py. No dependency on C++ runtimes. */
#include <stdint.h>
#include <math.h>
#ifdef _WIN32
# define API extern "C" __declspec(dllexport)
#else
# define API extern "C" __attribute__((visibility("default")))
#endif
static inline float clip(float x,float b=0,float t=1){return x<b?b:x>t?t:x;}
static inline float smooth(float a,float b,float x){
 float y=clip((x-a)/(b-a)); return y*y*(3.f-2.f*y);
}
static inline uint32_t hash32(uint32_t x){
 x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;
}
static inline float grain(uint32_t &v){
 v^=v<<13;v^=v>>17;v^=v<<5;
 return float((v&1023)+((v>>11)&1023)+(v>>22))*(1.f/512.f)-2.9970703125f;
}
static inline uint8_t write8(float v){return (uint8_t)clip(v+.5f,0.f,255.f);}
API int finish(unsigned char *src,int width,int height,int frame,
               float air,float lift,float sat,float strength,float texture){
 if(!src || width<=0 || height<=0 || frame<=0)return -1;
 float lut[256][4];
 // The middle point of the contrast adjustment is higher for the overcast sky.
 // Roll contrast out of the top of the negative so the brightest wet stone
 // retains its texture. Keep a few display levels at the toe of dark interiors.
 for(int k=0;k<256;k++){
  float y=float(k);
  float lo=1-smooth(7,98,y),hi=smooth(166,246,y);
  float black=1.8f*lo;
  float low=air*(y-151.f)*.247f*(1-.54f*hi)*smooth(1,112,y);
  float contrast=.048f*(y-97.f)*smooth(6,65,y)*(1-hi);
  float lights=lift*smooth(0,55,y)*(1-.92f*hi);
  lut[k][0]=y+strength*(black+low+contrast+lights-3.6f*hi);
  lut[k][1]=1.f+strength*(sat-1.f-.029f*hi);
  lut[k][2]=strength*(1.69f*lo-.62f*hi-.44f);
  lut[k][3]=texture*(.19f+.718f*smooth(3,60,y)*(1-.79f*hi));
 }
 float invw=2.f/width,invh=2.f/height;
 for(int j=0;j<height;++j){
  float y=(j+.5f)*invh-1.f;
  auto *ptr=src+j*width*3;
  uint32_t seed=hash32(uint32_t(frame)*1009421411u+uint32_t(j)*2747636419u+97221771u)|1u;
  for(int i=0;i<width;i++,ptr+=3){
   float x=(i+.5f)*invw-1.f;
   float radius=(x*x+.45f*y*y);
   float vig=1.f-.0195f*strength*radius*radius;
   float B=ptr[0],G=ptr[1],R=ptr[2];
   float base=(B*19+G*183+R*54)*(1.f/256.f);
   int k=(int)base;
   const float *v=lut[k];
   float t=v[0]+base-float(k);
   float light=vig*t+v[3]*grain(seed);
   float dr=R-base,db=B-base,dg=G-base;
   // Decrease intense vermilion selectively. Yellow plaster and human
   // complexions share only a small amount of the adjustment.
   float reds=clip((R-G-32.f)/58.f)*clip((B-G+38.f)/46.f);
   float chroma=vig*(v[1]-.071f*reds*strength);
   ptr[0]=write8(light+db*chroma+v[2]);
   ptr[1]=write8(light+dg*chroma+v[2]*.218f);
   ptr[2]=write8(light+dr*chroma-v[2]*.865f);
  }
 }
 return 0;
}
