// Visor de inspección local. Entrada de triángulos ODOL en espacio de cámara, texturas RGBA locales.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cmath>
using namespace std;
struct V{float x,y,z,u,v,nx,ny,nz;};
struct Face{int a,b,c,m;};
struct M{int width,height,kind,res;uint8_t *p;};
inline float sat(float x){return min(255.f,max(x,0.f));}
inline int wrap(int x,int n){return (x%n+n)%n;}
inline V cut(const V&a,const V&b,float f){
 float z=(f-a.z)/(b.z-a.z);
 return V{a.x+(b.x-a.x)*z,a.y+(b.y-a.y)*z,f,a.u+(b.u-a.u)*z,a.v+(b.v-a.v)*z,a.nx+(b.nx-a.nx)*z,a.ny+(b.ny-a.ny)*z,a.nz+(b.nz-a.nz)*z};
}
struct Lens{
 int w,h;float fx;float*buf;float*img;M*tex;
 void tri(V a,V b,V c,int mat){
  float ax=a.x*fx/a.z+w*.5f,ay=h*.5f-a.y*fx/a.z,bx=b.x*fx/b.z+w*.5f,by=h*.5f-b.y*fx/b.z,cx=c.x*fx/c.z+w*.5f,cy=h*.5f-c.y*fx/c.z;
  float det=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay);
  M q=tex[mat];
  if(det<1.e-6f)return;
  int left=max(0,(int)floor(min(ax,min(bx,cx)))),top=max(0,(int)floor(min(ay,min(by,cy)))),right=min(w-1,(int)ceil(max(ax,max(bx,cx)))),bottom=min(h-1,(int)ceil(max(ay,max(by,cy))));
  if(left>right || top>bottom)return;
  for(int j=top;j<=bottom;j++)for(int i=left;i<=right;i++){
   float dx=i+.5f-ax,dy=j+.5f-ay;
   float B=((cy-ay)*dx-(cx-ax)*dy)/det,C=((bx-ax)*dy-(by-ay)*dx)/det,A=1-B-C;
   if(min(min(A,B),C)<-1.e-6f)continue;
   A/=a.z;B/=b.z;C/=c.z;float z=1/(A+B+C);
   int pos=j*w+i;if(z>=buf[pos])continue;
   A*=z;B*=z;C*=z;
   float u=(A*a.u+B*b.u+C*c.u)*q.width-.5f,v=(A*a.v+B*b.v+C*c.v)*q.height-.5f;
   int x0=floor(u),y0=floor(v);u-=x0;v-=y0;
   int x=wrap(x0,q.width),X=wrap(x0+1,q.width),y=wrap(y0,q.height)*q.width,Y=wrap(y0+1,q.height)*q.width;
   uint8_t *m=q.p;
   float val[4]={};
   for(int l=0;l<4;l++){
    val[l]=(m[(x+y)*4+l]*(1-u)+m[(X+y)*4+l]*u)*(1-v)+(m[(x+Y)*4+l]*(1-u)+m[(X+Y)*4+l]*u)*v;
   }
   if(q.kind==1 && val[3]<100)continue;
   float nz=A*a.nz+B*b.nz+C*c.nz,nx=A*a.nx+B*b.nx+C*c.nx,ny=A*a.ny+B*b.ny+C*c.ny;
   float sun=max(0.f,-nx*.36f-ny*.56f+nz*.734f);
   float illum=.705f+.272f*nz+.398f*sun+.082f*ny;
   float *p=img+pos*3;
   if(q.kind==2){
    for(int k=0;k<3;k++)p[k]=p[k]*.872f+val[k]*.055f+8+k*2;
   } else{
    buf[pos]=z;
    for(int k=0;k<3;k++)p[k]=min(255.f,val[k]*illum*(1.025f-k*.016f)+4.0f);
   }
  }
 }
};
extern "C" __declspec(dllexport) void pintar(int w,int h,float focal,V*vert,int nv,Face*faces,int nf,M*tex,int nt,uint8_t*out){
 int n=w*h;vector<float> depths(n,200.f),colors(n*3);
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
  float *p=&colors[3*(j*w+i)];float f=float(j)/h;
  p[0]=166+60*f;p[1]=192+43*f;p[2]=211+23*f;
 }
 Lens lens{w,h,focal,depths.data(),colors.data(),tex};
 for(int g=0;g<2;g++)for(int i=0;i<nf;i++){
  Face f=faces[i];
  if(min(f.a,min(f.b,f.c))<0||max(f.a,max(f.b,f.c))>=nv||f.m<0||f.m>=nt||(tex[f.m].kind==2)!=bool(g))continue;
  const V src[3]={vert[f.a],vert[f.b],vert[f.c]};
  V p[6];int count=0;float clip=.047f;
  for(int k=0;k<3;k++){
   V a=src[k],b=src[(k+1)%3];if(a.z>clip)p[count++]=a;
   if((a.z>clip)!=(b.z>clip))p[count++]=cut(a,b,clip);
  }
  for(int j=2;j<count;j++)lens.tri(p[0],p[j-1],p[j],f.m);
 }
 // Sombreado de contacto de radio limitado. No modifica la forma ni elimina intersecciones.
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
  int p=j*w+i;float z=depths[p],shade=0;
  if(z<100){
   for(int d:{3,7,17,31,57})for(int a:{0,1,2,3}){
    int dx=a==0?0:d,dy=a==1?0:(a==3?-d:d);
    if(i<dx||i+dx>=w||j<abs(dy)||j+abs(dy)>=h)continue;
    int dp=dx+dy*w;float k=z*d/focal;
    float q=z-depths[p+dp],r=z-depths[p-dp];
    if(q>k*.26f && q<1.2f && r>-q*.74f)shade+=min(1.f,q/k);
    if(r>k*.26f && r<1.2f && q>-r*.74f)shade+=min(1.f,r/k);
   }
  }
  for(int k=0;k<3;k++)out[p*3+k]=uint8_t(sat(colors[p*3+k]*max(.56f,1-shade*.033f)));
 }
}
