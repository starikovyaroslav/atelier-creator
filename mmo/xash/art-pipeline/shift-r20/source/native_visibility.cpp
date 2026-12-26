// Exact finite segment classification against original BSP world render hull.
// No collision/world changes, read-only visibility for offline light authoring.
#include <cmath>
#include <cstdint>
struct Scene{const double* planes;const int32_t* nodes;const int32_t* leaves;int count;};
static bool clear(const Scene &s,int node,const double* a,const double* b,int depth){
 if(node<0)return s.leaves[-node-1]!=-2;
 if(node>=s.count||depth>200)return false;
 const int32_t *n=s.nodes+3*node;const double *pl=s.planes+4*n[0];
 const double da=a[0]*pl[0]+a[1]*pl[1]+a[2]*pl[2]-pl[3],db=b[0]*pl[0]+b[1]*pl[1]+b[2]*pl[2]-pl[3];
 if(da>=0&&db>=0)return clear(s,n[1],a,b,depth+1);
 if(da<0&&db<0)return clear(s,n[2],a,b,depth+1);
 const double t=da/(da-db);double m[3];for(int i=0;i<3;i++)m[i]=a[i]+t*(b[i]-a[i]);
 const int first=da<0?2:1,second=3-first;return clear(s,n[first],a,m,depth+1)&&clear(s,n[second],m,b,depth+1);
}
extern "C" void visibility(const double* planes,const int32_t* nodes,const int32_t* leaves,int count,int root,const double* from,const double* to,int n,uint8_t* out){
 Scene s{planes,nodes,leaves,count};for(int i=0;i<n;i++)out[i]=clear(s,root,from,to+3*i,0)?1:0;
}
