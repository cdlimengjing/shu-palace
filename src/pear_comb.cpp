// Hand comb, partings and loose temple hairs. Distances are mm.
// The paths are sampled from a projection on the user's actual 3D skull.
// No shader or image files are inputs. File format is raw float XYZ-radius
// samples in hair-major order, 42 knots per filament.
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <math.h>
namespace {
constexpr int N=256,H=65,S=42;
constexpr double TAU=6.283185307179586;
struct V{
 float x,y,z;
 V operator+(const V& q)const{return {x+q.x,y+q.y,z+q.z};}
 V operator-(const V& q)const{return {x-q.x,y-q.y,z-q.z};}
 V operator*(double t)const{return {float(x*t),float(y*t),float(z*t)};}
 double length()const{return sqrt(x*x+y*y+z*z);}
 V unit()const{return (*this)*(1./fmax(.000001,length()));}
};
struct Record{float x,y,z,r;};
struct Anchor{V pt,n;};
Anchor h[N][H];
uint32_t seed=16002123;
uint32_t num(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
double rand01(){return double(num())/4294967296.;}
double ranged(double a,double b){return a+(b-a)*rand01();}
double clamp(double t){return fmax(0.,fmin(1.,t));}
double smooth(double t){t=clamp(t);return t*t*(3.-2.*t);}
V blend(V a,V b,double t){return a+(b-a)*t;}
V cubic(V p,V q,V s,V r,double t){
 return q+((s-p)+((p*2.-q*5.+s*4.-r)+(q*3.-s*3.+r-p)*t)*t)*(.5*t);
}
Anchor row(int az,double t){
 int j=(az+N*4)%N;
 double k=clamp(t)*(H-1);
 int v=int(fmin(k,H-2));k-=v;
 Anchor a=h[j][v>0?v-1:0],b=h[j][v],c=h[j][v+1],d=h[j][v<H-2?v+2:H-1];
 return {cubic(a.pt,b.pt,c.pt,d.pt,k),blend(b.n,c.n,k)};
}
Anchor read(double u,double t){
 double z=u*N;int j=int(floor(z));double e=z-j;
 Anchor a=row(j-1,t),b=row(j,t),c=row(j+1,t),d=row(j+2,t);
 return {cubic(a.pt,b.pt,c.pt,d.pt,e),blend(b.n,c.n,e).unit()};
}
void fibre(FILE *out,double root,double bulk,double offset,bool stray,bool down){
 double var=ranged(.002,.009);
 double ab=TAU*root,phase=ranged(0,TAU);
 double leave=stray?ranged(.065,.55):(.885+rand01()*.114);
 if(down)leave=ranged(.047,.149);
 double start=down?ranged(.068,.165):stray?ranged(.0,.089):ranged(.0,.027);
 double height=stray?ranged(1.0,12.0):ranged(.29,1.22);
 double radius=ranged(.031,.062)*(stray?.73:1.);
 double splay=ranged(-.009,.009);
 double tiny=ranged(-.00175,.00175);
 double curl=ranged(.7,1.86);
 V drift={float(ranged(-7.,7.)),float(ranged(-8.,4.)),float(ranged(-4.,5.))};
 Record buff[S];
 for(int j=0;j<S;j++){
    double t=j/(S-1.);
    double w=start+leave*t;
    double weave=(.019*sin(2*ab+.43)+.0081*sin(6*ab-.47))*sin(TAU*.43*w);
    weave+=.0049*sin(29*ab+.8)*sin(TAU*.67*w);
    weave+=.0076*sin(13*ab+2.6*w)*sin(TAU*.48*w)*smooth(.91-w);
    weave+=tiny*sin(w*TAU*1.39+phase);
    double q=root+weave+splay*t+var*t*t*.14;
    if(down){q=root+splay*t*t;w=start*(1.-t)+leave*t*.26;}
    Anchor a=read(q,w);
    double b=bulk*(.73+.27*cos(12.*w+ab*3.1))+offset;
    double lift=b+(.26+.53*height)*sin(TAU*.5*t)+.18*cos(w*TAU*4.+phase);
    if(stray)lift+=height*sin(t*TAU*.62)*(.81+.22*sin(t*6.79+phase));
    lift=lift*smooth(t*13.9)-.77*(1.-smooth(t*18.));
    lift-=smooth((t-.86)/.14)*(stray?.72:1.55);
    V p=a.pt+a.n*lift;
    if(stray)p=p+drift*(t*t*curl)+V{0,0,-1}*(3.92*t*t*t);
    if(down)p=p+a.n*(1.9*t)+V{1,0,0}*(1.27*t*sin(phase+2.9*t))+V{0,0,-1}*((18.+offset*8.6)*t*t);
    double r=radius*(.68+.46*smooth(t*9.))*(1.-.96*smooth((t-(stray?.38:.73))/(stray?.62:.27)));
    buff[j]={p.x,p.y,p.z,float(r)};
 }
 fwrite(buff,sizeof(Record),S,out);
}
}
int main(int argc,char **argv){
 if(argc!=3)return 5;
 FILE* in=fopen(argv[1],"rb");if(!in)return 2;
 if(fread(h,sizeof(Anchor),N*H,in)!=N*H)return 3;
 fclose(in);
 FILE* out=fopen(argv[2],"wb");if(!out)return 4;
 for(int k=0;k<784;k++){
  double u=(k+rand01())/784.;
  double run=.7+.49*cos(u*TAU*17.)+.36*cos(u*TAU*11.+2.13)+.29*sin(u*TAU*41);
  int n=16+int(rand01()*17.);
  for(int j=0;j<n;j++)
   fibre(out,u+ranged(-.00139,.00139),run,ranged(-.12,1.65),false,false);
 }
 for(int k=0;k<710;k++)fibre(out,rand01(),.32,ranged(-.34,1.57),true,false);
 for(int k=0;k<425;k++)fibre(out,ranged(.136,.205)*(k%2?1.:-1.),.43,ranged(-.18,1.72),false,true);
 printf("%ld fibres x %d control points\n",long(ftell(out)/(S*sizeof(Record))),S);
 int error=ferror(out);fclose(out);return error;
}

