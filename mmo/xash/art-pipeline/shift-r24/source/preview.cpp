// Offline UV and pose inspection, same orthographic projection in both panes.
#include <algorithm>
#include <cmath>
using namespace std;
struct Vertex {float x,y,z,u,v,r,g,b;};
extern "C" void draw(int w,int h,unsigned char* rgb,float* depth,int count,const Vertex* t,int tw,int th,const unsigned char* tex,int emit) {
 for(int i=0;i<count;i++,t+=3){
  auto &a=t[0],&b=t[1],&c=t[2];
  float D=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y);
  if(abs(D)<0.0001f) continue;
  int x0=max(0,int(min({a.x,b.x,c.x}))),x1=min(w-1,int(max({a.x,b.x,c.x})));
  int y0=max(0,int(min({a.y,b.y,c.y}))),y1=min(h-1,int(max({a.y,b.y,c.y})));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   float A=((b.y-c.y)*(x-c.x)+(c.x-b.x)*(y-c.y))/D;
   float B=((c.y-a.y)*(x-c.x)+(a.x-c.x)*(y-c.y))/D;
   float C=1-A-B;if(min({A,B,C})<-.00001)continue;
   int idx=y*w+x;float z=A*a.z+B*b.z+C*c.z;
   if(z<depth[idx])continue;
   depth[idx]=z;
   int u=clamp(int(A*a.u+B*b.u+C*c.u),0,tw-1),v=clamp(int(A*a.v+B*b.v+C*c.v),0,th-1);
   auto pix=tex+(v*tw+u)*3;auto dst=rgb+idx*3;
   dst[0]=min(255.f,pix[0]*(emit?1.2f:A*a.r+B*b.r+C*c.r));
   dst[1]=min(255.f,pix[1]*(emit?1.2f:A*a.g+B*b.g+C*c.g));
   dst[2]=min(255.f,pix[2]*(emit?1.2f:A*a.b+B*b.b+C*c.b));
  }
 }
}
