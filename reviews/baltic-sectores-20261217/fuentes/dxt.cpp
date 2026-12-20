// Compresor local para retoque parcial de las máscaras de material y las ortofotos de Baltic.
// La máscara de permiso es por texel, incluso si comparte los extremos de un bloque DXT.
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <cmath>
#include <array>
using namespace std;
struct RGB {
 int x[3];
 int &operator[](int i){return x[i];}
 int operator[](int i)const{return x[i];}
 int error(RGB b)const{
  int u=x[0]-b[0],v=x[1]-b[1],w=x[2]-b[2];return u*u+v*v+w*w;
 }
};
static RGB leer(int n){
 int r=n>>11,g=(n>>5)&63,b=n&31;
 return RGB{(r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2)};
}
static int cod(RGB r,bool mask){
 int a=(clamp(r[0],0,255)*31+127)/255,b=(clamp(r[1],0,255)*63+127)/255,c=(clamp(r[2],0,255)*31+127)/255;
 if(mask&&a*2+b+c*2>64){int rest=a*2+b+c*2-64;if(b>=rest)b-=rest;else if(a>c)--a;else --c;}
 return (a<<11)|(b<<5)|c;
}
static void paleta(RGB *p,int a,int b,bool mask){
 p[0]=leer(a);p[1]=leer(b);
 for(int i=0;i<3;i++){
  p[2][i]=(mask||a>b)?(p[0][i]*2+p[1][i])/3:(p[0][i]+p[1][i])/2;
  p[3][i]=(mask||a>b)?(p[0][i]+p[1][i]*2)/3:0;
 }
}
struct Bloque{
 bool mask;
 RGB old[16],target[16];
 int weight[16],c0,c1,best,active;
 uint32_t bits;
 int a0,a1;
 void test(int a,int b,bool original=false){
  if(!original&&a<b)swap(a,b);
  if(!original&&a==c0&&b==c1)return;
  RGB pal[4];paleta(pal,a,b,mask);
  uint32_t map=0;int coste=0,n=(a>b||mask)?4:3;
  int off[4]={};
  if(mask)for(int j=0;j<4;j++)if(pal[j][0]+pal[j][1]+pal[j][2]>260)off[j]=1<<24;
  for(int i=0;i<16;++i){
   const RGB &color=weight[i]?target[i]:old[i];
   int hit=0,d=color.error(pal[0])+off[0];
   for(int j=1;j<n;++j){int err=color.error(pal[j])+off[j];if(err<d){d=err;hit=j;}}
   if(!weight[i]&&d!=0)return;
   coste+=d*weight[i];if(coste>=best)return;
   map|=uint32_t(hit)<<(2*i);
  }
  if(coste<best){bits=map;best=coste;c0=a;c1=b;}
 }
 void ajustar(){
  for(int rep=0;rep<3&&best>0;++rep){
   if(!mask&&c0<=c1)break;
   int aa=0,bb=0,ab=0,y[2][3]={};
   for(int i=0;i<16;++i){
    int u=(bits>>(2*i))&3;
    int a=(0==u)?3:(1==u?0:(2==u?2:1)),b=3-a;
    int w=weight[i]?weight[i]:256;
    aa+=a*a*w;bb+=b*b*w;ab+=a*b*w;
    for(int k=0;k<3;++k){y[0][k]+=a*w*target[i][k];y[1][k]+=b*w*target[i][k];}
   }
   double det=double(aa)*bb-double(ab)*ab;
   if(det<=0)break;
   RGB a,b;
   for(int k=0;k<3;k++){
    a[k]=int(round(3.*(double(y[0][k])*bb-double(y[1][k])*ab)/det));
    b[k]=int(round(3.*(double(y[1][k])*aa-double(y[0][k])*ab)/det));
   }
   int x=cod(a,mask),z=cod(b,mask),antes=best;
   test(x,z);test(x,c1);test(c0,z);if(best==antes)break;
  }
 }
 bool pintar(uint8_t *dest,const uint8_t *data,const uint8_t *colors,const uint8_t *action,int w){
  a0=dest[0]|(dest[1]<<8);a1=dest[2]|(dest[3]<<8);c0=a0;c1=a1;
  memcpy(&bits,dest+4,4);
  RGB ref[4];paleta(ref,a0,a1,mask);
  int media[3]={},act[3]={},n=0;best=0;int total=0,base=-1;
  for(int j=0;j<4;j++)for(int k=0;k<4;k++){
   int u=4*j+k,s=j*w+k;weight[u]=action[s];
   RGB a,b;
   for(int h=0;h<3;h++){
    a[h]=data[s*4+h];b[h]=weight[u]?colors[s*3+h]:a[h];
    media[h]+=b[h];if(weight[u])act[h]+=b[h]*weight[u];
   }
   if(a.error(ref[(bits>>(u*2))&3])||data[s*4+3]!=255)return false;
   old[u]=a;target[u]=b;total+=weight[u];
   if(weight[u])++n;else base=u;
   best+=weight[u]*a.error(b);
  }
  if(best<4||!n)return false;
  int init=best;
  RGB mean,center;
  for(int k=0;k<3;k++){mean[k]=(media[k]+8)/16;center[k]=(act[k]+total/2)/total;}
  int ca=cod(center,mask),cm=cod(mean,mask);
  int p=0,q=0;
  for(int i=1;i<16;i++)if(target[i].error(mean)>target[p].error(mean))p=i;
  for(int i=1;i<16;i++)if(target[i].error(target[p])>target[q].error(target[p]))q=i;
  int x=cod(target[p],mask),z=cod(target[q],mask);
  test(a0,a1,true);test(x,z);
  if(n<16){
   int id=(bits>>(2*base))&3;
   int ca0=id==0?c0:id==1?c1:cod(old[base],mask);
   test(ca0,ca);test(ca0,x);test(ca0,z);
   test(a0,ca);test(a1,ca);
  }else if(x==z||best>total*72){test(ca,x);test(ca,z);test(cm,cm);}
  if(best>total*6)ajustar();
  if(best>=init)return false;
  dest[0]=c0;dest[1]=c0>>8;dest[2]=c1;dest[3]=c1>>8;
  memcpy(dest+4,&bits,4);return true;
 }
};
extern "C" __declspec(dllexport) int alterar(int ancho,int tipo,uint8_t* salida,const uint8_t *rgba,const uint8_t* objetivo,const uint8_t* permiso){
 if(ancho<4||ancho>512||ancho%4!=0||(tipo!=0xff05&&tipo!=0xff01))return -1;
 int total=0;Bloque b;b.mask=tipo==0xff05;
 int paso=b.mask?16:8;
 for(int y=0;y<ancho;y+=4)for(int x=0;x<ancho;x+=4){
  int i=y*ancho+x;int k=(y/4)*(ancho/4)+x/4;
  bool act=false;for(int u=0;u<4;u++){uint32_t g;memcpy(&g,permiso+i+u*ancho,4);if(g){act=true;break;}}
  if(!act)continue;
  if(b.pintar(salida+k*paso+paso-8,rgba+4*i,objetivo+3*i,permiso+i,ancho))total++;
 }
 return total;
}
