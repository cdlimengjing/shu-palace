/* JinCheng: timber and tile geometry. SI units / little endian / C++20.
   The first section emits all post rings, normals are reconstructed from the faces
   by the consuming renderers. The second is a deterministic 3D displacement field.
   No Blender/graphics runtime required. Research drawings constrain disposition;
   individual manufacturing tolerances below are estimates, not measurements. */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
using u32=uint32_t;
constexpr double tau=6.2831853071795864769;
struct V {float x,y,z;};
struct Post {float x,y,z,top,radius;u32 seed,style,age,high;};
struct Slice {u32 type,n,seed;float weight;};
struct Face {u32 a,b,c,d,finish;};
static_assert(sizeof(Post)==36 && sizeof(Face)==20 && sizeof(Slice)==16);
u32 smear(u32 x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16);}
double rand01(u32 x){return (smear(x)>>8)/16777216.;}
double var(u32 x){return rand01(x)*2-1.;}
double sat(double x){return fmin(1.,fmax(0.,x));}
double eased(double t){t=sat(t);return t*t*(3-2*t);}
double sq(double x){return x*x;}
double wave(double u,u32 key){
 int j=(int)floor(u);double a=eased(u-j);return var(key+j)*(1-a)+a*var(key+j+1);
}
struct Shaft{
 Post p;
 double a,b,ov,camber,twist,leanX,leanY,roll,facets,base,top;
 u32 s;
 explicit Shaft(Post x):p(x),s(x.seed){
  a=tau*rand01(s+1);b=tau*rand01(s+2);
  // Main hall timber is picked straighter. A post may lean with a bent
  // pith, but the bearing and upper tenon stay close to the surveyed axes.
  double quality=(p.style==0?.69:(p.style==1?1.:1.06));
  ov=quality*(.014+.026*rand01(s+5));
  camber=quality*p.radius*(.036+.041*rand01(s+6));
  twist=var(s+7)*.495;
  double k=fmin(p.top-p.z,11.f)*quality*.00235;
  leanX=k*var(s+8);leanY=k*var(s+9);
  roll=tau*rand01(s+11);
  facets=9+floor(rand01(s+10)*9);
  base=.987+.023*rand01(s+12);top=base-.018-.024*rand01(s+13);
 }
 V point(double t,double angle,double relief=0)const{
  double th=angle+twist*t;
  // Shallow flats from an adze. Chamfer the intersections, preserve the
  // different grain directions of the checks and the cross-section.
  double fa=(.5+.5*cos(th*facets+b));
  double r=p.radius*(base+t*(top-base)+.018*sin(t*tau*.5)
    +ov*cos(2*th+a)+.011*sin(3*th+.47*a)+.0064*sin(5*th+b)
    -.0095*pow(fa,1.82)+.006*wave(t*9.3,s+31)*sin(4*th+b)
    +.0043*cos(8*th+t*4.3+a)*sin(14*t+roll));
  double nest=1-cos(th-b);
  r-=p.radius*.021*exp(-nest*48-sq((t-(.14+.58*rand01(s+21)))*18));
  r+=relief;
  double bend=camber*sin(t*tau/2)*(1+.22*sin(t*tau*1.5+b));
  return V{float(p.x+leanX*t+bend*cos(roll)+r*cos(angle)),
           float(p.y+leanY*t+bend*sin(roll)+r*sin(angle)),
           float(p.z+(p.top-p.z)*t)};
 }
};
FILE *infile,*outfile;
template<typename T>void take(T *a,size_t n=1){if(fread(a,sizeof(T),n,infile)!=n){fprintf(stderr,"short read\n");exit(4);}}
template<typename T>void put(const T *v,size_t n=1){if(fwrite(v,sizeof(T),n,outfile)!=n)exit(5);}
uint64_t np=0,nv=0,nf=0,nshaped=0;
void beam(const Post& p){
 Shaft post(p);u32 s=p.seed;
 V v[2600];Face f[2600];u32 ix=0,ifc=0;
 u32 n=p.high?60:20, rows=p.high?23:6;
 auto quad=[&](u32 i,u32 j,u32 k,u32 l,u32 m){f[ifc++]={i,j,k,l,m};};
 for(u32 j=0;j<rows;j++){
  double t=double(j)/(rows-1);
  if(p.high)t=.74*t+.26*(.5-.5*cos(t*tau*.5));
  for(u32 i=0;i<n;i++){
   v[ix++]=post.point(t,i*tau/n);
   u32 u=(i+1)%n;
   if(j)quad((j-1)*n+i,(j-1)*n+u,j*n+u,j*n+i,p.age);
  }
 }
 // Tapered checks are registered to the same deformed shaft. Their width
 // is measured in mm, not a percentage of the height of a column.
 if(p.high){
  u32 cuts=3+u32(rand01(s+20)*5)+(p.age>=2?5:0);
  for(u32 c=0;c<cuts;c++){
   double q=rand01(s+31+c)*tau,t0=rand01(s+53+c)*.825;
   if(c<3)t0*=.24;
   double len=fmin(1.-t0,(.082+.91*rand01(s+116+c))/(p.top-p.z));
   double wd=(.0011+.0059*rand01(s+142+c))/p.radius;
   for(int j=0;j<=12;j++){
    double u=j/12.,t=t0+u*len;
    double phi=q+.012*sin(6.85*u+q)+.008*var(s+c*17+j+890);
    double w=wd*(.098+sin(u*tau*.5))*(1-.47*u);
    for(int si=-1;si<=1;si++)v[ix++]=post.point(t,phi+w*si,si==1?.00021:.00136);
    if(j)for(int k=0;k<2;k++){
     u32 t1=ix-6+k;
     quad(t1,t1+1,t1+4,t1+3,(c%5==1 && k==1)?8:7);
    }
   }
  }
 }
 if(ix>2600||ifc>2600)exit(6);
 u32 header[]={ix,ifc,n,rows};put(header,4);put(v,ix);put(f,ifc);np++;nv+=ix;nf+=ifc+2;
}
// A continuous field deforms joinery at shared positions coherently. Reusing it
// on the hanging drop origins keeps the simulation seated on the physical lip.
V warp(V p, const Slice& ob){
 double x=p.x,y=p.y,z=p.z,q=ob.weight;u32 a=ob.seed;
 double dx=0,dy=0,dz=0;
 if(ob.type==1){ // fired courses carried on timber
  double u=x+.11*y,v=y+.023*x;
  double width=ob.seed==31?.221707317:.222;
  double seat=wave(u*.194,1021+a)+.54*wave(v*.276,8121+a);
  double bow=wave(u*.616,600+a)+.44*wave(v*.69,835+a);
  double ridge=wave(x/width,4502+a),setting=wave(y/.431,9610+a);
  double kilnpiece=wave(x/width+wave(y/.551,2353+a)*.33,8242+a);
  double tip= .5+.5*cos(z*1.24);
  dx=.007*wave(v*.59,450+a)+.0053*kilnpiece+.0038*setting+.0052*wave(x*.39,446+a);
  dy=.022*wave(x*.211,492+a)+.009*ridge+.0046*setting+.0041*wave(v*6.771,333+a);
  dz=.038*seat+.012*bow+.0077*ridge+.0058*setting+.0035*kilnpiece-.011*tip;
  // The closer tile group is inset by a fraction of a tile at a repaired joint.
  if(a==31){double repair=exp(-sq((x+16.46)*3.4)-sq((y+18.43)*1.54));dy+=.016*repair;dz-=.0127*repair;}
 }else if(ob.type==2){ // carried beams, masonry, lintels
  double above=eased(z/.75);
  dx=above*(.012*wave(y*.81,161+a)+.0057*wave(z*.36,181+a)+.0038*wave(y*3.1+z*.72,321+a));
  dy=above*(.014*wave(x*.52,201+a)+.0067*wave(z*.51,218+a)+.0035*wave(x*4.1+z*.81,991+a));
  dz=above*(.019*wave(x*.27,501+a)+.011*wave(y*.46,701+a)+.0038*wave(y*3.2+x*1.27,901+a));
 }else if(ob.type==3){ // domestic timber / gables; lateral pitch and unequal settled ends
  double amp=eased(z/2.5);
  dx=amp*(.065*wave(.178*y,101+a)+.031*wave(.73*x,201+a)+.021*wave(z,.0+301+a));
  dy=amp*(.058*wave(.184*x,401+a)+.039*wave(.57*y,501+a)+.012*wave(1.88*z,601+a));
  dz=amp*(.119*wave(.107*x,701+a)+.082*wave(.172*y,801+a)+.028*wave(x*.829+y*.631,901+a)+.009*wave(y*5+x*4,a+37));
 }else if(ob.type==4){ // stones, porch railings, pottery relief
  double s=eased((z+.11)*4.18);
  dx=s*(.007*wave(y*1.83+x*.96,251+a)+.002*wave(z*3.3,301+a));
  dy=s*(.009*wave(x*1.38+y*.83,451+a)+.004*wave(z*1.68,525+a));
  dz=s*(.0076*wave(x*1.63+y*1.25,801+a)+.0032*wave(x*4.71-y*1.22,903+a));
 }else if(ob.type==5){ // individual mould and firing tolerances
  dx=.00154*wave(y*32.1+z*26,122+a)+.00065*wave(x*114,182+a);
  dy=.00182*wave(x*16.75+z*8.2,22+a)+.00084*wave(z*116,44+a);
  dz=.00135*wave(x*23.6+z*5.2,42+a)+.00058*wave(x*132,49+a);
 }
 return V{float(x+dx*q),float(y+dy*q),float(z+dz*q)};
}
int main(int argc,char**argv){
 if(argc!=3){fprintf(stderr,"Usage: joinery input output\n");return 1;}
 infile=fopen(argv[1],"rb");outfile=fopen(argv[2],"wb");if(!infile||!outfile)return 2;
 u32 tag;take(&tag);if(tag!=0x4a433031)return 3;
 u32 n;take(&n);if(n>100000)return 3;
 for(u32 i=0;i<n;i++){Post p;take(&p);beam(p);}
 take(&n);
 for(u32 k=0;k<n;k++){
  Slice ob;take(&ob);V chunk[4096];
  u32 count=ob.n;
  while(count){
   u32 z=count>4096?4096:count;take(chunk,z);
   for(u32 j=0;j<z;j++)chunk[j]=warp(chunk[j],ob);
   put(chunk,z);count-=z;nshaped+=z;
  }
 }
 fclose(infile);fclose(outfile);
 printf("Joinery: %llu posts, %llu custom vertices / %llu faces; %u warped batches with %llu vertices.\n",
 (unsigned long long)np,(unsigned long long)nv,(unsigned long long)nf,n,(unsigned long long)nshaped);
}
