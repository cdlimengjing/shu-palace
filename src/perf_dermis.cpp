// Microrelief in anatomical space. Each sample covers 100 micrometres.
// Output RGBA8 stores ambient fold, melanin, relief, capillary blush.
// The origin is at the midpoint between the eyes, axes right and up in mm.
#include <math.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
namespace {
constexpr int W=1792,H=2048;
const float pi=3.14159265f;
struct Sample {float crease,pigment,z,flush;};
Sample canvas[H][W];
uint32_t state=7804321u;
float unit(){
 state^=state<<13;state^=state>>17;state^=state<<5;
 return float(state>>8)*(1.f/16777216.f);
}
float randf(float a,float b){return a+(b-a)*unit();}
float sat(float t){return t<0?0:t>1?1:t;}
float sq(float t){return t*t;}
float smooth(float t){t=sat(t);return t*t*(3-2*t);}
float spot(float x,float y,float a,float b,float w,float h){return expf(-sq((x-a)/w)-sq((y-b)/h));}
float noise(int x,int y,int seed){
 uint32_t v=uint32_t(x)*15731u+uint32_t(y)*789221u+uint32_t(seed)*16987601u;
 v^=v>>16;v*=0x7feb352du;v^=v>>15;v*=0x846ca68bu;v^=v>>16;
 return (v>>8)*(1.f/16777216.f);
}
float cloud(float x,float y,int k){
 int ix=(int)floorf(x),iy=(int)floorf(y);
 float u=smooth(x-ix),v=smooth(y-iy);
 return (1-v)*((1-u)*noise(ix,iy,k)+u*noise(ix+1,iy,k))
       +v*((1-u)*noise(ix,iy+1,k)+u*noise(ix+1,iy+1,k));
}
// Broken, shallow lines. The deeper side of the fold is darker and a little
// of the displaced tissue rises on the opposite bank. No outlines.
void furrow(float x,float y,float bx,float by,float ex,float ey,
            float width,float opacity,int seed){
 float oldx=x,oldy=y,arclen=0;
 int steps=(int)(hypotf(ex-x,ey-y)*12)+16;
 for(int j=1;j<=steps;++j){
  float t=float(j)/steps,s=1-t;
  float px=s*s*x+2*s*t*bx+t*t*ex,py=s*s*y+2*s*t*by+t*t*ey;
  float nx=oldy-py,ny=px-oldx;
  oldy=py;oldx=px;float len=hypotf(nx,ny)+.0001f;arclen+=len;nx/=len;ny/=len;
  float var=.37f*(cloud(arclen*.39f,2.f,seed)-.5f)+.178f*(cloud(arclen*1.65f,0.f,seed+7)-.5f);
  px+=nx*var;py+=ny*var;
  float bell=powf(sinf(pi*t*.999f),.61f),w=width*(.63f+.54f*bell)*(.76f+.48f*cloud(arclen*.87f,1.f,seed-5));
  float amount=bell*opacity*(.33f+.74f*cloud(arclen*.22f,1.f,seed)+.28f*cloud(arclen*1.37f,1.f,seed+13));
  for(float d=-2.69f;d<2.71f;d+=.061f/w){
   int i=int((px+d*w*nx+89.6f)*10),k=int((py+d*w*ny+125.6f)*10);
   if(i<0||i>=W||k<0||k>=H)continue;
   Sample &p=canvas[k][i];
   float dip=amount*expf(-d*d);
   if(dip>p.crease)p.crease=dip;
   float peak=.22f*amount*expf(-sq((d-1.6f)/.77f));
   if(peak>p.z)p.z=peak;
  }
 }
}
void speck(float x,float z,float a,float b,float hue,float pit,float blood){
 float ang=randf(-1.3f,1.3f),u=cosf(ang),v=sinf(ang);
 int x0=int((x+89.6f)*10.f),y0=int((z+125.6f)*10.f),k=int(fmaxf(a,b)*16.f)+1;
 for(int i=-k;i<=k;i++)for(int j=-k;j<=k;j++){
  if(i+x0<0||j+y0<0||i+x0>=W||j+y0>=H)continue;
  float d=sq((i*u+j*v)*.1f/a)+sq((j*u-i*v)*.1f/b);
  if(d>3.1f)continue;
  Sample &p=canvas[j+y0][i+x0];float s=expf(-1.5f*d)*randf(.72f,1.15f);
  p.pigment+=hue*s;p.z-=pit*s;p.flush+=blood*s;
 }
}
}
int main(int argc,char **argv){
 if(argc!=3)return 1;
 int who=atoi(argv[2]);
 if(who<0||who>2)return 5;
 int senior=who==1;
 state+=380811*who;
 float age=senior?1.f:(who==2?.385f:.51f);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  float x=.1f*(i+.5f)-89.6f,y=.1f*(j+.5f)-125.6f,a=fabsf(x);
  float lip=spot(a,y,17,-73,25,11),nose=spot(a,y,5,-39,15,12);
  float cheek=spot(a,y,47,-28,25,21);
  float low=cloud(x*.091f,y*.091f,7+who),mid=cloud(x*.42f,y*.34f,who==2?93:45),fine=cloud(x*.97f,y*.79f,who==2?118:75);
  float melanin=(.061f*low+.096f*mid+.061f*fine)*(.58f+.54f*age+.45f*cheek);
  melanin+=.62f*spot(a,y,30,-7.3f,19,5.4f)*(.66f*low+.54f*mid+.19f*fine);
  melanin+=.27f*spot(a,y,31,9.3f,22,6)*(.25f+low+.27f*mid);
  melanin+=age*.47f*spot(a,y,29,-81,35,13)*(.38f+mid);
  if(who==2) {
   // Soft under-eye plane. A few dark hairs have a separate geometry pass.
   float u=sat((a-12)/42.f);
   float b=14.1f+3.45f*sinf(pi*(u+.062f))-.64f*u+(x>0?.48f:0.f);
   melanin+=.82f*spot(a,y,31,b,20.2f,2.01f)*(.47f+.58f*low+.48f*mid);
  }
  float blood=sat((.14f+lip*.14f+.53f*cheek+.45f*nose)*(.28f+.47f*low+.42f*mid+.31f*fine));
  float relief=.001f+.062f*cloud(x*2.7f,y*3.1f,38)+.031f*randf(-1,1);
  canvas[j][i]={.0f,melanin,relief,blood};
 }
 int index=4000;
 for(int s=-1;s<=1;s+=2){
  float v=randf(-.64f,.64f);
  // Upper and lower lids, the tear trough, and fine radial lines.
  furrow(s*16.1f,1.5f,s*30.4f,10.45f+v,s*44.f,.72f,.62f,.85f,index++);
  furrow(s*17.9f,-2.3f,s*28.7f,-12.4f+v,s*42.f,-3.3f,.6f,.63f,index++);
  furrow(s*18.3f,-6.8f,s*27.6f,-14.5f+v,s*40.2f,-10.3f,.79f,.47f*age,index++);
  furrow(s*21.f,-7.78f,s*25.8f,-13.1f+v,s*34.8f,-13.2f,.21f,.54f*age,index++);
  for(int k=0;k<6;k++){
   float dy=k*1.45f-5.8f,ox=randf(39.2f,43.2f),ex=randf(48.f,57.4f);
   furrow(s*ox,-1.7f+.46f*dy,s*(ox+ex)*.5f,-3.3f+dy+randf(-1,1),s*ex,-3.f+2.2f*dy+randf(-1,1),
          randf(.19f,.42f),randf(.32f,.74f)*age,index++);
  }
  // Ala, smile crease and the short expression lines to either side of the lips.
  furrow(s*13.4f,-39.4f,s*19.3f,-44.3f,s*12.7f,-50.1f,.77f,.8f,index++);
  furrow(s*14.1f,-47.6f,s*25.2f,-54.4f+v,s*29.3f,-78.6f+v,1.13f,.61f*age,index++);
  furrow(s*15.8f,-48.9f,s*24.4f,-54.f,s*27.7f,-72.6f+v,.32f,.72f*age,index++);
  furrow(s*22.2f,-74.7f,s*26.4f,-79.1f,s*27.7f,-86.6f,.56f,.6f*age,index++);
  furrow(s*5.8f,12.3f,s*4.76f,18.3f,s*9.3f,25.9f+v,.42f,.6f*age,index++);
 }
 for(int i=0;i<4;i++){
  float z=25.f+i*4.24f+randf(-1.1f,1.1f);
  furrow(randf(-44.f,-19.f),z+1.6f,randf(-8,8),z-3.f,randf(19.f,45.f),z+randf(-.7f,2.1f),randf(.27f,.51f),randf(.24f,.56f)*age,index++);
 }
 for(int n=0;n<43500;n++){
  float x=randf(-74.f,74.f),y=randf(-113.f,61.f),a=fabsf(x);
  if((a<16&&y>-84&&y<-67)||(a<47&&a>14&&fabsf(y)<5))continue;
  float r=randf(.063f,.226f)*(1.f+.29f*spot(a,y,13,-36,12,16));
  speck(x,y,r,r*randf(.84f,1.82f),randf(.07f,.41f)*age,randf(.1f,.34f),randf(.013f,.18f));
 }
 for(int n=0;n<704;n++){
  float x=randf(-70,70),y=randf(-91,47),a=fabsf(x),r=randf(.18f,.91f);
  speck(x,y,r,r*randf(.54f,1.34f),randf(.12f,.62f)*(.28f+.73f*spot(a,y,42,-25,19,19))*age,.032f,randf(.08f,.51f));
 }
 if(senior)for(int n=0;n<2800;n++){
  float x=randf(-63,63),y=randf(-107,-49),a=fabsf(x);
  if(!(y<-71.f+.58f*(a-28.f))||(a<23&&y>-86))continue;
  speck(x,y,.155f,.29f,randf(.27f,.91f),randf(.04f,.21f),.0f);
 }
 FILE*f=fopen(argv[1],"wb");if(!f)return 2;
 uint8_t bytes[W*4];int covered=0;
 for(int j=0;j<H;j++){
  for(int i=0;i<W;i++){
   auto &p=canvas[j][i];
   float c[]={p.crease,p.pigment,.52f+p.z-.57f*p.crease,p.flush};
   if(p.crease>.26f)covered++;
   for(int a=0;a<4;a++)bytes[4*i+a]=(uint8_t)(sat(c[a])*255+.5f);
  }
  if(fwrite(bytes,1,sizeof(bytes),f)!=sizeof(bytes))return 3;
 }
 fclose(f);printf("head %d, %d x %d at 0.10 mm, crease samples %d\n",who,W,H,covered);
 return covered>450?0:4;
}
