// Swim separate schools below the lotus. Each fish senses its near neighbours,
// the approaching bird displacements and the edge of the plant bed. The pressure
// solve reuses the film's constant-step dispersive wave integrator.
#define main old_kelvin_main
#include "kelvin.cpp"
#undef main
namespace shoal {
using namespace kelvin;
constexpr int FISH=26, DUCK=7;
struct P {float x,y;};
P operator+(P a,P b){return {a.x+b.x,a.y+b.y};}
P operator-(P a,P b){return {a.x-b.x,a.y-b.y};}
P operator*(P a,float b){return {a.x*b,a.y*b};}
float len(P a){return sqrtf(a.x*a.x+a.y*a.y);}
P unit(P a){return a*(1.f/fmaxf(.001f,len(a)));}
P polar(float x){return {cosf(x),sinf(x)};}
float cap(float a,float lo,float hi){return fminf(hi,fmaxf(lo,a));}
float ang(float a){return atan2f(sinf(a),cosf(a));}
uint32_t rng=31107893;
float pick(float a,float b){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return a+(b-a)*(rng/4294967296.f);}
static float swim[1531][DUCK][8];
struct Fish {P p;float a,v,l,d,g,h,phi,tail,alarm;int family;};
Fish school[FISH];
P aim(int g,float t){
 if(g==0)return {163.951f-.416f*t+.167f*sinf(t*1.223f),255.791f+.369f*t+.119f*sinf(t*1.62f)};
 if(g==1)return {164.169f-.253f*t+.39f*sinf(t*.811f),257.457f+.321f*t-.219f*cosf(t*1.371f)};
 return {161.22f+.462f*t,258.355f+.214f*t-.303f*sinf(t*1.43f)};
}
void init(){
 for(int i=0;i<FISH;i++){
  int g=i<10?0:i<17?1:2;
  P p=aim(g,-.33333f);
  float sz=pick(.151f,.236f)*(g==1?1.23f:g==2?1.08f:1.f);
  float a=g==2?.318f:2.213f;
  P pos=p;
  for(int j=0;j<133;j++){
   pos=p+P{pick(-.723f,.711f),pick(-.329f,.353f)};
   bool ok=true;
   for(int k=0;k<i;k++) if(len(pos-school[k].p)<.183f)ok=false;
   if(ok)break;
  }
  float phi=pick(-3.1416f,3.1416f);
  float d=pick(.075f,.142f)+(g==0?0.f:g==1?.066f:.098f);
  school[i]={pos,a+pick(-.421f,.318f),pick(.22f,.401f),sz,d,d,phi,phi,pick(-3.f,3.f),0,g};
 }
}
void flock(int f){
 float t=f/120.f,dt=1.f/120.f;
 Fish next[FISH];
 for(int i=0;i<FISH;i++){
  Fish u=school[i];float alarm=0.f;
  P average={},center={},push={},head=polar(u.a);
  float weight=.0001f;
  for(int j=0;j<FISH;j++)if(i!=j){
   Fish w=school[j];P line=w.p-u.p;
   P delta=line+(polar(w.a)*w.v-head*u.v)*.159f;float d=len(delta);
   if(d<.22f)push=push-unit(delta)*(4.8f*(.22f-d)/.22f);
   if(u.family==w.family && d<.889f){
    float k=1.f-d/.889f;
    average=average+polar(w.a)*k;
    center=center+line*k;weight+=k;
   }
  }
  for(int j=0;j<DUCK;j++){
   float *v=swim[f+240][j];
   P r=P{v[0],v[1]}+polar(v[2])*(.316f*v[3]+.183f*v[5])-u.p;
   float k=smooth((.949f-len(r))/.732f);
   alarm=fmaxf(alarm,k);push=push-unit(r)*(2.56f*k);
  }
  P target=aim(u.family,t+.723f)-u.p;
  P dir=(average*(.454f/weight)+center*(.719f/weight)+unit(target)*.742f+head*.521f+push);
  dir.x+=.261f*sinf(u.h+t*2.32f);dir.y+=.198f*cosf(t*1.47f+u.h);
  if(u.p.x<159.691f)dir.x+=2.39f;
  if(u.p.x>166.77f)dir.x-=1.88f;
  if(u.p.y<255.394f)dir.y+=1.67f;
  if(u.p.y>263.875f)dir.y-=2.32f;
  u.alarm+=dt*(alarm-u.alarm)*(alarm>u.alarm?9.731f:2.04f);
  float bend=cap(ang(atan2f(dir.y,dir.x)-u.a)*5.623f,-3.49f,3.49f);
  u.a+=bend*dt;
  float speed=.207f+.271f*smooth(len(target)*.988f)+.038f*cosf(t*3.81f+u.h)+.366f*u.alarm;
  u.v+=(speed-u.v)*dt*4.45f;
  u.tail+=dt*tau*(1.724f+u.v*2.213f+.79f*u.alarm);
  u.p=u.p+polar(u.a)*(u.v*dt);
  float depth=u.g+.0176f*sinf(2.2f*t+u.h)+.127f*u.alarm+.022f*fmaxf(0,sinf(t*1.97f+u.h*6.f));
  u.d+=dt*(depth-u.d)*4.571f;u.phi=bend;
  next[i]=u;
 }
 // Resolve near passes with tapered centreline capsules before saving body transforms.
 for(int it=0;it<4;it++)for(int i=0;i<FISH;i++)for(int j=0;j<i;j++){
  Fish &u=next[i], &v=next[j];
  if(len(u.p-v.p)>.405f || fabsf(u.d-v.d)>.091f)continue;
  P axis=polar(u.a),axisV=polar(v.a);float worst=0;P a={};
  for(int h=-4;h<=4;h++)for(int k=-4;k<=4;k++){
   float w=h*.089f,r=k*.089f;
   P line=u.p+axis*(w*u.l)-v.p-axisV*(r*v.l);
   float sep=sqrtf(sq(len(line))+sq(.678f*(u.d-v.d)));
   float goal=.0175f+.093f*(u.l*sqrtf(1.f-sq(w/.419f))+v.l*sqrtf(1.f-sq(r/.419f)));
   if(goal-sep>worst){worst=goal-sep;a=unit(line);}
  }
  if(worst>0){u.p=u.p+a*(.526f*worst);v.p=v.p-a*(.526f*worst);}
 }
 for(int i=0;i<FISH;i++)school[i]=next[i];
}
void waterbird(float *v,int k){
 if(k<2){apply(v,k);return;}
 float x=v[0],y=v[1],a=v[2],speed=v[3],phase=v[4],dip=v[5],q=v[7];
 float c=cosf(a),s=sinf(a);
 load(x,y,a,.117f*q,.07f*q,.022f*q+.0021f*sinf(phase*2.f));
 load(x+.104f*c*q,y+.104f*s*q,a,.051f,.051f,.0038f+.0047f*dip);
 load(x-.148f*c*q,y-.148f*s*q,a,.05f,.052f,-.0034f*speed);
 for(int j=-1;j<=1;j+=2){
  float r=phase+(j==-1?tau*.5f:0.f),d=q*(-.081f-.097f*sinf(r)),side=j*q*(.081f+.027f*sinf(r));
  load(x+d*c-side*s,y+d*s+side*c,a+.39f*j,.046f,.036f,.0089f*sq(fmaxf(0,cosf(r)))*(.251f+speed)*q);
 }
 if(dip>.68f)load(x+.294f*q*c,y+.294f*q*s,a,.034f,.027f,(dip-.68f)*.0173f);
}
int solve(const char* path,const char* exportWaves,const char* exportSchool){
 FILE *file=fopen(path,"rb");if(!file)return 2;
 int hdr[4];if(fread(hdr,4,4,file)!=4||hdr[0]!=120||hdr[1]!=-240||hdr[2]!=1531||hdr[3]!=DUCK)return 3;
 if(fread(swim,sizeof(swim),1,file)!=1)return 4;
 fclose(file);FILE* stream=fopen(exportWaves,"wb");file=fopen(exportSchool,"wb");if(!file||!stream)return 5;
 prepare();init();int frame=0;
 float lo=1,hi=-1,alarm=0.f,minDepth=1.f;
 for(int f=-235;f<=1235;f+=5){
  for(int j=0;j<COUNT;j++)force[j]={0,0};
  for(int k=0;k<DUCK;k++)waterbird(swim[f+238][k],k);
  if(f>=-40){
   if(f>-40)for(int s=f-4;s<=f;s++)flock(s);
   for(int i=0;i<FISH;i++){
    Fish u=school[i];
    float key[]={u.p.x,u.p.y,u.a,u.v,u.l,u.d,u.tail,u.phi,u.alarm,float(u.family)};
    if(fwrite(key,sizeof(key),1,file)!=1)return 9;
    minDepth=fminf(minDepth,u.d);alarm=fmaxf(alarm,u.alarm);
    // A deep swimmer has no visible depression. Very near the surface its
    // body produces a small low-frequency dipole, attenuating with depth.
    float q=.0022f*expf(-u.d*15.f)*(.673f+u.v);
    if(q>.00018f){
     load(u.p.x,u.p.y,u.a,.086f,.051f,q);
     P v=u.p-polar(u.a)*(.36f*u.l);
     load(v.x,v.y,u.a,.061f,.049f,-.452f*q);
    }
   }
  }
  force[0]={0,0};
  for(int j=0;j<COUNT;j++){
   Op o=step[j];C e=elev[j],v=vel[j],p=force[j];
   elev[j]=e*o.c+v*o.s+p*o.l;vel[j]=(e-p)*o.v+v*o.c;
  }
  if(f< -40)continue;
  to_world();
  for(int j=0;j<COUNT;j++){if(!isfinite(block[j]))return 6;lo=fminf(lo,block[j]);hi=fmaxf(hi,block[j]);}
  if(fwrite(block,sizeof(float),COUNT,stream)!=COUNT)return 7;
  if(++frame%64==0)printf("frame %d extent %.5f %.5f reaction %.4f top %.4f\n",frame,lo,hi,alarm,minDepth);
 }
 fclose(file);fclose(stream);return frame==256?0:8;
}
}
int main(int argc,char**argv){return argc==4?shoal::solve(argv[1],argv[2],argv[3]):1;}
