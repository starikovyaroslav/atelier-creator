#include "hud.h"
#include "cl_util.h"
#include "const.h"
#include "entity_types.h"
#include "ref_params.h"
#include "hive_client.h"
#include "r_studioint.h"
#include "r_efx.h"
#include "event_api.h"
#include "pmtrace.h"
#include "pm_defs.h"
extern engine_studio_api_t IEngineStudio;
#include <cmath>
#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <cstdio>

// The client cannot authorize gameplay or rewards. It renders snapshots
// validated by the existing Hive server. Commands are local renderer commands.
namespace {
constexpr int kDynamic=48,kSlots=96; // independent persistent decorative model slots.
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
Actor staticActors[kSlots-kDynamic]={};
bool enabled=false,collecting=false,nativeActors=false;
bool atmosphere=false,sectorPower=false,ambientParticles=false;
float lastSteam=0;
bool labEnabled=false,labLightRight=false,labMaterialLighting=false,atriumLighting=false;
bool arrivalLookMode=false,arrivalLookEnabled=false;float arrivalLookAfter=0;
float lastLabTelemetry=-1;
float labFrameMs[120]={};int labFrameCount=0;
float labEye[3]={},labAngles[3]={};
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
void actorTo(bool persistent){
    if((!persistent&&!collecting)||gEngfuncs.Cmd_Argc()!=8)return;
    float rawSlot,x,y,z,yaw,sequence;
    if(!number(arg(1),rawSlot)||!ident(arg(2))||!number(arg(3),x)||!number(arg(4),y)||!number(arg(5),z)||!number(arg(6),yaw)||!number(arg(7),sequence))return;
    const int slot=static_cast<int>(rawSlot),seq=static_cast<int>(sequence);
    if(slot<0||slot>=(persistent?kSlots-kDynamic:kDynamic)||rawSlot!=slot||seq<0||seq>10||sequence!=seq)return;
    Actor &a=persistent?staticActors[slot]:staged.actors[slot];a.present=true;
    std::snprintf(a.model,sizeof(a.model),"models/hive/%s.mdl",arg(2));
    a.position[0]=x;a.position[1]=y;a.position[2]=z;a.yaw=yaw;a.sequence=seq;
}
void actor(){actorTo(false);}
void staticActor(){actorTo(true);}
void camera(){
    if(!collecting||gEngfuncs.Cmd_Argc()!=6)return;
    for(int i=0;i<3;i++)if(!number(arg(i+1),staged.origin[i]))return;
    if(!number(arg(4),staged.angles[0])||!number(arg(5),staged.angles[1]))return;
    staged.angles[2]=0;
}
void commit(){if(!collecting)return;active=staged;collecting=false;enabled=true;nativeActors=false;}
void nativeCommit(){if(!collecting||!labEnabled)return;active=staged;collecting=false;enabled=false;nativeActors=true;}
void arrivalGate(){if(labEnabled&&atriumLighting)gEngfuncs.pfnServerCmd("hive_arrival_gate_open");}
void arrivalLook(){
    if(!labEnabled||!atriumLighting||gEngfuncs.Cmd_Argc()!=2)return;
    float value;if(!number(arg(1),value)||(value!=0&&value!=1))return;
    arrivalLookMode=true;arrivalLookEnabled=value==1;
    arrivalLookAfter=arrivalLookEnabled?gEngfuncs.GetClientTime()+.15f:0;
    gEngfuncs.Con_Printf("HIVE_ARRIVAL_LOOK %d\n",arrivalLookEnabled?1:0);
}
void arrivalLiftStart(){if(labEnabled&&atriumLighting)gEngfuncs.pfnServerCmd("hive_arrival_lift_start");}
void arrivalLiftSample(){if(labEnabled&&atriumLighting)gEngfuncs.pfnServerCmd("hive_arrival_lift_sample");}
void arrivalCameraUpdate(){
    // Same native cinematic camera as hive_commit, without resetting
    // resident snapshots for every server-position telemetry sample.
    if(!labEnabled||!atriumLighting||!enabled||collecting||gEngfuncs.Cmd_Argc()!=6)return;
    float view[5];for(int i=0;i<5;i++)if(!number(arg(i+1),view[i]))return;
    if(view[3]<-89||view[3]>89||view[4]<-360||view[4]>360)return;
    for(int i=0;i<3;i++)active.origin[i]=view[i];
    active.angles[0]=view[3];active.angles[1]=view[4];active.angles[2]=0;
}

void setAtmosphere(){
    if(gEngfuncs.Cmd_Argc()!=3)return;
    float power,particles;if(!number(arg(1),power)||!number(arg(2),particles))return;
    atmosphere=true;sectorPower=power==1;ambientParticles=particles==1;
    gEngfuncs.Con_Printf("HIVE_ATMOSPHERE power=%d particles=%d\n",sectorPower?1:0,ambientParticles?1:0);
}
void steamParticle(particle_t *p,float dt){
    if(!p||dt<=0||dt>.25f)return;
    for(int k=0;k<3;k++)p->org[k]+=p->vel[k]*dt;
}
void drawAtmosphere(){
    if(!atmosphere||!gEngfuncs.pEfxAPI)return;
    const float now=gEngfuncs.GetClientTime();
    const float lamps[4][3]={{180,900,105},{-180,900,105},{180,1224,105},{-180,1224,105}};
    for(int i=0;i<4;i++){
        const float dx=lamps[i][0]-active.origin[0],dy=lamps[i][1]-active.origin[1];
        if(dx*dx+dy*dy>1000*1000)continue;
        dlight_t *dl=gEngfuncs.pEfxAPI->CL_AllocDlight(9100+i);if(!dl)continue;
        for(int k=0;k<3;k++)dl->origin[k]=lamps[i][k];
        dl->radius=sectorPower?240.0f:95.0f;dl->color.r=sectorPower?82:175;dl->color.g=sectorPower?205:45;dl->color.b=sectorPower?175:24;
        dl->die=now+.2f;dl->decay=0;dl->minlight=0;
    }
    if(!ambientParticles||now-lastSteam<.18f)return;
    lastSteam=now;
    for(int side=-1;side<=1;side+=2){
       const float x=side*158.0f,y=1100.0f,dx=x-active.origin[0],dy=y-active.origin[1];
       if(dx*dx+dy*dy>520*520)continue;
       particle_t *p=gEngfuncs.pEfxAPI->R_AllocParticle(steamParticle);if(!p)continue;
       p->type=pt_clientcustom;p->org[0]=x+gEngfuncs.pfnRandomFloat(-12,12);p->org[1]=y+gEngfuncs.pfnRandomFloat(-12,12);p->org[2]=22;
       p->vel[0]=gEngfuncs.pfnRandomFloat(-9,9);p->vel[1]=gEngfuncs.pfnRandomFloat(-6,6);p->vel[2]=gEngfuncs.pfnRandomFloat(18,36);
       p->color=gEngfuncs.pEfxAPI->R_LookupColor(132,143,140);gEngfuncs.pEfxAPI->R_GetPackedColor(&p->packedColor,p->color);p->die=now+1.7f;
    }
}
void labEnable(){labEnabled=true;labMaterialLighting=true;atriumLighting=false;lastLabTelemetry=-1;labFrameCount=0;gEngfuncs.Con_Printf("HIVE_LAB_ENABLED\n");}
void spaceEnable(){labEnabled=true;labMaterialLighting=false;atriumLighting=true;lastLabTelemetry=-1;labFrameCount=0;gEngfuncs.Con_Printf("HIVE_SPACE_ENABLED\n");}
pmtrace_t traceNativeTo(float *end){
    pmtrace_t trace={};
    auto *ev=gEngfuncs.pEventAPI;
    if(!ev){trace.startsolid=1;return trace;}
    ev->EV_SetUpPlayerPrediction(0,1);ev->EV_PushPMStates();
    ev->EV_SetSolidPlayers(-1);ev->EV_SetTraceHull(2);ev->EV_PlayerTrace(labEye,end,PM_STUDIO_IGNORE,-1,&trace);ev->EV_PopPMStates();
    return trace;
}
void labTrace(){
    if(!labEnabled||!gEngfuncs.pEventAPI)return;
    constexpr float rad=3.14159265358979323846f/180.0f;
    const float pitch=labAngles[0]*rad,yaw=labAngles[1]*rad;
    float end[3]={labEye[0]+96*std::cos(pitch)*std::cos(yaw),labEye[1]+96*std::cos(pitch)*std::sin(yaw),labEye[2]-96*std::sin(pitch)};
    const pmtrace_t trace=traceNativeTo(end);
    gEngfuncs.Con_Printf("HIVE_LAB_TRACE %.4f %d %d %.2f %.2f %.2f\n",trace.fraction,trace.ent,trace.startsolid,trace.endpos[0],trace.endpos[1],trace.endpos[2]);
}
void nativeTraceTarget(){
    // Query is local, read-only and limited to a short environmental interaction.
    if(!labEnabled||!gEngfuncs.pEventAPI||gEngfuncs.Cmd_Argc()!=5)return;
    const char *token=arg(1);const size_t len=std::strlen(token);
    if(!len||len>8)return;
    for(size_t i=0;i<len;i++)if(token[i]<'0'||token[i]>'9')return;
    float end[3]={};float dist2=0;
    for(int i=0;i<3;i++){if(!number(arg(i+2),end[i]))return;float d=end[i]-labEye[i];dist2+=d*d;}
    if(dist2>144*144){gEngfuncs.Con_Printf("HIVE_NATIVE_TRACE %s 0.0000 -1 1\n",token);return;}
    const pmtrace_t trace=traceNativeTo(end);
    gEngfuncs.Con_Printf("HIVE_NATIVE_TRACE %s %.4f %d %d\n",token,trace.fraction,trace.ent,trace.startsolid);
}
void labLight(){if(!labEnabled)return;labLightRight=!labLightRight;gEngfuncs.Con_Printf("HIVE_LAB_LIGHT %d\n",labLightRight?1:0);}
void drawLabLight(){
    if(!labEnabled||!labMaterialLighting||!gEngfuncs.pEfxAPI)return;
    dlight_t *dl=gEngfuncs.pEfxAPI->CL_AllocDlight(9230);
    if(!dl)return;
    dl->origin[0]=labLightRight?200.0f:-200.0f;
    dl->origin[1]=350.0f;dl->origin[2]=95.0f;
    dl->radius=380;dl->color.r=205;dl->color.g=210;dl->color.b=180;
    dl->die=gEngfuncs.GetClientTime()+.2f;dl->decay=0;dl->minlight=0;
}
void drawAtriumLights(){
    if(!labEnabled||!atriumLighting||!gEngfuncs.pEfxAPI)return;
    const float positions[4][3]={{-594,-684,242},{-594,-144,242},{-594,324,242},{594,-324,242}};
    for(int i=0;i<4;i++){
        dlight_t *dl=gEngfuncs.pEfxAPI->CL_AllocDlight(9300+i);if(!dl)continue;
        for(int k=0;k<3;k++)dl->origin[k]=positions[i][k];
        dl->radius=235;dl->color.r=236;dl->color.g=165;dl->color.b=85;
        dl->die=gEngfuncs.GetClientTime()+.2f;dl->decay=0;dl->minlight=0;
    }
}
void clear(){arrivalLookMode=arrivalLookEnabled=false;arrivalLookAfter=0;nativeActors=false;enabled=collecting=false;atmosphere=false;labEnabled=false;atriumLighting=false;active=Frame();}
} // namespace

