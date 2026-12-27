// Real-valued, linear free-surface response to moving pressure patches.
// Dispersion in deep water: omega^2 = g*k + sigma*k^3/rho.
// FFT domain 12 by 12 m. Advance the oscillator at each spatial frequency
// analytically with the applied force held at its mid-interval value.
// Output is elevation in metres. The film uses the displaced surface itself.
#include <stdio.h>
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
namespace kelvin {
constexpr int N=512,COUNT=N*N;
constexpr float L=12.f,x0=158.5f,y0=254.f,tau=6.283185307179586f;
struct C {float r,i;};
inline C operator+(C a,C b){return {a.r+b.r,a.i+b.i};}
inline C operator-(C a,C b){return {a.r-b.r,a.i-b.i};}
inline C operator*(C a,float b){return {a.r*b,a.i*b};}
inline C operator*(C a,C b){return {a.r*b.r-a.i*b.i,a.i*b.r+a.r*b.i};}
inline C cis(float a){return {cosf(a),sinf(a)};}
inline float sq(float a){return a*a;}
inline float smooth(float t){t=fmaxf(0,fminf(1,t));return t*t*(3-2*t);}
struct Op {float c,s,v,l,d;};
static Op step[COUNT];
static C force[COUNT],elev[COUNT],vel[COUNT],out[COUNT],omega[N];
static int rev[N];static float line[N],block[COUNT],bins[N];
void prepare(){
 for(int k=0;k<N;k++) {
  omega[k]=cis(k*tau/N);
  bins[k]=tau*(k<N/2?k:k-N)/L;
  int v=0;
  for(int j=k,a=N;a>1;a>>=1,j>>=1)v=v*2+(j&1);
  rev[k]=v;
  line[k]=smooth(fminf(k,N-1-k)*9.5f/N);
 }
 for(int y=0;y<N;y++)for(int x=0;x<N;x++) {
  float k=sqrtf(sq(bins[x])+sq(bins[y]));
  float w=sqrtf(9.81f*k+.0000728f*k*k*k);
  float dt=1.f/24;
  float d=expf(-(.632f+.00186f*k+.000116f*k*k)*dt);
  float c=cosf(w*dt),s=sinf(w*dt);
  step[x+N*y]={c*d,w>0?s*d/w:0,-s*d*w,1-c,d};
 }
}
void transform(C* p) {
 for(int i=0;i<N;i++)if(i<rev[i]){C b=p[i];p[i]=p[rev[i]];p[rev[i]]=b;}
 for(int h=1;h<N;h<<=1) {
  int stride=N/(2*h);
  for(int u=0;u<N;u+=2*h)for(int j=0;j<h;j++){
   C a=p[u+j],b=p[u+j+h]*omega[stride*j];
   p[u+j]=a+b;p[u+j+h]=a-b;
  }
 }
}
void to_world(){
 for(int j=0;j<COUNT;j++)out[j]=elev[j];
 for(int y=0;y<N;y++)transform(out+y*N);
 C col[N];
 for(int x=0;x<N;x++) {
  for(int y=0;y<N;y++)col[y]=out[x+y*N];transform(col);
  for(int y=0;y<N;y++)block[x+y*N]=line[x]*line[y]*col[y].r;
 }
}
void load(float x,float y,float a,float sx,float sy,float depth) {
 // A normalised projected Gaussian expressed as Fourier series coefficients.
 if(fabsf(depth)<.00013f)return;
 C xs[N],ys[N];
 for(int j=0;j<N;j++){xs[j]=cis(-bins[j]*(x-x0));ys[j]=cis(-bins[j]*(y-y0));}
 float c=cosf(a),s=sinf(a),w=-depth*tau*sx*sy/(L*L);
 int band=int(fminf(N*.5f-1,ceilf(L*4.5f/(tau*fminf(sx,sy)))));
 for(int j=-band;j<=band;j++) {
  int v=j&(N-1);float k=bins[v];
  C m=ys[v]*w;
  for(int i=-band;i<=band;i++) {
   int u=i&(N-1);float f=bins[u];
   float d=sq(sx*(c*f+s*k))+sq(sy*(c*k-s*f));
   if(d>19)continue;
   force[v*N+u]=force[v*N+u]+xs[u]*m*expf(-.5f*d);
  }
 }
}
void apply(float *r,int k){
 float x=r[0],y=r[1],a=r[2],speed=r[3],phase=r[4],dip=r[5];
 float c=cosf(a),s=sinf(a),size=k?1.07f:1.f;
 // Displaced volume of the torso, shoulder and stern.
 load(x,y,a,.122f*size,.071f*size,.024f*size+.0023f*sinf(phase*2));
 load(x+.104f*c,y+.104f*s,a,.055f,.054f,.0041f+.0053f*dip);
 load(x-.154f*c,y-.154f*s,a,.052f,.054f,-.0038f*speed);
 for(int m=-1;m<=1;m+=2) {
  float u=phase+(m==-1?.5f*tau:0),d=-.081f-.097f*sinf(u);
  float p=fmaxf(0,cosf(u));
  float side=m*(.081f+.027f*sinf(u));
  load(x+d*c-side*s,y+d*s+side*c,a+.39f*m,.046f,.034f,.0094f*p*p*(.25f+speed));
 }
 if(dip>.67f)load(x+.306f*c,y+.306f*s,a,.032f,.022f,(dip-.67f)*.019f);
}
int run(const char* in,const char* name) {
 FILE *file=fopen(in,"rb");if(!file)return 2;
 int hdr[3];if(fread(hdr,sizeof(int),3,file)!=3||hdr[0]!=120||hdr[1]!=-240||hdr[2]!=1531)return 3;
 static float poses[1531][14];
 if(fread(poses,sizeof(float),14*1531,file)!=14*1531)return 4;
 fclose(file);file=fopen(name,"wb");if(!file)return 5;
 prepare();int count=0;float hi=-1,lo=1;
 for(int t=-235;t<=1235;t+=5){
  for(int i=0;i<COUNT;i++)force[i]={0,0};
  for(int k=0;k<2;k++)apply(&poses[t+238][7*k],k);
  force[0]={0,0};
  for(int i=0;i<COUNT;i++) {
   Op o=step[i];C e=elev[i],v=vel[i],p=force[i];
   elev[i]=e*o.c+v*o.s+p*o.l;
   vel[i]=(e-p)*o.v+v*o.c;
  }
  if(t< -40)continue;
  to_world();
  for(int j=0;j<COUNT;j++){if(!isfinite(block[j]))return 6;lo=fminf(lo,block[j]);hi=fmaxf(hi,block[j]);}
  if(fwrite(block,sizeof(float),COUNT,file)!=COUNT)return 7;
  if(++count%32==0)printf("samples %d, min %.5fm, max %.5fm\n",count,lo,hi);
 }
 fclose(file);
 return count==256?0:8;
}
}
int main(int argc,char**argv){return argc==3?kelvin::run(argv[1],argv[2]):1;}
