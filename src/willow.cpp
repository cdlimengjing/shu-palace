// A Salix tree grown towards the sunlit bank (+x). The sag of each
// shoot depends on its reach, weight and attachment height. Branch vertices
// carry a compliance value for live wind displacement in Blender.
#include <stdint.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
namespace willow {
struct P {float x,y,z;};
inline P operator+(P a,P b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
inline P operator-(P a,P b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
inline P operator*(P a,float k){return {a.x*k,a.y*k,a.z*k};}
inline P cross(P a,P b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float dot(P a,P b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline P unit(P a){return a*(1.f/sqrtf(fmaxf(1e-17f,dot(a,a))));}
inline P D(float a,float e=0){return {cosf(a)*cosf(e),sinf(a)*cosf(e),sinf(e)};}
inline P up(float z){return {0,0,z};}
inline float sq(float a){return a*a;}
inline P lerp(P a,P b,float u){return a+(b-a)*u;}
constexpr float TAU=6.283185307f;
struct Vertex {P p;float f;};
struct Face {int a,b,c,d,colour;};
#ifdef SHU_NEAR_LEAVES
constexpr int treeVerts=1100000,treeFaces=1050000;
#else
constexpr int treeVerts=430000,treeFaces=440000;
#endif
static Vertex vertices[treeVerts];static Face faces[treeFaces];
static int nv,nf,leaves,canes;static uint32_t state;
inline float u(){
 state^=state<<13;state^=state>>17;state^=state<<5;return (state&0x00ffffff)*5.96046448e-8f;
}
inline float r(float a,float b){return a+u()*(b-a);}
inline int ri(int a,int b){return a+int(u()*(b-a+1));}
int push(P p,float w){
 if(nv>=treeVerts||!isfinite(dot(p,p)))abort();
 vertices[nv]={p,w};return nv++;
}
void face(int a,int b,int c,int d,int material){
 if(nf>=treeFaces)abort();
 faces[nf++]={a,b,c,d,material};
}
struct Tree {
 bool hero;
 float light,profile,span,wick,rootwidth,lift;
 void branch(P *ps,int last,int sides,float r0,float r1,int mat,float weight,float weight1,bool flared=false) {
  int base=nv;
  P perp={0,0,0};float phase=r(0,TAU);
  for(int k=0;k<=last;k++) {
   P axis=unit(ps[k<last?k+1:last]-ps[k>0?k-1:0]);
   if(!k)perp=unit(cross(axis,fabsf(axis.z)>.95f?P{0,1,0}:P{0,0,1}));
   P y=unit(cross(axis,perp));perp=unit(cross(y,axis));
   float t=float(k)/last, width=r1+(r0-r1)*powf(1.f-t,.823f);
   int ring=nv;
   for(int j=0;j<sides;j++) {
    float a=float(j)*TAU/sides;
    float lobe=.7f*cosf(a*5+phase+t*1.37f)+.29f*sinf(8*a+t*3.69f)+.22f*cosf(12*a+t*2.87f+phase);
    float scale=1+.039f*lobe+.031f*sinf(3.62f*k+phase);
    if(flared)scale+=expf(-10*t)*(.77f+.236f*lobe);
    push(ps[k]+(perp*cosf(a)+y*sinf(a))*(width*scale),weight+(weight1-weight)*t);
    if(k) {
     int b=ring+(j+1)%sides;
     face(ring+j-sides,b-sides,b,ring+j,mat);
    }
   }
  }
  if(r1>.009f)for(int j=1;j<sides-1;j++) {
   int p=base+sides*last;face(p,p+j,p+j+1,p+j+1,mat);
  }
 }
 void blade(P p,float a,float e,int col,float f,float len,float w) {
  P d=D(a,e)*len;
  float t=r(.28f,.512f),roll=r(-.84f,.84f);
  P n=D(a+1.5707963f,roll)*w;
  P h=unit(cross(d,n));
  P b=p+d*t+up(.194f*len);
  int i=nv;
  push(p,f);push(b-n+h*(w*.35f),f+.012f);push(b,f+.022f);
  push(b+n+h*(w*.38f),f+.016f);
  if(hero) {
   P c=p+d*.759f+up(.107f*len)+n*.38f;
   push(c-n*.72f+h*(w*.1f),f+.018f);push(c,f+.023f);push(c+n*.72f+h*(w*.39f),f+.019f);
   face(i+1,i+4,i+5,i+2,col);face(i+2,i+5,i+6,i+3,col);
  }
  int last=nv-3;int end=push(p+d+n*r(-.9f,1.06f),f+.031f);
  face(i,i+1,i+2,i+2,col);face(i,i+2,i+3,i+3,col);
  face(last,end,last+1,last+1,col);face(last+1,end,last+2,last+2,col);
  leaves++;
 }
 void hanging(P p,float az,float allowance,float colour,float seed) {
  // Terminal shoots on heavier outside branches sometimes reach the water.
  // Inland twigs arch above the path. Do not grow them through the soil.
  P q[17];int n=hero?12:5;
  float len=allowance*r(.57f,1.54f)*wick;
  float minz=(p.x>4.15f)?.039f:1.65f;
  if(p.x<3.92f&&p.z>3.11f)minz=2.54f;
  if(u()<.039f&&p.x>4.86f)len=p.z-.091f;
  len=fminf(fmaxf(.28f,p.z-minz),len);
  if(p.z-len<.12f)len=p.z-.12f;
  if(len<.14f)return;
  float radius=hero?r(.00255f,.00611f):.0091f;
  float a=r(0,TAU),bend=r(.147f,.617f),drift=r(-.306f,.16f);
  P dir=D(az),side=D(az+1.570796f);
  float flex=.25f+r(.16f,.77f)*fminf(1,len*.497f);
  for(int h=0;h<=n;h++){
   float t=float(h)/n;
   q[h]=p+dir*(bend*(1-expf(-7*t))-.14f*t*t)+side*(.061f*sinf(5*t+a)*t+drift*t)
         +P{-.11f*t*t,.123f*t*t,-len*powf(t,1.42f)+.09f*sinf(t*3.14159f)};
  }
  branch(q,n,hero?4:3,radius,radius*.213f,2,seed,flex);
  canes++;
  int count=hero?int(fminf(44,11+len*r(6,13))):ri(5,10);
  float rot=r(0,TAU);
  for(int k=0;k<count;k++) {
   float t=(k+r(.12f,.889f))/count;
   int j=int(n*t);
   P base=lerp(q[j],q[j+1],n*t-j);
   int mat=3+int(fminf(6,fmaxf(0,colour+r(-1.77f,1.49f)+1.43f*t)));
   if(u()<.073f)mat=10;
   float l=hero?r(.102f,.193f):r(.228f,.359f);
   blade(base,rot+k*2.4f+r(-.337f,.47f),r(-1.41f,-.123f)-.127f*t,
     mat,seed+(flex-seed)*t,l,l*(hero?r(.067f,.128f):r(.115f,.177f)));
  }
 }
 void make(int seed,bool detailed) {
  nv=nf=leaves=canes=0;state=uint32_t(seed)*0x173165b9u+0x6a58d10bu;
  hero=detailed;
  float A=r(-.462f,.461f);span=r(.873f,1.181f);wick=r(.88f,1.388f);lift=r(.771f,1.21f);
  profile=r(.828f,1.337f);light=r(1.136f,4.1f);rootwidth=r(.279f,.431f);
  P trunk[18];float lean=r(.664f,1.326f),drift=r(-.418f,.418f);
  for(int i=0;i<=16;i++) {
   float t=i/16.f;
   trunk[i]={lean*(1.321f*t+.145f*sinf(9*t)),.226f*sinf(6.54f*t)+drift*t+r(-.013f,.013f),-.203f+3.395f*lift*t};
  }
  branch(trunk,16,hero?31:10,rootwidth,.091f,0,0,.061f,true);
  // Raised root crown. Alternating exposed tapers enter and resurface through alluvium.
  for(int j=0;j<(hero?11:5);j++){
   float a=j*2.39996f+A+r(-.357f,.268f);P root[14];
   float bend=r(-.543f,.432f),wid=rootwidth*r(.134f,.471f),len=r(.831f,1.543f);
   for(int k=0;k<=10;k++){
    float t=k*.1f;
    root[k]=D(a+bend*t+.091f*sinf(7*t+a))*(rootwidth*.56f+len*t)+up(.51f*expf(-t*8)-.136f*t+.047f*sinf(11*t+.46f*a));
   }
   branch(root,10,hero?10:5,wid,.006f,1,0,0);
   if(hero){
    P twig[9];twig[0]=root[4];
    for(int i=1;i<=7;i++)twig[i]=twig[i-1]+D(a+.74f+.39f*sinf(i+a),-.167f+.212f*cosf(i))*r(.042f,.133f);
    branch(twig,7,7,wid*.368f,.0021f,0,0,0);
   }
  }
  int boughs=hero?ri(6,8):5;
  for(int j=0;j<boughs;j++) {
   int pick=j==boughs-1?16:(j==0?ri(6,10):ri(9,15));
   float a=A+j*2.39996f+r(-.39f,.413f);
   float angle=j==0?r(.47f,.71f):r(.61f,1.249f);
   float L=(j==0?r(4.03f,4.65f):r(3.327f,4.535f))*span;
   float width=rootwidth*r(.274f,.479f);
   float bend=r(-.598f,.637f),hang=r(.184f,.63f);
   P bough[12];bough[0]=trunk[pick];
   for(int k=1;k<=10;k++){
    float t=.1f*k;
    float el=angle-hang*t*t+.109f*sinf(7*t+a)+r(-.125f,.125f);
    float density=cosf(a)<-.341f?.757f:1.f;
    P vec=D(a+t*bend+r(-.176f,.176f),el);
    bough[k]=bough[k-1]+P{vec.x*density+.087f,vec.y*density,vec.z*lift}*(.1f*L);
   }
   branch(bough,10,hero?13:6,width,.027f,0,.051f,.137f);
   int limbs=hero?ri(6,9):4;
   for(int b=0;b<limbs;b++){
    float az=a+((b%2)?1:-1)*r(.158f,1.824f);
    float change=r(-.644f,.735f);
    P twig[8];twig[0]=bough[b==limbs-1?10:ri(4,10)];
    float L=r(1.354f,2.648f)*profile;
    float phase=r(.256f,1.34f);
    for(int i=1;i<=6;i++){
     float t=i/6.f;
     P v=D(az+change*t+r(-.272f,.24f),phase-.788f*t*t+r(-.184f,.163f));
     twig[i]=twig[i-1]+v*(L/6);
    }
    branch(twig,6,hero?7:4,r(.022f,.063f),.008f,1,.116f,.207f);
    int sprays=hero?ri(4,6):3;
    float colour=r(-.786f,1.15f)+light+.217f*(twig[4].z-5.f);
    for(int k=0;k<sprays;k++) {
     int near=k==sprays-1?6:ri(2,6);
     float a2=az+(k%2?-1:1)*r(.37f,1.95f);
     P twig0[6];twig0[0]=twig[near];float L=r(.568f,1.353f),theta=r(.09f,.934f);
     for(int l=1;l<=4;l++)twig0[l]=twig0[l-1]+D(a2+.146f*cosf(l*2.f+a2),theta-.271f*l)*(.25f*L);
     branch(twig0,4,hero?5:3,hero?.014f:.018f,.0046f,2,.16f,.251f);
     float allow=r(1.17f,2.65f)*(.89f+.29f*sinf(j+.322f));
     hanging(twig0[4],a2,allow,colour,.251f);
     if(hero&&u()<.813f)hanging(twig0[ri(1,3)],a2+r(-1.887f,1.887f),allow*r(.46f,.976f),colour,.197f);
     if(!hero&&u()<.5f)hanging(twig0[2],a2+.7f,allow*.78f,colour,.209f);
    }
   }
  }
 }
};
int write_pack(const char* file){
 FILE* out=fopen(file,"wb");if(!out)return 2;
 int head[]={0x57453131,19};if(fwrite(head,4,2,out)!=2)return 3;
 for(int i=0;i<head[1];i++) {
  Tree t;t.make(94713+537*i,i<11);
  int hdr[]={i,nv,nf,leaves,canes};
  printf("willow %d, verts %d, polygons %d, leaves %d, shoots %d\n",i,nv,nf,leaves,canes);
  if(fwrite(hdr,sizeof(int),5,out)!=5 ||
     fwrite(vertices,sizeof(Vertex),nv,out)!=unsigned(nv) ||
     fwrite(faces,sizeof(Face),nf,out)!=unsigned(nf))return 4;
 }
 return fclose(out)?5:0;
}
}
int main(int argc,char** argv){return argc==2?willow::write_pack(argv[1]):1;}
