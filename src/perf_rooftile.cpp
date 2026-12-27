// Drip tile from a hand-pressed mould. Coordinates are millimetres.
// A single skin covers both the field and the low relief. No floating ornament.
// The output channels carry relief, broken glaze and a path washed by runoff.
#include <stdio.h>
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
namespace shu {
constexpr int W=153,H=161,variants=12;
constexpr float PI=3.14159265358979f;
struct Sample { float u,v,z,sculpt,biscuit,wash; };
struct Point {float x,y,r;};
struct Segment { Point a,b; float damper; };
static Sample d[H][W];
static Segment motifs[720];
static int count=0;
inline float sq(float x){return x*x;}
inline float sat(float x){return fminf(1.f,fmaxf(0,x));}
inline float smooth(float x){x=sat(x);return x*x*(3-2*x);}
inline float bell(float v){return v>3.74f||v< -3.74f?0:expf(-v*v);}
inline float blend(float x, float y, float t){return x+(y-x)*t;}
inline float dot(float x,float y,float a,float b){return x*a+y*b;}
inline float stroke(float x,float y,const Segment &s){
 const Point &a=s.a, &b=s.b;
 float X=b.x-a.x,Y=b.y-a.y,dx=x-a.x,dy=y-a.y;
 float t=sat(dot(X,Y,dx,dy)/(X*X+Y*Y+.00001f));
 float r=blend(a.r,b.r,t);
 return s.damper*sqrtf(fmaxf(0.f,r*r-sq(dx-t*X)-sq(dy-t*Y)));
}
void path(Point a,Point b,float strength){
 if(count>=720)abort();
 motifs[count++]={a,b,strength};
}
void curve(Point a,Point b,Point c,Point e,float strength){
 Point old=a;
 for(int k=1;k<=25;++k){
  float t=k/25.f,i=1.f-t,ca=i*i*i,cb=3*i*i*t,cc=3*i*t*t,cd=t*t*t;
  Point p={ca*a.x+cb*b.x+cc*c.x+cd*e.x,ca*a.y+cb*b.y+cc*c.y+cd*e.y,ca*a.r+cb*b.r+cc*c.r+cd*e.r};
  path(old,p,strength);old=p;
 }
}
void mould(int n) {
 count=0;
 float drift=1.42f*sinf(n*1.52f);
 // A central lotus bud, slender ribs and the two old tendril scrolls.
 for (int sign=-1;sign<=1;sign+=2){
  float s=sign;
  curve({0,144,1.3f},{-3*s,120,1.9f},{8*s,112,3.8f},{5*s,86,1.8f},1.42f);
  curve({0,123,1.2f},{9*s,111,3.4f},{25*s,103,7.3f},{24*s,86,.32f},1.30f);
  curve({0,117,.3f},{12*s,103,5.6f},{23*s,95,2.1f},{26*s,76,.44f},1.12f);
  curve({5*s,102,2.2f},{3*s,89,6.95f},{13*s,83,4.7f},{0,64,1.65f},1.31f);
  curve({7*s,91,2.3f},{42*s,82,3.73f},{73*s,86,4.38f},{68*s,51,2.23f},1.45f);
  curve({46*s,79,1.81f},{60*s,74,7.1f},{61*s,61,3.52f},{54*s,57,.56f},1.09f);
  curve({38*s,81,1.5f},{51*s,86,3.56f},{44*s,94,5.1f},{30*s,101,.57f},1.31f);
  Point last={68*s,51,2.48f};
  for (int j=1;j<=49;++j){
   float t=j/49.f,angle=t*2*PI*1.28f,rad=28.f*(1-.841f*t);
   Point p={(40+rad*cosf(angle))*s,51.f-rad*sinf(angle)*.92f+drift*t,
    2.67f+.77f*sinf(1.87f*PI*t)+1.55f*t*t};
   path(last,p,1.33f);last=p;
  }
  curve({0,69,1.93f},{6*s,53,4.55f},{3*s,43,3.71f},{0,25,.8f},1.514f);
  curve({0,52,.74f},{4*s,34,4.1f},{15*s,28,5.1f},{30*s,22,.59f},1.38f);
  curve({59*s,29,1.87f},{66*s,22,5.7f},{76*s,28,3.24f},{76*s,40,.44f},1.26f);
 }
}
void fire(int n) {
 mould(n);
 const float seed=n*2.85f+.39f;
 float lo=200.f,hi=-20.f;
 int flakes=0;
 for(int j=0;j<H;++j)for(int i=0;i<W;++i){
  float t=j/float(H-1),s=i*2.f/(W-1)-1;
  float y=186.f*t;
  float lower=smooth((t-.495f)/.117f);
  float half=blend(101.f-23.4f*t-25.3f*t*t,1.7f+174.f*(1.f-t),lower);
  float dx=(.75f*sinf(7*t+seed)+.97f*sinf(t*3+seed*3))*t*(1.f-t)*2.8f;
  float x=s*half;
  float u=x+dx+(.313f*sinf(y*.365f+seed)+.86f*cosf(.09f*y+2*seed))*powf(fabsf(s),4.f)*(1.f-t);
  float v=y+(.87f*sinf(s*5.f+seed)+.63f*cosf(s*12.f+seed*3))*(1.f-t);
  // Wear collects near ridges, displaced by the irregular firing and not by the camera.
  float a=x+.59f*sinf(.084f*v+.038f*x+seed)+.38f*cosf(x*.183f+seed);
  float b=y+.54f*cosf(v*.112f-x*.094f+seed)+.33f*sinf(y*.243f+seed);
  float r=fminf(b,(half-fabsf(a))*blend(.974f,.731f,lower));
  float relief=0.f;
  if(r>10.f&&b<152.f) {
   for(int k=0;k<count;++k){
    const auto &m=motifs[k];
    if(fabsf(m.a.x-a)>12||fabsf(m.a.y-b)>12)continue;
    relief=fmaxf(relief,stroke(a,b,m));
   }
  }
  float rim=5.5f*bell((r-5.31f)/3.43f)+2.36f*bell((r-12.72f)/1.93f);
  float bud=5.57f*bell(x/6.89f)*bell((b-86.5f)/12.f);
  float wet=bell((x-2.91f*sinf(y*.068f+seed))/(4.f+.069f*y))*smooth((y-11)/54);
  float crest=fmaxf(relief+bud,rim);
  float clay=0;
  for(int m=0;m<8;++m){
   float yc=12.f+145.f*(.5f+.5f*cosf(seed+52.753f*m));
   float width=1.2f+1.23f*(1.f+cosf(seed*1.97f+m));
   float xc=2.15f+3.1f*cosf(seed+2.64f*m);
   float cr=(half-((n+m)%2?x:-x)-xc)/width;
   float cv=(b-yc)/(width*1.73f);
   float g=cr*cr+cv*cv+.151f*cosf(x*2.8f+b);
   if(m==0&&n%4==1)g*=.34f;
   clay=fmaxf(clay,smooth((1.12f-g)/.91f));
  }
  clay*=smooth((181.f-y)/6.f);
  float bend=1.28f*sinf(a*.024f+seed)*cosf(b*.034f+seed*.42f)+.36f*sinf(a*.119f+b*.138f+seed);
  float depth=(110.6f+12.9f*t-7.53f*s*s*(1-t)+bend*(1-t)+crest*(1.f-.78f*clay)
       -2.37f*clay-1.42f*bell(r/1.76f));
  depth=blend(depth,123.0f,smooth((t-.966f)/.034f));
  d[j][i]={u,v,depth,crest/6.7f,clay,wet};
  lo=fminf(lo,depth);hi=fmaxf(hi,depth);flakes+=clay>.22f;
 }
 if(!(hi<142&&lo>90&&flakes>2)){fprintf(stderr,"broken ceramic %.3f %.3f %d\n",lo,hi,flakes);abort();}
}
}
int main(int argc,char **argv){
 using namespace shu;
 if(argc!=2)return 1;
 FILE *f=fopen(argv[1],"wb");if(!f)return 2;
 int header[]={variants,W,H,6};
 if(fwrite(header,sizeof(int),4,f)!=4)return 3;
 for(int i=0;i<variants;++i){
  fire(i);if(fwrite(&d[0][0],sizeof(Sample),W*H,f)!=W*H)return 4;
 }
 printf("{\"tiles\":%d,\"width\":%d,\"height\":%d,\"samples\":%d}\n",variants,W,H,variants*W*H);
 return fclose(f)?5:0;
}
