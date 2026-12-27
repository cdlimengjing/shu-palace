/* JinCheng. Shallow free surface velocity, SI units. C++20, libc only.
   Current is interpretive, not a surveyed discharge. +/-Y are north/south.
   One-metre-order depth, low Froude number. Fixed stream function on the two
   quays and six pier cross sections, open west/east planes. Solve for the
   correction to the wall-friction inlet by red-black SOR. Add a wake deficit
   and recirculating, shed eddies in stream-function space (not velocities).
   Face fluxes telescope exactly, including around the corners of each solid.
   This is a kinematic surface model and not a pressure-resolved CFD study. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
constexpr int W=961,H=372,N=W*H;
constexpr double dx=.10, x0=-42., y0=-18.55,V=.418;
static double a[N],p[N],bg[H],sill[N],eta[N];
static int8_t solid[N];
static float out[N][4];
static double clamp1(double x){return fmax(0.,fmin(1.,x));}
static double eased(double x){x=clamp1(x);return x*x*(3.-2.*x);}
static double sq(double x){return x*x;}
static double half(int k){return k==0?4.7:3.8;}
static double wall(double y){return V*(.229+.771*(1-exp(-fmax(0.,18.55-fabs(y))*.689)));}
static void solve(){
 bg[0]=0;
 for(int j=1;j<H;j++)bg[j]=bg[j-1]+wall(y0+dx*(j-.5))*dx;
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int n=i+j*W;
  double x=x0+i*dx,y=y0+j*dx;
  for(int k=-1;k<=1;k++){
   if(fabs(x-18.*k)>half(k)+.0001)continue;
   if(fabs(fabs(y)-6.35)<.851){
    solid[n]=1;a[n]=bg[y>0?249:122]-bg[j];
   }else if(fabs(y)>18.149){
    solid[n]=1;a[n]=bg[y>0?H-1:0]-bg[j];
   }
  }
  if(!i||!j||i==W-1||j==H-1)solid[n]=1;
 }
 for(int pass=0;pass<2900;pass++){
  double d=0;
  for(int b=0;b<2;b++)for(int j=1;j<H-1;j++)for(int i=1+((j+b)&1);i<W-1;i+=2){
   int n=i+j*W;
   if(!solid[n]){
    double u=.25*(a[n-1]+a[n+1]+a[n-W]+a[n+W])-a[n];
    d=fmax(d,fabs(u));a[n]+=1.9577*u;
   }
  }
  if(pass%100==0&&d<7.e-9){printf("sor %d residual %.9g\n",pass,d);break;}
  if(pass==2899&&d>5.e-6)exit(4);
 }
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int n=i+j*W;
  double x=x0+i*dx,y=y0+j*dx;
  p[n]=bg[j]+a[n];
  if(solid[n])continue;
  double mask=1;
  for(int k=-1;k<=1;k++){
   double r=x-18*k-half(k),l=x-18*k+half(k),u=fabs(y)-6.35;
   double clearance=hypot(fmax(0.,fmax(-l,r)),fmax(0.,fabs(u)-.85));
   mask*=eased(clearance/1.21);
   // Sharp upstream nose, turbulent shear layer and broader downstream wake.
   if(r>0.){
    double w=.81+.082*fmin(11.,r);
    double gate=eased(r/.92)*eased((14.-r)/6.);
    if(k<1)gate*=eased((18-half(k)-half(k+1)-r)/2.35);
    // In the wake centre, reduce u; recover the discharge at both shoulders.
    p[n]-=gate*copysign(1.,y)*u*.465*exp(-.68*sq(u/w)-.177*r);
    eta[n]+=gate*exp(-.141*r)*(.89*exp(-2*sq((fabs(u)-w)/(.46+.042*r)))+.56*exp(-.912*sq(u/w)));
   }
   eta[n]+=1.18*exp(-sq(clearance/.59));
  }
  sill[n]=mask*eased((18.55-fabs(y))/.92)*eased((x-x0)/4)*eased((54-x)/4);
 }
}
static double topflux,errmax;
static void write_field(FILE*f,double time){
 static double tmp[N];
 memcpy(tmp,p,sizeof(p));
 for(int k=-1;k<=1;k++)for(int sign=-1;sign<=1;sign+=2)for(int ed=-2;ed<12;ed++){
  int sg=((ed+9+k)&1)?sign:-sign;
  double xx=18.*k+half(k),d=.314*time+1.806*ed+.413*sign+.37*k;
  double x=xx+d,y=sign*6.35+sg*(.528+.11*sin(d*1.42+k));
  double w=.51+.041*d;
  if(d<0||d>14)continue;
  double scale=sg*.118*eased(d/1.34)*exp(-.129*d)*eased((14-d)/4.5);
  if(k<1)scale*=eased((18-half(k)-half(k+1)-d)/2.6);
  int ii=(int)((x-x0)/dx),jj=(int)((y-y0)/dx);
  for(int j=jj-31;j<jj+32;j++)for(int i=ii-42;i<ii+43;i++){
   if(i<=0||i>=W-1||j<=0||j>=H-1||x0+dx*i<=xx)continue;
   int n=j*W+i;
   tmp[n]+=sill[n]*scale*exp(-sq((x0+dx*i-x)/(w*1.43))-sq((y0+dx*j-y)/w));
  }
 }
 double fastest=0,slowest=10;
 for(int i=0;i<W;i++){
  double flux=0;
  for(int j=0;j<H;j++){
   int n=i+j*W;
   double u=(tmp[n+(j<H-1?W:0)]-tmp[n-(j?W:0)])/(dx*((j>0)+(j<H-1)));
   double v=(tmp[n-(i?1:0)]-tmp[n+(i<W-1?1:0)])/(dx*((i>0)+(i<W-1)));
   double speed=hypot(u,v);
   if(j>0)flux+=tmp[n]-tmp[n-W];
   if(solid[n]&&i>0&&i<W-1)u=v=0;
   // A subgrid cap regularises the mathematical singularity at a sharp tip.
   if(speed>.82){u*=.82/speed;v*=.82/speed;}
   fastest=fmax(fastest,hypot(u,v));slowest=fmin(slowest,u);
   out[n][0]=u;out[n][1]=v;out[n][2]=clamp1(eta[n]);out[n][3]=tmp[n];
  }
  errmax=fmax(errmax,fabs(flux-bg[H-1]));
 }
 topflux=bg[H-1];
 if(time<.01)printf("velocity envelope %.5f...%.5f m/s\n",slowest,fastest);
 if(fwrite(out,sizeof(out),1,f)!=1)exit(6);
}
int main(){
 solve();
 FILE*f=fopen("work/current.f32","wb");if(!f)return 2;
 // Temporal nodes 0.5 s apart. Interpolation occurs before integrating debris.
 for(int j=0;j<=16;j++)write_field(f,j*.5);
 fclose(f);printf("grid %d x %d  dt 0.5 s  integrated surface speed %.7f m2/s  stream function closure %.3g m2/s\n",W,H,topflux,errmax);
 return errmax>1.e-8?1:0;
}