void Hive_Init(){
    gEngfuncs.pfnAddCommand("hive_ping",ping);
    gEngfuncs.pfnAddCommand("hive_begin",begin);
    gEngfuncs.pfnAddCommand("hive_actor",actor);
    gEngfuncs.pfnAddCommand("hive_static",staticActor);
    gEngfuncs.pfnAddCommand("hive_camera",camera);
    gEngfuncs.pfnAddCommand("hive_commit",commit);
    gEngfuncs.pfnAddCommand("hive_native_commit",nativeCommit);
    gEngfuncs.pfnAddCommand("hive_arrival_gate",arrivalGate);
    gEngfuncs.pfnAddCommand("hive_arrival_look",arrivalLook);
    gEngfuncs.pfnAddCommand("hive_arrival_lift_start",arrivalLiftStart);
    gEngfuncs.pfnAddCommand("hive_arrival_lift_sample",arrivalLiftSample);
    gEngfuncs.pfnAddCommand("hive_arrival_camera",arrivalCameraUpdate);
    gEngfuncs.pfnAddCommand("hive_clear",clear);
    gEngfuncs.pfnAddCommand("hive_atmosphere",setAtmosphere);
    gEngfuncs.pfnAddCommand("hive_lab_enable",labEnable);
    gEngfuncs.pfnAddCommand("hive_space_enable",spaceEnable);
    gEngfuncs.pfnAddCommand("hive_lab_light",labLight);
    gEngfuncs.pfnAddCommand("hive_lab_trace",labTrace);
    gEngfuncs.pfnAddCommand("hive_native_trace",nativeTraceTarget);
}
bool Hive_Active(){return enabled;}
bool Hive_ArrivalLookAllowed(){return !arrivalLookMode||(arrivalLookEnabled&&gEngfuncs.GetClientTime()>=arrivalLookAfter);}
void Hive_ApplyCamera(ref_params_s *params){
    if(!enabled)return;
    // View originates from the confirmed MMO position, not the local HL spawn.
    for(int i=0;i<3;i++){params->vieworg[i]=active.origin[i];params->viewangles[i]=active.angles[i];}
}
void Hive_LabTelemetry(ref_params_s *params){
    if(!labEnabled||!params)return;
    for(int i=0;i<3;i++){labEye[i]=params->simorg[i]+params->viewheight[i];labAngles[i]=params->cl_viewangles[i];}
    if(params->frametime>0&&params->frametime<2){
        labFrameMs[labFrameCount++]=params->frametime*1000;
        if(labFrameCount==120){
            float sum=0;for(float v:labFrameMs)sum+=v;
            std::sort(labFrameMs,labFrameMs+120);
            gEngfuncs.Con_Printf("HIVE_ENGINE_PERF 120 %.2f %.2f\n",sum/120,labFrameMs[113]);
            labFrameCount=0;
        }
    }
    if(params->time-lastLabTelemetry<.15f)return;
    lastLabTelemetry=params->time;
    // Actual predicted engine position/angles, never invented by JS.
    gEngfuncs.Con_Printf("HIVE_LAB_POSE %.2f %.2f %.2f %.2f %.2f %d\n",
        params->simorg[0],params->simorg[1],params->simorg[2],
        params->cl_viewangles[0],params->cl_viewangles[1],params->onground);
    gEngfuncs.Con_Printf("HIVE_NATIVE_POSE %.2f %.2f %.2f %.2f %.2f %.2f %d\n",params->simorg[0],params->simorg[1],params->simorg[2],params->cl_viewangles[0],params->cl_viewangles[1],params->viewheight[2],params->onground);
}
void Hive_DrawActors(){
    drawLabLight();drawAtriumLights();
    if(!enabled&&!nativeActors)return;
    drawAtmosphere();
    int loadedThisFrame=0;
    for(int i=0;i<kSlots;i++){
        const Actor &a=i<kDynamic?active.actors[i]:staticActors[i-kDynamic];if(!a.present)continue;
        if(i>=kDynamic){
          const float dx=a.position[0]-active.origin[0],dy=a.position[1]-active.origin[1];
          if(dx*dx+dy*dy>1600*1600)continue;
        }
        cl_entity_t &e=visible[i];
        if(!e.model||std::strcmp(loadedName[i],a.model)){
            if(i>=kDynamic&&loadedThisFrame>=3)continue;
            int index=0;auto *model=gEngfuncs.CL_LoadModel(a.model,&index);
            // CL_LoadModel only recognizes server-precache slots. Locally
            // synthesized avatars have verified model paths but are not in that list.
            if(!model&&IEngineStudio.Mod_ForName){model=IEngineStudio.Mod_ForName(a.model,0);index=0;}
            if(!model)continue;
            ++loadedThisFrame;gEngfuncs.Con_Printf("HIVE_ACTOR_LOADED %s\n",a.model);
            e=cl_entity_t{};
            std::snprintf(loadedName[i],sizeof(loadedName[i]),"%s",a.model);
            e.model=model;e.index=1000+i;e.player=0;e.curstate.modelindex=index;e.curstate.scale=1;
            e.curstate.framerate=1;e.curstate.renderamt=255;e.curstate.animtime=gEngfuncs.GetClientTime();
        }
        if(e.curstate.sequence!=a.sequence){gEngfuncs.Con_Printf("HIVE_ACTOR_SEQUENCE %d %d\n",i,a.sequence);e.curstate.sequence=a.sequence;e.curstate.frame=0;e.curstate.animtime=gEngfuncs.GetClientTime();}
        for(int k=0;k<3;k++){e.origin[k]=a.position[k];e.curstate.origin[k]=a.position[k];}
        e.angles[1]=a.yaw;e.curstate.angles[1]=a.yaw;
        gEngfuncs.CL_CreateVisibleEntity(ET_NORMAL,&e);
    }
}
