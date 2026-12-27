// A continuous hide for quadrupeds. Convert closed, overlapping anatomical
// sections to surface nets once. Preserve that topology over the entire walk
// by transporting each vertex using local skin samples and their trajectories.
// No STL or third party runtime. Input is metres, x forward, z up.
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#ifdef _WIN32
#define SHU extern "C" __declspec(dllexport)
#else
#define SHU extern "C"
#endif
namespace hide {
struct Point {
 float x,y,z;
 Point operator+(Point a)const{return {x+a.x,y+a.y,z+a.z};}
 Point operator-(Point a)const{return {x-a.x,y-a.y,z-a.z};}
 Point operator*(float a)const{return {x*a,y*a,z*a};}
 float d2() const{return x*x+y*y+z*z;}
};
inline int low(int a,int b){return a<b?a:b;}
inline int high(int a,int b){return a>b?a:b;}
constexpr int X=161,Y=94,Z=149,XY=X*Y,N=Z*XY;
constexpr Point base={-1.13f,-.689371f,-.17f}; constexpr float H=.0147f;
int step[3]={1,X,XY};
static float volume[N],temp[N];
static int ids[N];
inline float sat(float x){return fminf(1.f,fmaxf(0.f,x));}
inline int id(int i,int j,int k){return i+j*X+k*XY;}
inline Point world(int i,int j,int k){return base+Point{float(i),float(j),float(k)}*H;}
void draw(Point a,Point b,Point c){
 // Intersect each column parallel to the transverse axis. Count entry and
 // exit crossings with orientation so multiple muscles can overlap.
 float det=(b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x);
 if(fabsf(det)<1.e-12f)return;
 int x0=high(0,(int)ceilf((fminf(a.x,fminf(b.x,c.x))-base.x)/H));
 int x1=low(X-1,(int)floorf((fmaxf(a.x,fmaxf(b.x,c.x))-base.x)/H));
 int z0=high(0,(int)ceilf((fminf(a.z,fminf(b.z,c.z))-base.z)/H));
 int z1=low(Z-1,(int)floorf((fmaxf(a.z,fmaxf(b.z,c.z))-base.z)/H));
 for(int z=z0;z<=z1;++z)for(int x=x0;x<=x1;++x){
   Point d=world(x,0,z)-a;
   float u=(d.x*(c.z-a.z)-d.z*(c.x-a.x))/det;
   float v=((b.x-a.x)*d.z-(b.z-a.z)*d.x)/det;
   if(u<0.f||v<0.f||u+v>=1.f)continue;
   float yy=(a.y+u*(b.y-a.y)+v*(c.y-a.y)-base.y)/H;
   int y=int(floorf(yy));if(y<2||y>Y-4)continue;
   float sign=det>0?1.f:-1.f;
   float frac=yy-y;
   // Fractional coverage at each end suppresses the stair step on the flank.
   volume[id(x,y,z)]+=(1.f-frac)*sign;
   volume[id(x,y+1,z)]+=frac*sign;
 }
}
void field(){
 for(int z=0;z<Z;++z)for(int x=0;x<X;++x){
  float acc=0;
  for(int y=0;y<Y;++y){
   int k=id(x,y,z);
   acc+=volume[k];volume[k]=sat(acc);
  }
 }
 // Smooth transitions at the neck, shoulders and quarters, keeping precise
 // contact and anatomical definition of the narrow cannon bones.
 for(int pass=0;pass<5;++pass){
  for(int axis=0;axis<3;++axis){
   int h=step[axis];
   for(int k=2*XY;k<N-2*XY;++k){
    float z=base.z+(k/XY)*H;
    float w=pass==0?.81f:sat((z-.402f)*3.67f);
    if(pass>=3)w*=.78f;
    float qq=(volume[k-2*h]+4*volume[k-h]+6*volume[k]+4*volume[k+h]+volume[k+2*h])*.0625f;
    temp[k]=volume[k]+(qq-volume[k])*w;
   }
   for(int k=2*XY;k<N-2*XY;++k)volume[k]=temp[k];
  }
 }
 for(int z=0;z<Z;++z){
  const float threshold=.432f+.024f*sat((world(0,0,z).z-.45f)*4.f);
  for(int i=0;i<XY;++i)volume[z*XY+i]-=threshold;
 }
}
} // namespace
SHU int sew(const hide::Point* vertices,int nv,const int *tri,int nt,
            hide::Point *out,int *faces,int maxout,int *faceCount){
 using namespace hide;
 if(nv<3||nt<4||maxout<4)return -1;
 for(int i=0;i<N;i++){volume[i]=temp[i]=0;ids[i]=-1;}
 for(int i=0;i<nt;i++){
  int a=*tri++,b=*tri++,c=*tri++;
  if(a<0||b<0||c<0||a>=nv||b>=nv||c>=nv)return -2;
  draw(vertices[a],vertices[b],vertices[c]);
 }
 field();
 int count=0,nf=0;
 for(int z=1;z<Z-1;z++)for(int y=1;y<Y-1;y++)for(int x=1;x<X-1;x++){
  int i=id(x,y,z);
  // Early out flat cells.
  bool s=volume[i]>0;int u=0;
  if((volume[i+1]>0)==s&&(volume[i+X]>0)==s&&(volume[i+X+1]>0)==s&&
     (volume[i+XY]>0)==s&&(volume[i+1+XY]>0)==s&&(volume[i+X+XY]>0)==s&&(volume[i+1+X+XY]>0)==s)continue;
  Point pt={0,0,0};
  for(int k=0;k<3;++k){
   int d=step[k],a=step[(k+1)%3],b=step[(k+2)%3];
   for(int j=0;j<4;++j){
    int n=i+a*(j&1)+b*(j>>1);
    if((volume[n]>0)==(volume[n+d]>0))continue;
    float t=volume[n]/(volume[n]-volume[n+d]);
    int h=n-i;
    pt=pt+Point{float(h%X),float(h/X%Y),float(h/XY)}+
          Point{float(k==0),float(k==1),float(k==2)}*t;
    ++u;
   }
  }
  if(u==0)continue;
  if(count>=maxout)return -3;
  ids[i]=count;
  out[count++]=world(x,y,z)+pt*(H/u)+Point{0,.5f*H,0};
  for(int k=0;k<3;++k){
   if((volume[i+step[k]]>0)==s)continue;
   int a=step[(k+(s?1:2))%3],b=step[(k+(s?2:1))%3];
   if(ids[i-a]<0||ids[i-b]<0||ids[i-a-b]<0)return -4;
   if(nf>=maxout)return -5;
   *faces++=ids[i];*faces++=ids[i-a];*faces++=ids[i-a-b];*faces++=ids[i-b];
   ++nf;
  }
 }
 *faceCount=nf;
 return count;
}
SHU int motion(int capacity,int frames,int ncontrol,const hide::Point *trajectory,int bind,hide::Point *poses){
 using namespace hide;
 if(frames<1||capacity<1||ncontrol<3||bind<0||bind>=frames)return -1;
 const Point *rest=trajectory+bind*ncontrol;
 // Compact radial interpolation with a small local affine extrapolation to
 // preserve angular motion around small joints. Weld transitions, no snapping.
 constexpr int maxInfluences=32;
 for(int i=0;i<capacity;++i){
  float dist[maxInfluences],w[maxInfluences];int jx[maxInfluences],top=0;
  Point p=poses[i];
  for(int j=0;j<ncontrol;j++){
   Point d=p-rest[j];float r=d.d2();
   if(top==maxInfluences&&r>=dist[top-1])continue;
   int k=low(maxInfluences-1,top);
   while(k>0&&r<dist[k-1]){dist[k]=dist[k-1];jx[k]=jx[k-1];--k;}
   dist[k]=r;jx[k]=j;top=low(maxInfluences,top+1);
  }
  if(top<3||dist[0]>.012f)return -2;
  float sigma=.014f+.018f*sat((p.z-.36f)*3.6f);
  float sum=0;
  for(int k=0;k<top;k++){
   float falloff=1.f-dist[k]/(dist[top-1]+1.e-9f);
   w[k]=expf(-.5f*(dist[k]-dist[0])/(sigma*sigma))*falloff*falloff;
   sum+=w[k];
  }
  if(sum<1.e-11f)return -3;
  for(int k=0;k<top;k++)w[k]/=sum;
  for(int f=0;f<frames;f++){
   Point delta={0,0,0};
   for(int k=0;k<top;k++){
    int idx=jx[k];delta=delta+(trajectory[f*ncontrol+idx]-rest[idx])*w[k];
   }
   poses[f*capacity+i]=p+delta;
  }
 }
 return 0;
}
