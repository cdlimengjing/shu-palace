// Garden stones, metres normalised to a metre-high standing stone. Compute an
// irregular stratified field with through-holes, then place a vertex on the mean
// of the crossings in each active cell. The same lattice edge orders the quad.
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#ifdef _WIN32
#define SHU extern "C" __declspec(dllexport)
#else
#define SHU extern "C"
#endif
namespace garden {
inline float sat(float a){return fmaxf(0.f,fminf(1.f,a));}
inline float curve(float a){return a*a*(3.f-2.f*a);}
inline float mix(float a,float b,float c){return a+(b-a)*c;}
inline uint32_t mult(uint32_t a){a ^= a>>16; a*=0x7feb352d; a^=a>>15; a*=0x846ca68b; a^=a>>16; return a;}
inline float rnd(uint32_t h){return float(mult(h)&0xffffffu)*(2.f/16777216.f)-1.f;}
inline float n(float x,float y,float z,uint32_t seed){
  int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);
  float u=curve(x-i),v=curve(y-j),w=curve(z-k);
  const uint32_t X=13523717,Y=69484723,Z=93007;
  auto plane=[&](uint32_t h){
    return mix(mix(rnd(h),rnd(h+X),u),mix(rnd(h+Y),rnd(h+X+Y),u),v);
  };
  uint32_t h=uint32_t(i)*X+uint32_t(j)*Y+uint32_t(k)*Z+seed;
  return mix(plane(h),plane(h+Z),w);
}
inline float norm3(float x,float y,float z){return sqrtf(x*x+y*y+z*z);}
inline float unite(float a,float b,float w){
  float h=sat(.5f+.5f*(b-a)/w);return mix(b,a,h)-w*h*(1.f-h);
}
struct Sculpt {
  uint32_t seed;
  float k[32];
  Sculpt(uint32_t s):seed(s){for(int i=0;i<32;++i)k[i]=rnd(21*i+seed+99);}
  float field(float x,float y,float z) const {
    float bend=.101f*n(4.37f*x,4.76f*y,2.648f*z,seed+834);
    float u=x+.30f*(z-.234f)*k[0]+.091f*sinf(z*7.f+k[3]*3.f)+.54f*bend;
    float v=y+.159f*z*k[1]+.027f*cosf(9.f*z)+.41f*bend;
    float w=z+.091f*x+.076f*y+.28f*bend;
    auto ell=[&](float a,float b,float c,float i,float j,float l){
      return (norm3((u-a)/i,(v-b)/j,(w-c)/l)-1)*fminf(i,fminf(j,l));
    };
    float s=ell(.041f*k[2],0,.20f,.364f,.284f,.361f);
    s=unite(s,ell(.148f*k[4],.03f,.482f,.265f,.222f,.437f),.059f);
    s=unite(s,ell(.142f*k[5],-.07f,.793f,.222f+.06f*k[6],.205f,.259f),.081f);
    s=unite(s,ell(.21f+.054f*k[7],.046f,.567f+.08f*k[8],.153f,.185f,.275f),.043f);
    s=unite(s,ell(-.269f,.045f,.412f+.095f*k[9],.126f,.103f,.292f),.069f);
    if(s>.134f)return s;
    // Cleave passages through the body in one preferential direction. Erosion is irregular along each tunnel.
    for(int j=0;j<4;++j){
      const float cx[]={-.064f,.147f,-.226f,.014f};
      const float cz[]={.64f,.335f,.473f,.149f};
      const float cr[]={.090f,.082f,.049f,.052f};
      float X=u-cx[j]+.061f*k[j+10]+.19f*v*k[j+14]+.25f*bend;
      float Z=w-cz[j]+.058f*k[j+18]+.20f*v*k[22+j]-.43f*bend;
      float e=sqrtf(X*X+Z*Z*(.77f+.21f*k[26+j]))-cr[j]*(1+.26f*k[21+j]);
      s=-unite(-s,e,.023f);
    }
    float band=w+.086f*x-.057f*y;
    float g=.051f*n(7.61f*u,5.91f*v,8.21f*w,seed+82);
    g+=.022f*n(12.43f*x,11.8f*y,26.72f*band,seed+111);
    g+=.0119f*n(28.4f*x,23.9f*y,40.8f*band,seed+62);
    g+=.0044f*n(53.6f*x,44.6f*y,65.8f*band,seed+73);
    return s+.048f*bend+g+.013f*sinf(band*44.5f+k[3])+.026f*fabsf(n(22.85f*x,17.7f*y,6.37f*z,seed+43));
  }
};
}
SHU int rock(int side, int seed,float *verts,int *quads,int *nq){
 using namespace garden;
 if(side<14||side>152||!verts||!quads||!nq)return -1;
 const int step[]={1,side,side*side},count=side*side*side;
 float *field=(float*)malloc(count*sizeof(float));int *cells=(int*)malloc(count*sizeof(int));
 if(!field||!cells){free(field);free(cells);return -2;}
 Sculpt tool(seed);int nv=0,nf=0;
 auto pos=[&](int i,int a){return float(i)*1.67f/float(side-1)-(a==2?.369f:.835f);};
 for(int z=0;z<side;++z)for(int y=0;y<side;++y)for(int x=0;x<side;++x){
    int p=x+side*(y+side*z);cells[p]=-1;
    field[p]=(x*y*z==0||x==side-1||y==side-1||z==side-1)?1.f:tool.field(pos(x,0),pos(y,1),pos(z,2));
 }
 for(int z=0;z<side-1;++z)for(int y=0;y<side-1;++y)for(int x=0;x<side-1;++x){
   int p=x+side*(y+side*z);
   int index[8]={p,p+1,p+side,p+side+1,p+step[2],p+step[2]+1,p+step[2]+side,p+step[2]+side+1};
   int bits=0;for(int k=0;k<8;k++)if(field[index[k]]<0)bits|=1<<k;
   if(bits==0||bits==255)continue;
   float mid[3]={0,0,0};int n=0;
   for(int k=0;k<8;k++)for(int a=0;a<3;a++){
     if(k&(1<<a))continue;
     float va=field[index[k]],vb=field[index[k+(1<<a)]];
     if((va<0)==(vb<0))continue;
     for(int i=0;i<3;i++)mid[i]+=i==a?va/(va-vb):float((k>>i)&1);
     n++;
   }
   const int pt[]={x,y,z};
   for(int i=0;i<3;i++)verts[3*nv+i]=pos(pt[i],i)+1.67f/float(side-1)*mix(mid[i]/n,.5f,.077f);
   cells[p]=nv++;
   for(int i=0;i<3;i++)if((field[p]<0)!=(field[p+step[i]]<0)){
     int a=step[(i+1)%3],b=step[(i+2)%3];
     if(field[p]>=0){int t=a;a=b;b=t;}
     if(cells[p-a]<0||cells[p-b]<0||cells[p-a-b]<0)continue;
     quads[nf++]=cells[p];quads[nf++]=cells[p-a];quads[nf++]=cells[p-a-b];quads[nf++]=cells[p-b];
   }
 }
 free(field);free(cells);*nq=nf/4;return nv;
}
