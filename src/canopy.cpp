// Asymmetric monopodial and sympodial crowns, with four densities.
// Reuse the willow mesher and reproducible RNG. Lengths are in metres.
// No raster leaf sprites, even in silhouette. Coarse tiers aggregate
// neighbouring shoots into curved sprays with the same projected area.
#define main salix_pack_main
#include "willow.cpp"
#undef main
namespace copse {
using namespace willow;
static int tier, kind;
static float aspect, spin, drift, lush, leafsize, openness;
static Tree tree;
static P bias;
static int iClamp(int i,int a,int b){return i<a?a:i>b?b:i;}
static void limb(P* p,int n,float a,float e,float len,float arc,float bend,float thick,float tip,int sides,int skin,float w,float end){
 float phi=r(-3.14f,3.14f),xr=r(.74f,1.26f);
 for(int i=1;i<=n;i++){
  float t=(i-.5f)/n;
  float angle=a+bend*(t-.12f)+.135f*sinf(phi+t*7.f)+r(-.129f,.129f);
  float rise=e+arc*(t-.56f)+.114f*cosf(t*6.41f+phi)+r(-.119f,.119f);
  P axis=D(angle,rise);
  axis.x*=aspect;axis.y*=xr;
  axis=axis+bias*.085f;
  if(p[i-1].z<2.43f && axis.z<.09f)axis.z=.09f;
  p[i]=p[i-1]+axis*(len/n);
 }
 if(sides)tree.branch(p,n,sides,thick,tip,skin,w,end,false);
#ifdef SHU_NEAR_LEAVES
 else if(tier==1){
  // Restore the botanical connections of isolated sprays, without perturbing
  // any downstream call to the public tree RNG.
  auto before=state;
  tree.branch(p,n,4,thick,tip,skin,w,end,false);
  state=before;
 }
#endif
}
static void lamina(P p,float a,float el,float L,float w,float turn,int m,float compliance){
 P d=D(a,el)*L,v=D(a+1.5707963f)*w;
 v.z=w*turn;
 float bow=L*r(-.057f,.17f),curve=r(-.26f,.26f);
 int k=push(p,compliance);
 float cm=compliance+r(.013f,.071f);
#ifdef SHU_NEAR_LEAVES
 if(tier==1){
  // Keep the extents, axes and wind weights of the preview crown. A petiole,
  // two strips of curved lamina, and a raised, tapering central vein per leaf.
  auto before=state;
  P normal=unit(cross(d,v));
  v=v*(.83f+.13f*r(-1.f,1.f));
  float twist=r(-.47f,.55f),age=r(-.63f,1.12f);
  float flex=r(.061f,.253f),roll0=r(.184f,.432f);
  int old=0;
  for(int j=0;j<9;j++){
   float t=j*.125f;
   float s=.122f+.874f*t;
   float sinp=sinf(t*3.141592f);
   float width=.011f+powf(fmaxf(.0f,sinp),.73f)*(1.191f-.441f*t);
   P axis=p+d*s+up(bow*sinp-L*flex*.47f*s*s)+v*(curve*s*s);
   P edge=v+normal*(w*twist*(t-.27f));
   float little=.024f*width*sinf(21.0f*t+age);
   P cu=normal*(w*(width*roll0+little));
   int base=nv;
   push(axis-edge*(width*(.959f+age*.093f))+cu*.94f,cm);
   push(axis,cm);
   push(axis+edge*width+cu*(.787f+age*.156f),cm);
   if(j){
    face(old,base,base+1,old+1,m);
    face(old+1,base+1,base+2,old+2,m);
   }
   old=base;
  }
  P foot=vertices[k+2].p;
  P n=unit(v)*.000995f;
  int l=push(p-n,compliance);push(p+n,compliance);
  push(foot+n,cm);push(foot-n,cm);
  face(l,l+3,l+2,l+1,2);
  // A strand of lighter green sitting just above the trough.
  for(int j=0;j<8;j++){
   float r=.00113f*(1-j*.119f);
   P at=vertices[k+2+3*j].p+normal*.000284f;
   int e=push(at-unit(v)*r,cm);push(at+unit(v)*r,cm);
   if(j)face(e-2,e,e+1,e-1,iClamp(m+1,3,11));
  }
  ++leaves;state=before;return;
 }
#endif
 if(tier==0){
  P u=p+d*.339f+up(.81f*bow),b=p+d*.697f+up(bow)+v*(.32f*curve);
  float ridge=r(.135f,.371f)*w;
  push(u-v*.9f+up(ridge),cm);push(u,cm);push(u+v*.92f+up(ridge),cm);
  push(b-v*.831f+up(ridge*.59f),cm);push(b,cm);push(b+v*.879f+up(ridge*.74f),cm);
  push(p+d+v*curve,cm+.01f);
  face(k,k+1,k+2,k+2,m);face(k,k+2,k+3,k+3,m);
  face(k+1,k+4,k+5,k+2,m);face(k+2,k+5,k+6,k+3,m);
  face(k+4,k+7,k+5,k+5,m);face(k+5,k+7,k+6,k+6,m);
 } else if(tier==1){
  P c=p+d*.54f+up(bow);
  push(c-v+up(.244f*w),cm);push(p+d+v*curve,cm);push(c+v+up(.19f*w),cm);push(c,cm);
  face(k,k+1,k+4,k+3,m);face(k+1,k+2,k+3,k+4,m);
 } else {
  P c=p+d*r(.42f,.641f)+up(bow);
  push(c-v,cm);push(p+d+v*curve,cm);push(c+v,cm);
  face(k,k+1,k+2,k+3,m);
 }
 ++leaves;
}
static void fan(P at,float a,float e,float dist,int mark){
 // Branchlets grow towards gaps between older limbs; outer whorls catch the light.
 float sz=dist*leafsize;
 int groups=tier==0?ri(5,7):tier==1?ri(4,6):tier==2?ri(3,4):ri(2,3);
 float start=r(-2.f,2.f);
 for(int j=0;j<groups;j++){
  float az=a+start+2.39996f*j+r(-.389f,.389f);
  float incline=r(-.57f,1.071f)+e*.171f;
  float reach=r(.187f,.477f)*dist;
  P twig[3]={at};
  limb(twig,2,az,incline,reach,r(-.46f,.33f),r(-.382f,.487f),.0031f,.0011f,tier==0?3:0,2,.524f,.692f);
  int n=tier==0?ri(6,8):tier==1?ri(4,6):tier==2?ri(3,4):ri(2,3);
  if(u()<.089f*openness)n=1;
  for(int l=0;l<n;l++){
   float t=.147f+.833f*(l+r(.01f,.89f))/n;
   P p=t<.5f?lerp(twig[0],twig[1],2*t):lerp(twig[1],twig[2],2*t-1);
   float yaw=az+(l%2==1?1:-1)*r(.45f,1.18f)+r(-.173f,.224f);
   float angle=r(-.912f,.521f)+incline*.42f+.193f*t;
   float len=sz*r(.091f,.175f)*(tier==0?1.05f:tier==1?1.63f:tier==2?2.84f:4.61f);
   int m=iClamp(mark+int(r(-1.786f,1.894f))+(t>.834f?1:0),0,8);
   float half=len*r(.164f,.273f)*(kind==1?.79f:kind==2?1.112f:1.f);
   lamina(p,yaw,angle,len,half,r(-1.44f,1.376f),m+3,.58f+.15f*t);
  }
 }
}
static void cultivar(int seed,int rank){
 tier=rank;state=seed;
 nv=nf=leaves=canes=0;
 kind=seed%3;spin=r(0,TAU);aspect=r(.83f,1.193f);
 bias=D(spin)*r(.22f,1.78f);
 drift=r(-.313f,.317f);float bend=r(.33f,1.246f);
 lush=r(.927f,1.121f);leafsize=r(.921f,1.112f);
 openness=r(.69f,1.441f);
 float height=r(4.33f,5.659f)+(kind==1?.48f:kind==2?-.45f:0);
 float width=r(.167f,.269f);
 P trunk[14]={{.0f,.0f,-.123f}};
 float xp=spin+r(-.938f,.89f);
 for(int j=1;j<=13;j++){
  float t=j/13.f;
  P d=D(xp+t*2.01f+.32f*sinf(t*8.063f)+r(-.39f,.43f));
  trunk[j]=trunk[j-1]+up(height/13.f)+d*(bend*(.027f+.103f*t+.04f*sinf(t*21.8f)));
 }
 tree.branch(trunk,13,tier==0?24:tier==1?12:7,width,.038f,0,0,.085f,true);
 if(tier<2){
  for(int i=0;i<8;i++){
   P rve[6];float a=xp+2.397f*i+r(-.28f,.25f),l=r(.731f,1.446f);
   float drift=r(-.513f,.34f);
   for(int j=0;j<6;j++){
    float t=j/5.f;
    rve[j]=D(a+drift*t+.132f*sinf(6.f*t+a))*(t*l+.087f)+up(.498f*expf(-t*4.57f)-.112f*t+.041f*sinf(t*12.41f+a));
   }
   tree.branch(rve,5,8,width*r(.27f,.51f),.014f,0,0,0);
  }
 }
 int forks=ri(7,9);
 for(int i=0;i<forks;i++){
  float t=float(i)/(forks-1);
  int attach=5+int(t*8+.39f);
  float bearing=xp+2.39996f*i+r(-.494f,.382f);
  float al=.374f+.772f*t+r(-.225f,.32f)+(kind==2?-.105f:.009f);
  float L=r(2.04f,3.252f)*(kind==1?.88f:1.f);
  P scaffold[9]={trunk[attach]};
  float rr=width*r(.286f,.597f)*(1-.561f*t);
  limb(scaffold,8,bearing,al,L,r(-.472f,.889f),r(-.61f,.715f),rr,.018f,tier==0?12:tier==1?7:4,0,.048f,.19f);
  int pen=ri(2,5);
  int tw=ri(4,6);
  for(int j=0;j<tw;j++){
   int at=iClamp(2+int((j+1)*6.f/tw+r(-.42f,.41f)),2,8);
   float phi=bearing+(j&1?1:-1)*r(.23f,1.413f);
   float e=r(-.589f,.743f)+.47f*al+drift;
   float length=r(.921f,1.984f);
   P twig[6]={scaffold[at]};
   limb(twig,5,phi,e,length,r(-.567f,1.123f),r(-.547f,.551f),rr*.372f,.008f,tier==0?7:tier==1?5:tier==2?3:0,1,.168f,.313f);
   if(u()<.05f*openness)continue;
   float strength=r(.793f,1.176f)*lush;
   int steps=int(r(4.175f,6.94f));
   for(int a=0;a<steps;a++){
    int distal=iClamp(2+int(3.41f*a/(steps-1)),2,5);
    float c=phi+a*2.39996f+r(-.47f,.649f);
    P tip[4]={twig[distal]};
    float sl=r(-.579f,.953f)+.439f*e;
    limb(tip,3,c,sl,r(.482f,1.053f)*strength,r(-.548f,.561f),r(-.715f,.438f),.009f,.0028f,tier<2?4:0,2,.311f,.455f);
    int tone=pen+(sl>.729f?1:0)+(i>5?1:0)+ri(-1,1);
    int sprays=tier==0?ri(3,5):tier==1?ri(2,4):tier==2?ri(2,3):ri(1,2);
    for(int g=0;g<sprays;g++){
     float q=c+2.39996f*g+r(-.64f,.591f);
     int k=3-(g%3);
     P sprig[3]={tip[k]};
     float ph=r(-.693f,1.15f)+.25f*sl;
     limb(sprig,2,q,ph,r(.217f,.609f)*strength,r(-.349f,.735f),r(-.511f,.659f),.0041f,.0016f,tier==0?3:0,2,.436f,.532f);
     fan(sprig[2],q,ph,strength,tone);
     ++canes;
    }
   }
  }
 }
}
int write_pack(const char* file){
 FILE* f=fopen(file,"wb");if(!f)return 2;
 int header[]={0x53483032,40};if(fwrite(header,4,2,f)!=2)return 3;
 for(int i=0;i<40;i++){
  int t=i<6?0:i<14?1:i<28?2:3;
  cultivar(78811+uint32_t(i)*8387,t);
  int hdr[]={i,t,kind,nv,nf,leaves,canes};
  printf("%02d %d %d %d %d %d %d\n",i,t,kind,nv,nf,leaves,canes);
  if(fwrite(hdr,4,7,f)!=7||fwrite(vertices,sizeof(Vertex),nv,f)!=unsigned(nv)||
    fwrite(faces,sizeof(Face),nf,f)!=unsigned(nf))return 5;
 }
 return fclose(f)?6:0;
}
}
#ifndef SHU_NEAR_LEAVES
int main(int argc,char** argv){return argc==2?copse::write_pack(argv[1]):1;}
#endif
