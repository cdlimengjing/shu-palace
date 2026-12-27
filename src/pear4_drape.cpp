// Work apron in metres. Hip motion carries the pinned seam. World-space
// inertia, gravity and garment contact move the other nodes at 144 Hz.
// Input per frame: unit front vector, drape guide vertices in world space.
#include <cstdio>
#include <io.h>
#include <fcntl.h>
#include <cmath>
struct Vec{
 double x,y,z;
 Vec operator+(Vec p) const{return {x+p.x,y+p.y,z+p.z};}
 Vec operator-(Vec p) const{return {x-p.x,y-p.y,z-p.z};}
 Vec operator*(double s) const{return {x*s,y*s,z*s};}
 double dot(Vec v)const{return x*v.x+y*v.y+z*v.z;}
 double length()const{return sqrt(dot(*this));}
};
constexpr int W=21,H=23,N=W*H,K=148,substeps=6;
constexpr double dt=1./(24*substeps);
struct Link{int i,j;double rest,alpha,lambda;};
Vec frames[K][N+1],pos[N],prior[N],pin[N]; Link links[N*6];
int count;double inv[N];
void connect(int i,int j,double len,double softness){
 links[count++]={i,j,len,softness/(dt*dt),0};
}
int main(){
 _setmode(_fileno(stdin),_O_BINARY);_setmode(_fileno(stdout),_O_BINARY);
 if(fread(frames,sizeof frames,1,stdin)!=1)return 2;
 for(int i=0;i<N;i++){
  int x=i%W,y=i/W;
  inv[i]=y?1.:0.;
  pos[i]=prior[i]=frames[0][i+1];
  double dx=.0177,dy=.0197;
  if(x)connect(i,i-1,dx,0.000002);
  if(y)connect(i,i-W,dy,0.000001);
  if(x&&y)connect(i,i-W-1,hypot(dx,dy),.00003);
  if(x<W-1&&y)connect(i,i-W+1,hypot(dx,dy),.00003);
  if(y>=2)connect(i,i-W*2,dy*1.98,.0004);
  if(x>=2)connect(i,i-2,dx*1.94,.00045);
 }
 for(int frame=-8;frame<K;frame++){
  int k=frame<0?0:frame,prev=k?k-1:0;
  for(int s=1;s<=substeps;s++){
   double a=double(s)/substeps;
   auto lerp=[&](int i){return frames[k][i]*a+frames[prev][i]*(1.-a);};
   Vec n=lerp(0);n=n*(1/n.length());
   for(int i=0;i<N;i++){
    pin[i]=lerp(1+i);
    Vec velocity=(pos[i]-prior[i])*.977; prior[i]=pos[i];
    pos[i]=inv[i]?pos[i]+velocity+Vec{0,0,-9.81*dt*dt}:pin[i];
   }
   for(int t=0;t<count;t++)links[t].lambda=0;
   for(int iter=0;iter<10;iter++){
    for(int t=0;t<count;t++){
     auto &c=links[(iter%2)?count-1-t:t];
     int i=c.i,j=c.j;Vec d=pos[i]-pos[j];double length=d.length();
     if(length<1.e-10)continue;
     double dl=(c.rest-length-c.lambda*c.alpha)/(inv[i]+inv[j]+c.alpha);
     c.lambda+=dl;
     pos[i]=pos[i]+d*(dl*inv[i]/length);
     pos[j]=pos[j]-d*(dl*inv[j]/length);
    }
    for(int i=W;i<N;i++){
     double r=double(i/W)/(H-1);
     Vec v=pos[i]-pin[i];
     double sep=v.dot(n); Vec side=v-n*sep;
     double limit=.004+.032*r;
     if(side.length()>limit)side=side*(limit/side.length());
     double free=.004+.064*r*r;
     sep=sep<0?0:sep>free?free:sep;
     pos[i]=pin[i]+side*.998+n*sep;
    }
   }
  }
  if(frame>=0&&fwrite(pos,sizeof pos,1,stdout)!=1)return 3;
 }
 return 0;
}
