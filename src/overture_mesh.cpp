// Orthographic depth / normals / UV pass of the actual H3.5 glTF mesh.
struct V {float x,y,z;};
struct P {float depth,nx,ny,nz,u,v;};
extern "C" __declspec(dllexport) void scan(int w,int h,int n,int count,V* pts,V* norm,float* uv,int* ix,V* proj,P* buf,float cs,float sn,float scale,float cy,float dx){
 for(int i=0;i<n;i++){
  V p=pts[i];
  proj[i]={dx+scale*(-p.z*cs-p.x*sn),h*.5f+(cy-p.y)*scale,p.x*cs-p.z*sn};
 }
 for(int j=0;j<count;j+=3){
  int i=ix[j],k=ix[j+1],l=ix[j+2];
  V a=proj[i],b=proj[k],c=proj[l];
  float e=b.x-a.x,f=b.y-a.y,g=c.x-a.x,h1=c.y-a.y,D=e*h1-g*f;
  if(D>=-1.e-7f)continue;
  int L=int(__builtin_fminf(a.x,__builtin_fminf(b.x,c.x))),R=int(__builtin_fmaxf(a.x,__builtin_fmaxf(b.x,c.x)));
  int T=int(__builtin_fminf(a.y,__builtin_fminf(b.y,c.y))),B=int(__builtin_fmaxf(a.y,__builtin_fmaxf(b.y,c.y)));
  if(L<0)L=0;if(R>=w)R=w-1;if(T<0)T=0;if(B>=h)B=h-1;
  for(int y=T;y<=B;y++) for(int x=L;x<=R;x++){
   float t=((x-a.x)*h1-(y-a.y)*g)/D,r=((y-a.y)*e-(x-a.x)*f)/D,s=1-t-r;
   if(t<-.00001f||r<-.00001f||s<-.00001f)continue;
   float z=a.z*s+b.z*t+c.z*r;
   P &o=buf[y*w+x];if(z<o.depth)continue;
   V m=norm[i],p=norm[k],q=norm[l];
   float X=m.x*s+p.x*t+q.x*r,Z=m.z*s+p.z*t+q.z*r;
   o={z,-Z*cs-X*sn,m.y*s+p.y*t+q.y*r,X*cs-Z*sn,uv[2*i]*s+uv[2*k]*t+uv[2*l]*r,uv[2*i+1]*s+uv[2*k+1]*t+uv[2*l+1]*r};
  }
 }
}
