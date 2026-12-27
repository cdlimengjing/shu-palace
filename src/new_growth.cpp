// Per-shot high fidelity for low branches in the west court and streets.
#define SHU_NEAR_LEAVES 1
#include "canopy.cpp"
int main(int argc,char** argv){
 using namespace copse;
 if(argc!=2)return 1;
 FILE *out=fopen(argv[1],"wb");
 if(!out)return 2;
 for(int i=6;i<=13;++i){
  cultivar(78811+uint32_t(i)*8387,1);
  int header[]={i,nv,nf,leaves,canes};
  if(fwrite(header,4,5,out)!=5||fwrite(vertices,sizeof(Vertex),nv,out)!=unsigned(nv)||fwrite(faces,sizeof(Face),nf,out)!=unsigned(nf))return 3;
  printf("specimen %d %d %d leaves %d sprays %d\n",i,nv,nf,leaves,canes);
 }
 return fclose(out)?4:0;
}
