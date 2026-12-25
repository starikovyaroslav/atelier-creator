#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <vector>
#include <tuple>
#include <cstdint>
struct model_t {};
struct cl_entity_t {model_t*model=nullptr;int index=0;float origin[3]={};struct {int modelindex=0,rendermode=0,renderamt=0;float scale=0,frame=0,framerate=0,origin[3]={};struct{unsigned char r,g,b;}rendercolor;}curstate;};
constexpr int kRenderTransAlpha=4,ET_NORMAL=0;model_t model;
float clockNow=0,eye[3]={0,-1296,64};const char*mapName="maps/arrakis_basin.bsp";const char*argument="1";
bool chapterMode=true,nativeActors=true,enabled=false;
std::vector<std::tuple<int,float,float,float,float,int,int>> submitted;
struct Engine{
 const char*(*pfnGetLevelName)()=[](){return mapName;};
 int Cmd_Argc(){return 2;} float GetClientTime(){return clockNow;}
 model_t* CL_LoadModel(const char*path,int*index){assert(!std::strcmp(path,"sprites/hive/arrakis_wind.spr"));*index=1;return &model;}
 bool CL_CreateVisibleEntity(int,cl_entity_t*e){assert(e->curstate.rendermode==kRenderTransAlpha);assert(e->index>=1550&&e->index<1568);assert(e->curstate.renderamt>0&&e->curstate.renderamt<=190);assert(e->curstate.scale>=.78f&&e->curstate.scale<=1.12f);assert(e->curstate.frame>=0&&e->curstate.frame<=2);assert(e->origin[2]>=22.f&&e->origin[2]<=33.27f);submitted.emplace_back(e->index,e->origin[0],e->origin[1],e->origin[2],e->curstate.scale,e->curstate.renderamt,e->curstate.frame);return true;}
}gEngfuncs;
struct Studio{model_t*(*Mod_ForName)(const char*,int)=[](const char*,int){return &model;};}IEngineStudio;
const char*arg(int){return argument;}
bool number(const char*s,float &x){if(!std::strcmp(s,"1")){x=1;return true;}if(!std::strcmp(s,"0")){x=0;return true;}return false;}
template<class... A>void hiveTelemetry(const char*,A...){}
const float* renderEye(){return eye;}
float distanceSquared(const float*a,const float*b){float d=0;for(int i=0;i<3;i++){float q=a[i]-b[i];d+=q*q;}return d;}
#include "wind_native.inc"
auto sim(){
 resetArrakisWind();argument="1";arrakisWindControl();std::vector<decltype(submitted)> snapshots;int max=0;int total=0;
 for(int f=0;f<1800;f++){clockNow=f/60.f;submitted.clear();drawArrakisWind();assert(submitted.size()<=18);max=std::max(max,int(submitted.size()));total+=submitted.size();if(f%6==0)snapshots.push_back(submitted);}
 assert(max>1&&total>1000&&arrakisWindSequence>10);printf("max=%d submittedSum=%d births=%u\n",max,total,arrakisWindSequence);return snapshots;
}
int main(){const auto a=sim(),b=sim();assert(a==b);
 submitted.clear();enabled=true;drawArrakisWind();assert(submitted.empty());enabled=false;
 nativeActors=false;drawArrakisWind();assert(submitted.empty());nativeActors=true;
 argument="0";arrakisWindControl();assert(!arrakisWindEnabled);drawArrakisWind();assert(submitted.empty());for(auto &p:arrakisWindPuffs)assert(p.born==-100);
 mapName="maps/hive_tithe.bsp";argument="1";arrakisWindControl();assert(!arrakisWindEnabled);
 mapName="maps/arrakis_basin.bsp";argument="junk";arrakisWindControl();assert(!arrakisWindEnabled);
 argument="1";arrakisWindControl();assert(arrakisWindEnabled);resetArrakisWind();assert(!arrakisWindEnabled&&!arrakisWindAttempted);
 puts("PASS deterministic native pool, scene/mode/map/off/reset guards, bounded count/alpha/position");}
