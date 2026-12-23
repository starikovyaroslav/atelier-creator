#include "hud.h"
#include "cl_util.h"
#include "const.h"
#include "entity_types.h"
#include "ref_params.h"
#include "hive_client.h"
#include "r_studioint.h"
extern engine_studio_api_t IEngineStudio;
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <cstdio>

// The client cannot authorize gameplay or rewards. It renders snapshots
// validated by the existing Hive server. Commands are local renderer commands.
namespace {
constexpr int kSlots=48; // 12 players + NPCs/quest marker/scene props.
struct Actor {
    bool present=false;
    char model[64]={};
    float position[3]={},yaw=0;
    int sequence=0;
};
struct Frame {
    Actor actors[kSlots];
    float origin[3]={},angles[3]={};
};
Frame staged,active;
bool enabled=false,collecting=false;
cl_entity_t visible[kSlots]={};
char loadedName[kSlots][64]={};
bool number(const char *text,float &value) {
    char *end=nullptr;
    const float n=std::strtof(text,&end);
    if(!text[0]||!end||*end||!std::isfinite(n)||n < -8192 || n > 8192)return false;
    value=n;return true;
}
bool ident(const char *name) {
    const size_t len=std::strlen(name);
    if(!len||len>40)return false;
    for(size_t i=0;i<len;i++)if(!((name[i]>='a'&&name[i]<='z')||(name[i]>='0'&&name[i]<='9')||name[i]=='_'))return false;
    return true;
}
const char *arg(int n){return gEngfuncs.Cmd_Argv(n);}
void ping(){gEngfuncs.Con_Printf("HIVE_RENDER_BRIDGE_V1\n");}
void begin(){staged=Frame();collecting=true;}
void actor(){
    if(!collecting||gEngfuncs.Cmd_Argc()!=8)return;
    float rawSlot,x,y,z,yaw,sequence;
    if(!number(arg(1),rawSlot)||!ident(arg(2))||!number(arg(3),x)||!number(arg(4),y)||!number(arg(5),z)||!number(arg(6),yaw)||!number(arg(7),sequence))return;
    const int slot=static_cast<int>(rawSlot),seq=static_cast<int>(sequence);
    if(slot<0||slot>=kSlots||rawSlot!=slot||seq<0||seq>9||sequence!=seq)return;
    Actor &a=staged.actors[slot];a.present=true;
    std::snprintf(a.model,sizeof(a.model),"models/hive/%s.mdl",arg(2));
    a.position[0]=x;a.position[1]=y;a.position[2]=z;a.yaw=yaw;a.sequence=seq;
}
void camera(){
    if(!collecting||gEngfuncs.Cmd_Argc()!=6)return;
    for(int i=0;i<3;i++)if(!number(arg(i+1),staged.origin[i]))return;
    if(!number(arg(4),staged.angles[0])||!number(arg(5),staged.angles[1]))return;
    staged.angles[2]=0;
}
void commit(){if(!collecting)return;active=staged;collecting=false;enabled=true;}
void clear(){enabled=collecting=false;active=Frame();}
} // namespace

void Hive_Init(){
    gEngfuncs.pfnAddCommand("hive_ping",ping);
    gEngfuncs.pfnAddCommand("hive_begin",begin);
    gEngfuncs.pfnAddCommand("hive_actor",actor);
    gEngfuncs.pfnAddCommand("hive_camera",camera);
    gEngfuncs.pfnAddCommand("hive_commit",commit);
    gEngfuncs.pfnAddCommand("hive_clear",clear);
}
bool Hive_Active(){return enabled;}
void Hive_ApplyCamera(ref_params_s *params){
    if(!enabled)return;
    // View originates from the confirmed MMO position, not the local HL spawn.
    for(int i=0;i<3;i++){params->vieworg[i]=active.origin[i];params->viewangles[i]=active.angles[i];}
}
void Hive_DrawActors(){
    if(!enabled)return;
    for(int i=0;i<kSlots;i++){
        const Actor &a=active.actors[i];if(!a.present)continue;
        cl_entity_t &e=visible[i];
        if(!e.model||std::strcmp(loadedName[i],a.model)){
            int index=0;auto *model=gEngfuncs.CL_LoadModel(a.model,&index);
            // CL_LoadModel only recognizes server-precache slots. Locally
            // synthesized avatars have verified model paths but are not in that list.
            if(!model&&IEngineStudio.Mod_ForName){model=IEngineStudio.Mod_ForName(a.model,0);index=0;}
            if(!model)continue;
            gEngfuncs.Con_Printf("HIVE_ACTOR_LOADED %s\n",a.model);
            e=cl_entity_t{};
            std::snprintf(loadedName[i],sizeof(loadedName[i]),"%s",a.model);
            e.model=model;e.index=1000+i;e.player=0;e.curstate.modelindex=index;e.curstate.scale=1;
            e.curstate.framerate=1;e.curstate.renderamt=255;e.curstate.animtime=gEngfuncs.GetClientTime();
        }
        if(e.curstate.sequence!=a.sequence){e.curstate.sequence=a.sequence;e.curstate.frame=0;e.curstate.animtime=gEngfuncs.GetClientTime();}
        for(int k=0;k<3;k++){e.origin[k]=a.position[k];e.curstate.origin[k]=a.position[k];}
        e.angles[1]=a.yaw;e.curstate.angles[1]=a.yaw;
        gEngfuncs.CL_CreateVisibleEntity(ET_NORMAL,&e);
    }
}
